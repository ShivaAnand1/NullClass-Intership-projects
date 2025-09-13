# %%
import pandas as pd
import plotly.express as px
from datetime import datetime
import pytz
import random

# %%
# Time checker: 6 PM to 8 PM IST only
def is_6pm_to_8pm_ist():
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    return now.hour in [18, 19]

# %%
# Load your dataset
file_path = r"C:\Users\Shiva anand reddy\Downloads\Play Store Data.csv"
df = pd.read_csv(file_path)

# %%
# Clean 'Installs' column
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

# Remove categories starting with A, C, G, S
df = df[~df['Category'].str.startswith(('A', 'C', 'G', 'S'))]

# Drop rows with missing values in essential columns
df = df.dropna(subset=['Category', 'Installs'])

# %%
# Simulate 'Country' column for visualization
sample_countries = ['India', 'United States', 'Germany', 'France', 'Canada', 'Brazil', 'Australia', 'Japan']
df['Country'] = [random.choice(sample_countries) for _ in range(len(df))]

# %%
# Group data by Country + Category
grouped = df.groupby(['Country', 'Category']).agg({'Installs': 'sum'}).reset_index()

# Identify top 5 categories globally
top_categories = (
    grouped.groupby('Category')['Installs']
    .sum()
    .sort_values(ascending=False)
    .head(5)
    .index.tolist()
)

# Filter to only those top 5 categories
filtered = grouped[grouped['Category'].isin(top_categories)]

# Add highlight tag
filtered['Highlight'] = filtered['Installs'].apply(lambda x: 'Above 1M' if x > 1_000_000 else 'Below 1M')

# %%
# Plot only between 6 PM and 8 PM IST
if is_6pm_to_8pm_ist():
    fig = px.choropleth(
        filtered,
        locations='Country',
        locationmode='country names',
        color='Installs',
        hover_name='Category',
        animation_frame='Category',
        color_continuous_scale='Plasma',
        title='🌍 Global Installs by App Category (Top 5 Only)',
    )

    fig.update_layout(
        width=1000,
        height=600,
        coloraxis_colorbar=dict(title="Installs"),
        geo=dict(showframe=False, projection_type='natural earth')
    )

    fig.show()
else:
    print("⏳ Choropleth map is visible only between 6 PM and 8 PM IST.")
