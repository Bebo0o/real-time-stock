# price_generator_mysql_only.py
import mysql.connector
import random
import time
from datetime import datetime

# ---------------------------
# Connect to MySQL
# ---------------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345",  # عدلي كلمة السر حسب جهازك
    database="stock_service"
)
cursor = conn.cursor(dictionary=True)

# ---------------------------
# Config: الأسهمimport mysql.connector
import random
import time
from datetime import datetime

# ---------------------------
# Connect to MySQL
# ---------------------------
conn = mysql.connector.connect(
    host="mysql",  # استخدم اسم خدمة MySQL في docker-compose
    user="root",
    password="12345",
    database="stock_service"
)

# ---------------------------
# Config: الأسهم
# ---------------------------
stocks = ["AAPL", "GOOG", "MSFT", "AMZN", "TSLA"]

# ---------------------------
# Ensure stocks exist in DB
# ---------------------------
with conn.cursor(dictionary=True) as cursor:
    for symbol in stocks:
        cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
                (symbol, f"{symbol} Inc.")
            )
    conn.commit()

# ---------------------------
# Generate Prices
# ---------------------------
print("Starting price generator (MySQL only)...")
last_prices = {symbol: round(random.uniform(100, 500), 2) for symbol in stocks}

while True:
    with conn.cursor(dictionary=True) as cursor:
        for symbol in stocks:
            cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
            stock = cursor.fetchone()
            stock_id = stock["id"]

            change = random.uniform(-1, 1)
            price = round(max(0.01, last_prices[symbol] + change), 2)
            last_prices[symbol] = price
            timestamp = datetime.utcnow()

            cursor.execute(
                "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
                (stock_id, price, timestamp)
            )

        conn.commit()  # commit مرة واحدة لكل جولة

    print({symbol: last_prices[symbol] for symbol in stocks})
    time.sleep(1)

# ---------------------------
stocks = ["AAPL", "GOOG", "MSFT", "AMZN", "TSLA"]

# ---------------------------
# Ensure stocks exist in DB
# ---------------------------
for symbol in stocks:
    cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
            (symbol, f"{symbol} Inc.")
        )
conn.commit()

# ---------------------------
# Generate Prices
# ---------------------------
print("Starting price generator (MySQL only)...")

# لتوليد أسعار أكثر واقعية
last_prices = {symbol: round(random.uniform(100, 500), 2) for symbol in stocks}

while True:
    for symbol in stocks:
        # جلب stock_id
        cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
        stock = cursor.fetchone()
        stock_id = stock["id"]

        # إنشاء سعر جديد قريب من السعر السابق
        change = random.uniform(-1, 1)  # تغير بسيط
        price = round(max(0.01, last_prices[symbol] + change), 2)
        last_prices[symbol] = price
        timestamp = datetime.utcnow()

        # إضافة السعر للـ MySQL
        cursor.execute(
            "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
            (stock_id, price, timestamp)
        )
        conn.commit()

        print(f"{symbol} -> {price} at {timestamp.isoformat()}")

    time.sleep(1)
