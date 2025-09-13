# %%
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import pytz

# %%
# Check if current time is between 3 PM to 5 PM IST
def is_3pm_to_5pm_ist():
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    return now.hour in [15, 16]

# %%
# Load dataset
file_path = r"C:\Users\Shiva anand reddy\Downloads\Play Store Data.csv"
df = pd.read_csv(file_path)

# %%
# Convert columns
df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')
df['Reviews'] = pd.to_numeric(df['Reviews'], errors='coerce')
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

# Convert 'Size' column to MB
def convert_size(size):
    if isinstance(size, str) and 'M' in size:
        return float(size.replace('M', ''))
    elif isinstance(size, str) and 'k' in size:
        return float(size.replace('k', '')) / 1024
    else:
        return None

df['Size_MB'] = df['Size'].apply(convert_size)

# Convert 'Last Updated' to datetime
df['Last_Updated'] = pd.to_datetime(df['Last Updated'], errors='coerce')
df['Update_Month'] = df['Last_Updated'].dt.month

# %%
# Apply filters
filtered_df = df[
    (df['Rating'] >= 4.0) &
    (df['Size_MB'] >= 10) &
    (df['Update_Month'] == 1)
]

# Group and aggregate
grouped = filtered_df.groupby('Category').agg({
    'Rating': 'mean',
    'Reviews': 'sum',
    'Installs': 'sum'
}).reset_index()

# Top 10 categories by number of installs
top_10 = grouped.sort_values(by='Installs', ascending=False).head(10)

# %%
# Create grouped bar chart
fig = go.Figure(data=[
    go.Bar(name='Average Rating', x=top_10['Category'], y=top_10['Rating']),
    go.Bar(name='Total Reviews', x=top_10['Category'], y=top_10['Reviews'])
])

fig.update_layout(
    title='📊 Top 10 Categories: Avg Rating & Total Reviews (Jan, ≥10MB, ≥4⭐)',
    xaxis_title='App Category',
    yaxis_title='Values',
    barmode='group',
    width=1000,
    height=600,
    legend=dict(orientation='h')
)

# %%
# Show or skip chart based on time
if is_3pm_to_5pm_ist():
    print("✅ It's 3–5 PM IST — displaying the chart now.")
    fig.show()
else:
    print("⏳ Chart not available outside 3 PM to 5 PM IST window.")
