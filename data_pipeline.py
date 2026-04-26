import yfinance as yf
import pandas as pd
import sqlite3

def fetch_and_store_data(ticker_symbol):
    print(f"Fetching data for {ticker_symbol}...")

    ticker = yf.Ticker(ticker_symbol)
    df = ticker.history(period = "2y")

    df = df.reset_index()

    df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]

    df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')

    conn = sqlite3.connect('quant_data.db')

    df.to_sql(ticker_symbol, conn, if_exists='replace', index= False)

    print(f"Successfully saved {len(df)} rows for {ticker_symbol} to SQLite.")
    conn.close()

if __name__ == "__main__":
    stocks_to_track = ['QCOM', 'NOK']
    for stock in stocks_to_track:
        fetch_and_store_data(stock)