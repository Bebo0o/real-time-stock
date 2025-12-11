import redis
import mysql.connector
from kafka import KafkaConsumer
import json
from datetime import datetime
import time

# ---------------- Redis ----------------
r = redis.Redis(host='redis', port=6379, db=0)

# ---------------- MySQL ----------------
while True:
    try:
        db = mysql.connector.connect(
            host="mysql",
            user="root",
            password="12345",
            database="stock_service"
        )
        cursor = db.cursor()
        print("تم الاتصال بقاعدة البيانات MySQL")
        break
    except mysql.connector.Error as e:
        print("في انتظار MySQL...", e)
        time.sleep(3)

# ---------------- Kafka Consumer ----------------
time.sleep(10)

while True:
    try:
        consumer = KafkaConsumer(
            'stock_prices',
            bootstrap_servers='kafka:9092',
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        print("الـ Consumer يعمل...")
        break
    except Exception as e:
        print("في انتظار Kafka...", e)
        time.sleep(5)

# ---------------- استهلاك الرسائل ----------------
for message in consumer:
    try:
        data = message.value
        symbol = data['symbol']
        price = data['price']
        timestamp = datetime.fromtimestamp(data['timestamp'])

        # -------- Redis: حفظ أحدث سعر --------
        r.set(symbol, json.dumps({"price": price, "timestamp": timestamp.isoformat()}))

        # -------- Redis: مفاتيح إضافية --------
        r.set(f"latest_price:{symbol}", price)
        r.set(f"latest_price_timestamp:{symbol}", timestamp.isoformat())

        # -------- MySQL: إدخال رمز السهم عند غيابه --------
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE symbol=symbol",
            (symbol, symbol)
        )
        db.commit()

        # -------- MySQL: الحصول على stock_id --------
        cursor_select = db.cursor()
        cursor_select.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
        stock_id = cursor_select.fetchone()[0]
        cursor_select.close()

        # -------- MySQL: إدخال سجل السعر --------
        cursor.execute(
            "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
            (stock_id, price, timestamp)
        )
        db.commit()

        print(f"تم حفظ {symbol}: {price} بتاريخ {timestamp}")

    except Exception as e:
        print("حدث خطأ أثناء معالجة الرسالة:", e)
        time.sleep(1)
