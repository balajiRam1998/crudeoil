import ccxt
import pandas as pd
import pandas_ta as ta
import requests
import schedule
import time

# TELEGRAM SETTINGS
BOT_TOKEN = "8630726464:AAFVN0oD7yl-X7w5diiDgmvTKyc1o6LODdg"
CHAT_ID = "1133686100"

# SEND TELEGRAM MESSAGE
def send_telegram(msg):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": msg
    }

    requests.post(url, data=data)

# EXCHANGE
exchange = ccxt.binance()

symbol = "BTC/USDT"
timeframe = "5m"

def check_signal():

    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=200)

    df = pd.DataFrame(ohlcv, columns=['time','open','high','low','close','volume'])

    # SUPERTREND
    st = ta.supertrend(df['high'], df['low'], df['close'], length=10, multiplier=3)

    df['trend'] = st['SUPERTd_10_3.0']

    # EMA FILTER
    df['ema200'] = ta.ema(df['close'], length=200)

    # VOLUME FILTER
    df['vol_avg'] = df['volume'].rolling(20).mean()

    last = df.iloc[-1]
    prev = df.iloc[-2]

    price = round(last['close'],2)

    # BUY SIGNAL
    if last['trend'] == 1 and prev['trend'] == -1:

        if price > last['ema200'] and last['volume'] > last['vol_avg']:

            msg = f"""
🛢 CRUDEOIL SUPERTREND SIGNAL

📈 Signal: BUY
💰 Price: {price}
⏱ Timeframe: 5m

Filter:
✔ Above EMA200
✔ High Volume
"""

            send_telegram(msg)

    # SELL SIGNAL
    if last['trend'] == -1 and prev['trend'] == 1:

        if price < last['ema200'] and last['volume'] > last['vol_avg']:

            msg = f"""
🛢 CRUDEOIL SUPERTREND SIGNAL

📉 Signal: SELL
💰 Price: {price}
⏱ Timeframe: 5m

Filter:
✔ Below EMA200
✔ High Volume
"""

            send_telegram(msg)


schedule.every(5).minutes.do(check_signal)

print("Bot Running...")

while True:

    schedule.run_pending()
    time.sleep(1)