import json
import time
import random
from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers='kafka:9092',  # اسم خدمة Kafka في Docker Compose
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

stocks = [
    {"symbol": "AAPL", "company_name": "Apple Inc"},
    {"symbol": "GOOG", "company_name": "Alphabet Inc"},
    {"symbol": "TSLA", "company_name": "Tesla Inc"}
]

def generate_price(base_price):
    change = random.uniform(-1, 1)
    return round(base_price + change, 2)

prices = {stock["symbol"]: random.uniform(100, 500) for stock in stocks}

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
    time.sleep(1)
