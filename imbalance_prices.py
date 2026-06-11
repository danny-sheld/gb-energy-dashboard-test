import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="GB Imbalance Dashboard", layout="wide")
st.title("GB Imbalance Price Dashboard")
st.caption("Data sourced from Elexon BMRS API")

st.sidebar.header("Settings")
start_date = st.sidebar.date_input("Start Date")
end_date = st.sidebar.date_input("End Date")

@st.cache_data
def fetch_system_prices(date_str: str) -> pd.DataFrame:
    url = f"https://data.elexon.co.uk/bmrs/api/v1/balancing/settlement/system-prices/{date_str}"
    response = requests.get(url, params={"format": "json"})
    response.raise_for_status()
    df = pd.DataFrame(response.json()["data"])
    df["startTime"] = pd.to_datetime(df["startTime"])
    df["systemSellPrice"] = df["systemSellPrice"].round(2)
    df = df.sort_values("settlementPeriod").reset_index(drop=True)
    return df

def fetch_date_range(start_date, end_date):
    date_range = pd.date_range(start_date, end_date)
    dfs = []
    for dates in date_range:
        dfs.append(fetch_system_prices(dates.strftime("%Y-%m-%d")))
    df = pd.concat(dfs, ignore_index=True)
    return df

def plot_price_bars(df):
    colours = []
    for value in df["netImbalanceVolume"]:
        if value > 0:
            colours.append("red")
        else:
            colours.append("steelblue")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["startTime"],
        y=df["systemSellPrice"],
        marker_color=colours,
        name="System Sell Price"
    ))

    fig.update_layout(
        title="System Sell Price coloured by Imbalance Direction",
        xaxis_title="Time",
        yaxis_title="£/MWh",
        template="plotly_white",
        height=400
    )

    return fig

def plot_price_line(df, start_date, end_date):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["startTime"],
        y=df["systemSellPrice"],
        mode="lines+markers",
        name="System Sell Price (£/MWh)",
        line=dict(color="steelblue", width=2),
        marker=dict(size=5),
        yaxis="y1"
    ))
    fig.add_trace(go.Scatter(
        x=df["startTime"],
        y=df["netImbalanceVolume"],
        mode="lines",
        name="Net Imbalance Volume (MWh)",
        line=dict(color="coral", width=1.5, dash="dot"),
        yaxis="y2"
    ))
    fig.update_layout(
        title=f"Imbalance Price vs Net Imbalance Volume — {start_date} to {end_date}",
        xaxis_title="Time",
        hovermode="x unified",
        template="plotly_white",
        yaxis=dict(title=dict(text="£/MWh", font=dict(color="steelblue"))),
        yaxis2=dict(
            title=dict(text="Net Imbalance Volume (MWh)", font=dict(color="coral")),
            overlaying="y",
            side="right"
        ),
        legend=dict(x=0.01, y=0.99),
        height=500
    )
    return fig

start_date_str = start_date.strftime("%Y-%m-%d")
end_date_str = end_date.strftime("%Y-%m-%d")
with st.spinner("Fetching data from Elexon..."):
    df = fetch_date_range(start_date_str, end_date_str)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Average price", f"£{df['systemSellPrice'].mean():.2f}/MWh")
col2.metric("Peak price", f"£{df['systemSellPrice'].max():.2f}/MWh")
col3.metric("Min price", f"£{df['systemSellPrice'].min():.2f}/MWh")
col4.metric("Short periods", f"{(df['netImbalanceVolume'] > 0).sum()}")

st.divider()

fig_lines = plot_price_line(df, start_date, end_date)
st.plotly_chart(fig_lines, use_container_width=True)

st.divider()

fig_bars = plot_price_bars(df)
st.plotly_chart(fig_bars, use_container_width=True)

st.divider()

with st.expander("Show raw data"):
    st.dataframe(
        df[["settlementPeriod", "startTime", "systemSellPrice",
            "systemBuyPrice", "netImbalanceVolume"]],
        use_container_width=True
    )

csv = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download CSV",
    data=csv,
    file_name=f"imbalance_{start_date_str}_to_{end_date_str}.csv",
    mime="text/csv"
)
















