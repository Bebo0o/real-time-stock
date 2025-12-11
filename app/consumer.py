from kafka import KafkaConsumer
import json
import mysql.connector
import redis
from datetime import datetime

# MySQL
conn = mysql.connector.connect(
    host="mysql",
    user="root",
    password="12345",
    database="stock_service"
)
cursor = conn.cursor(dictionary=True)

# Redis
redis_client = redis.Redis(host="redis", port=6379, decode_responses=True)

consumer = KafkaConsumer(
    "stock-prices",
    bootstrap_servers="kafka:9092",
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    auto_offset_reset="earliest"
)

print("Kafka consumer started ✅")

for msg in consumer:
    data = msg.value
    symbol = data["symbol"]
    price = data["price"]
    timestamp = datetime.fromisoformat(data["timestamp"])

    cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
    stock = cursor.fetchone()
    if not stock:
        continue

    stock_id = stock["id"]

    # MySQL
    cursor.execute(
        "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
        (stock_id, price, timestamp)
    )
    conn.commit()

    # Redis
    redis_client.set(f"latest_price:{symbol}", price)
    redis_client.set(f"latest_price_timestamp:{symbol}", timestamp.isoformat())

    print(f"✅ {symbol} updated to {price}")
