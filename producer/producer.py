import json
import time
import random
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers='kafka:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

stocks = [
    {"symbol": "AAPL", "company_name": "Apple Inc"},
    {"symbol": "GOOG", "company_name": "Alphabet Inc"},
    {"symbol": "TSLA", "company_name": "Tesla Inc"}
]

# Initialize random base prices
prices = {stock["symbol"]: random.uniform(100, 500) for stock in stocks}

def generate_price(base_price):
    change = random.uniform(-1, 1)  # price change +||-1
    return round(max(0.01, base_price + change), 2)

while True:
    for stock in stocks:
        symbol = stock["symbol"]
        prices[symbol] = generate_price(prices[symbol])
        message = {
            "symbol": symbol,
            "price": prices[symbol],
            "timestamp": int(time.time())
        }
        producer.send("stock_prices", value=message)
        print(f"Sent: {message}")
    producer.flush()  # ensure messages are sent
    time.sleep(1)
