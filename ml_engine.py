import sqlite3
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def train_model(ticker_symbol):
    print(f"\n--- Training Model for {ticker_symbol} ---")

    conn = sqlite3.connect('quant_data.db')
    df = pd.read_sql(f"SELECT * FROM {ticker_symbol}", conn)
    conn.close()

    #df['SMA_10'] = df['Close'].rolling(window=10).mean()
    #df['SMA_30'] = df['Close'].rolling(window=30).mean()

    df['Daily_Return'] = df['Close'].pct_change()

    df['Lag_1'] = df['Daily_Return'].shift(1)

    delta = df['Close'].diff()
    gain = (delta.where(delta > 0,0)).rolling(window=14).mean()
    loss= (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs=gain/loss
    df['RSI']=100-(100/(1+rs))

    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    df['MACD'] = exp1 - exp2

    df['Volatility'] = df['Daily_Return'].rolling(window=14).std()

    df['Target'] = (df['Daily_Return'].shift(-1) > 0.01).astype(int)

    df =df.dropna()

    features = ['Close', 'Volume', 'Daily_Return', 'Lag_1', 'RSI', 'MACD','Volatility']

    X = df[features]
    y = df['Target']

    X_train, X_test, y_train, y_test = train_test_split(X,y, test_size=0.2, shuffle=False)

    model = RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print(f"Model Accuracy: {accuracy * 100:.2f}%")
    print("Classification Report:")
    print(classification_report(y_test,predictions))

    return model

if __name__ == "__main__":
    qcom_model = train_model('QCOM')