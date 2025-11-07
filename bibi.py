import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import date, timedelta

st.set_page_config(page_title="Nifty & Sensex Dashboard", layout="wide")
st.title("Nifty 50 & Sensex Dashboard")

# --- Settings
INDEXES = {
    "Nifty 50": "^NSEI",
    "Sensex": "^BSESN"
}

# --- Helper: download index data
@st.cache_data
def get_index_history(ticker, period="6mo", interval="1d"):
    t = yf.Ticker(ticker)
    hist = t.history(period=period, interval=interval)
    hist.index = hist.index.tz_localize(None)
    return hist

# --- Show index cards
cols = st.columns(len(INDEXES))
for col, (name, ticker) in zip(cols, INDEXES.items()):
    with col:
        data = get_index_history(ticker, period="5d", interval="1d")
        if not data.empty:
            last = data['Close'].iloc[-1]
            prev = data['Close'].iloc[-2] if len(data) > 1 else last
            change = last - prev
            pct = (change / prev) * 100 if prev != 0 else 0
            st.metric(label=f"{name} ({ticker})", value=f"{last:,.2f}", delta=f"{pct:.2f}%")
        else:
            st.write(f"No data for {ticker}")

# --- Choose index to plot
st.markdown("---")
selected_index = st.selectbox("Select index to view history", list(INDEXES.keys()), index=0)
period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)
interval = st.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

hist = get_index_history(INDEXES[selected_index], period=period, interval=interval)
st.line_chart(hist['Close'])

# --- Constituents: example approach
st.markdown("---")
st.header("Nifty 50 Constituents (example)")

nifty_example = [
    "RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","TCS.NS","INFY.NS","KOTAKBANK.NS",
    "HINDUNILVR.NS","SBIN.NS","LT.NS","AXISBANK.NS"
]

@st.cache_data
def fetch_quotes(ticker_list):
    df = yf.download(ticker_list, period="5d", interval="1d", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        closes = df['Close'].iloc[-1]
        prev_closes = df['Close'].iloc[-2]
    else:
        closes = df['Close']
        prev_closes = closes  # fallback if only one day data
    return closes, prev_closes

demo_list = nifty_example[:10]
with st.spinner("Fetching latest prices..."):
    closes, prev_closes = fetch_quotes(demo_list)

prices_df = pd.DataFrame({
    "Ticker": list(closes.index),
    "Last Close": closes.values,
    "Prev Close": prev_closes.values
})

# Highlighting function
def highlight_price_change(row):
    if row["Last Close"] > row["Prev Close"]:
        return ['background-color: #d4f8d4']*3  # light green for increase
    elif row["Last Close"] < row["Prev Close"]:
        return ['background-color: #f8d4d4']*3  # light red for decrease
    else:
        return ['']*3  # no highlight for no change

# Format price columns and apply highlighting style
prices_df_styled = prices_df.style.format({
    "Last Close": "{:,.2f}",
    "Prev Close": "{:,.2f}"
}).apply(highlight_price_change, axis=1)

st.dataframe(prices_df_styled)

st.markdown("*Note:* This demo uses Yahoo Finance (via yfinance). For production or true real-time quotes use an official broker/data API (Kite/Upstox/TrueData).")
