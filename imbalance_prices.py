import requests
import pandas as pd
import plotly.graph_objects as go

def fetch_system_prices(settlement_date: str) -> pd.DataFrame:
    url = f"https://data.elexon.co.uk/bmrs/api/v1/balancing/settlement/system-prices/{settlement_date}"
    response = requests.get(url, params={"format": "json"})
    response.raise_for_status()
    df = pd.DataFrame(response.json()["data"])
    df["startTime"] = pd.to_datetime(df["startTime"])
    df["systemSellPrice"] = df["systemSellPrice"].round(2)
    df = df.sort_values("settlementPeriod").reset_index(drop=True)
    return df

def plot_prices(df: pd.DataFrame, settlement_date: str):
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
        title=f"GB Imbalance Price vs Net Imbalance Volume — {settlement_date}",
        xaxis_title="Time",
        hovermode="x unified",
        template="plotly_white",
        yaxis=dict(
            title=dict(text="£/MWh", font=dict(color="steelblue"))
        ),
        yaxis2=dict(
            title=dict(text="Net Imbalance Volume (MWh)", font=dict(color="coral")),
            overlaying="y",
            side="right"
        ),
        legend=dict(x=0.01, y=0.99)
    )

    fig.show()

# --- Run it ---
date = "2025-01-15"
df = fetch_system_prices(date)
plot_prices(df, date)