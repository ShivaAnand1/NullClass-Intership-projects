# %%
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import pytz
import numpy as np

# %%
# Load the dataset
csv_path = r"C:\Users\Shiva anand reddy\Downloads\Play Store Data.csv"
data = pd.read_csv(csv_path)

# Clean and preprocess essential columns
data.dropna(subset=['Installs', 'Size', 'Android Ver', 'Content Rating', 'App'], inplace=True)

# Normalize 'Installs' and 'Size'
data['Installs'] = data['Installs'].str.replace('[+,]', '', regex=True).astype(int)
data['Size'] = data['Size'].replace('Varies with device', pd.NA)

def size_to_mb(size):
    if isinstance(size, str) and 'M' in size:
        return float(size.replace('M', ''))
    elif isinstance(size, str) and 'k' in size:
        return float(size.replace('k', '')) / 1024
    return pd.NA

data['Size'] = data['Size'].apply(size_to_mb)
data['Size'] = pd.to_numeric(data['Size'], errors='coerce')

# Add simulated revenue
data['Revenue'] = data['Installs'] * np.where(data['Type'] == 'Paid', 0.5, 0)

# %%
# Apply meaningful filters
refined_data = data[
    (data['Installs'] >= 10000) &
    (data['Revenue'] >= 10000) &
    (data['Android Ver'].str.extract(r'(\d+\.?\d*)')[0].astype(float) > 4.0) &
    (data['Size'] > 15) &
    (data['Content Rating'] == 'Everyone') &
    (data['App'].str.len() <= 30)
]

# %%
# Get top 3 categories by total installs
top_3_categories = (
    refined_data.groupby('Category')['Installs']
    .sum()
    .nlargest(3)
    .index
    .tolist()
)

top_data = refined_data[refined_data['Category'].isin(top_3_categories)]

# %%
# Group by category and type for aggregation
summary_stats = top_data.groupby(['Category', 'Type']).agg({
    'Installs': 'mean',
    'Revenue': 'mean'
}).reset_index()

# %%
# Time window condition for chart rendering
def is_1_to_2_pm_ist():
    india_time = datetime.now(pytz.timezone('Asia/Kolkata'))
    return india_time.hour == 13

# %%
# Plotting section
fig = go.Figure()

for category in top_3_categories:
    for app_type in ['Free', 'Paid']:
        row = summary_stats[(summary_stats['Category'] == category) & (summary_stats['Type'] == app_type)]

        fig.add_trace(go.Bar(
            x=[f"{category} ({app_type})"],
            y=row['Installs'],
            name=f"{category} ({app_type}) - Installs",
            yaxis='y1'
        ))

        fig.add_trace(go.Scatter(
            x=[f"{category} ({app_type})"],
            y=row['Revenue'],
            mode='lines+markers',
            name=f"{category} ({app_type}) - Revenue",
            yaxis='y2'
        ))

fig.update_layout(
    title="📊 Average Installs vs Revenue for Free & Paid Apps (Top 3 Categories)",
    xaxis=dict(title="App Type by Category"),
    yaxis=dict(title="Avg Installs"),
    yaxis2=dict(title="Avg Revenue ($)", overlaying='y', side='right'),
    legend=dict(orientation='h'),
    width=1100,
    height=600
)

# %%
# Conditional display or save chart
if is_1_to_2_pm_ist():
    print("✅ It's between 1–2 PM IST — displaying interactive chart:")
    fig.show()
else:
    print("🕒 Outside 1–2 PM IST — chart saved instead!")
    save_path = r"C:\Users\Shiva anand reddy\Downloads\playstore_chart.html"
    fig.write_html(save_path)
    print(f"📁 Chart saved to: {save_path}")
