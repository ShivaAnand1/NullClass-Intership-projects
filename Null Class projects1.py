import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud, STOPWORDS
from collections import Counter

# File path to the reviews CSV
file_path = r"C:\Users\Shiva anand reddy\Downloads\Playstore-reviews.csv"

# Load dataset
df = pd.read_csv(file_path)

# Filter positive, non-empty translated reviews
positive_reviews = df[
    (df['Sentiment'] == 'Positive') & 
    df['Translated_Review'].notna() & 
    (df['Translated_Review'].astype(str).str.strip() != "")
]

# Combine all the text from the filtered reviews
review_text = " ".join(positive_reviews['Translated_Review'].astype(str))

# Define custom stopwords
custom_stopwords = set(STOPWORDS)
custom_stopwords.update(['app', 'apps', 'game', 'play', 'really', 'get'])

# Generate word cloud
wordcloud = WordCloud(
    stopwords=custom_stopwords,
    background_color='white',
    width=1200,
    height=600
).generate(review_text)

# Save the word cloud as an image
output_path = r"C:\Users\Shiva anand reddy\Downloads\positive_reviews_wordcloud.png"
wordcloud.to_file(output_path)
print(f"✅ Word cloud saved successfully at:\n{output_path}")

# Display the word cloud in the notebook/script
plt.figure(figsize=(15, 8))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.title("Top Words in Positive User Reviews", fontsize=20)
plt.tight_layout()
plt.show()

# Optional: Show top 20 frequent words (excluding stopwords)
words = [
    word.lower() for word in review_text.split()
    if word.lower() not in custom_stopwords and word.isalpha()
]
word_counts = Counter(words)
print("\n📌 Top 20 Frequent Words in Positive Reviews:")
for word, freq in word_counts.most_common(20):
    print(f"{word:<15} --> {freq}")
