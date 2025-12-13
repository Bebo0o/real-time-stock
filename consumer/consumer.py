import redis
import mysql.connector
from kafka import KafkaConsumer
import json
from datetime import datetime
import time

# Redis confeg
r = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# Connect to MySQL
while True:
    try:
        db = mysql.connector.connect(
            host="mysql",
            user="root",
            password="12345",
            database="stock_service"
        )
        print("Connect to MySQL")
        break
    except mysql.connector.Error as e:
        print("Wiat MySQL...", e)
        time.sleep(3)

# Kafka
time.sleep(10)
while True:
    try:
        consumer = KafkaConsumer(
            'stock_prices',
            bootstrap_servers='kafka:9092',
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        print("Consumer...")
        break
    except Exception as e:
        print("Wiat Kafka...", e)
        time.sleep(5)


for message in consumer:
    try:
        data = message.value
        symbol = data['symbol']
        price = data['price']
        timestamp = datetime.fromtimestamp(data['timestamp'])

        # Save price in Redis
        r.set(symbol, json.dumps({"price": price, "timestamp": timestamp.isoformat()}))
        r.set(f"latest_price:{symbol}", price)
        r.set(f"latest_price_timestamp:{symbol}", timestamp.isoformat())

       
        cursor = db.cursor(buffered=True)
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE symbol=symbol",
            (symbol, symbol)
        )
        db.commit()

        # Select stock_id Ffrom MYSQUL
        cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
        stock_id = cursor.fetchone()[0]

        # input data in MySQL
        cursor.execute(
            "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
            (stock_id, price, timestamp)
        )
        db.commit()
        cursor.close()

        print(f"SAVE {symbol}: {price} DATA {timestamp}")

    except Exception as e:
        print("Error processing message:", e)
        time.sleep(1)
