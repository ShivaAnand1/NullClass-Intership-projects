import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import pytz

# Check if current time is between 6 PM and 9 PM IST
def is_between_6pm_9pm_ist():
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    return now.hour in [18, 19, 20]

# Load the dataset
file_path = r"C:\Users\Shiva anand reddy\Downloads\Play Store Data.csv"
df = pd.read_csv(file_path)

# Convert installs to numeric
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')
df['Reviews'] = pd.to_numeric(df['Reviews'], errors='coerce')

# Convert 'Last Updated' to datetime and extract month-year
df['Last Updated'] = pd.to_datetime(df['Last Updated'], errors='coerce')
df['Month'] = df['Last Updated'].dt.to_period('M').astype(str)

# Apply filters
df_filtered = df[
    df['Category'].str.startswith(('E', 'C', 'B'), na=False) &  # Category filter
    df['App'].str.match(r'^[^xyzXYZ]', na=False) &              # App name not starting with x/y/z
    df['App'].str.contains('s', case=False) == False &          # App name does not contain "S"
    (df['Reviews'] > 500) &
    (df['Installs'] > 0) &
    df['Last Updated'].notna()
].copy()

# Translate category names
translations = {
    'Beauty': 'सौंदर्य',         # Hindi
    'Business': 'வணிகம்',        # Tamil
    'Dating': 'Partnersuche'     # German
}
df_filtered['Category_Display'] = df_filtered['Category'].replace(translations)

# Group installs by Category and Month
monthly_installs = df_filtered.groupby(['Category_Display', 'Month'])['Installs'].sum().reset_index()

# Sort values for time series
monthly_installs = monthly_installs.sort_values(by=['Category_Display', 'Month'])

# Calculate Month-over-Month % Change
monthly_installs['Pct_Change'] = monthly_installs.groupby('Category_Display')['Installs'].pct_change()

# Create figure
if is_between_6pm_9pm_ist():
    fig = go.Figure()

    categories = monthly_installs['Category_Display'].unique()

    for cat in categories:
        cat_df = monthly_installs[monthly_installs['Category_Display'] == cat]

        # Line trace
        fig.add_trace(go.Scatter(
            x=cat_df['Month'],
            y=cat_df['Installs'],
            mode='lines+markers',
            name=cat
        ))

        # Area shading for growth > 20%
        growth_df = cat_df[cat_df['Pct_Change'] > 0.2]
        fig.add_trace(go.Scatter(
            x=growth_df['Month'],
            y=growth_df['Installs'],
            fill='tozeroy',
            mode='none',
            name=f"{cat} Growth > 20%",
            fillcolor='rgba(255, 0, 0, 0.1)'  # Light red highlight
        ))

    fig.update_layout(
        title="📈 Monthly Installs Trend with 20%+ Growth Highlight (6–9 PM IST)",
        xaxis_title="Month",
        yaxis_title="Total Installs",
        width=1000,
        height=600
    )

    fig.show()
else:
    print("⏳ This chart is only visible between 6 PM and 9 PM IST.")
