from flask import Flask, jsonify, request
import sqlite3
import pandas as pd
from ml_engine import train_model

app = Flask(__name__)

print("Initializing API and training the quant model...")
qcom_model = train_model('QCOM')

@app.route('/api/signal', methods=['GET'])
def get_signal():
    ticker = request.args.get('ticker', 'QCOM')

    if ticker != 'QCOM':
        return jsonify({"error": "Only QCOM is supported in this demo"}), 400
    
    conn = sqlite3.connect('quant_data.db')
    df = pd.read_sql(f"SELECT * FROM {ticker}", conn)
    conn.close()

    df['Daily_Return'] = df['Close'].pct_change()
    df['Lag_1'] = df['Daily_Return'].shift(1)

    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain/loss
    df['RSI'] = 100 - (100 / (1+rs))

    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD']= exp1-exp2
    df['Volatility'] = df['Daily_Return'].rolling(window=14).std()

    df = df.dropna()

    latest_data = df.iloc[-1:]
    features = ['Close', 'Volume', 'Daily_Return', 'Lag_1', 'RSI','MACD','Volatility']
    X_latest = latest_data[features]

    prediction = qcom_model.predict(X_latest)[0]

    signal = "STRONG BUY (>1% Momentum)" if prediction ==1 else "HOLD / SELL"

    return jsonify({
        "ticker": ticker,
        "date": latest_data['Date'].values[0],
        "signal": signal,
        "current_market_metrics": {
            "RSI": round(latest_data['RSI'].values[0], 2),
            "MACD": round(latest_data['MACD'].values[0], 2),
            "Closing_Price" : round(latest_data['Close'].values[0], 2)
        }
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)