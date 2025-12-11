# price_generator_mysql.py
import mysql.connector
import random
import time
from datetime import datetime

# ---------------------------
# Connect to MySQL
# ---------------------------
while True:
    try:
        conn = mysql.connector.connect(
            host="mysql",       # اسم خدمة MySQL في Docker Compose
            user="root",
            password="12345",   # كلمة المرور
            database="stock_service"
        )
        cursor = conn.cursor(dictionary=True)
        print("Connected to MySQL")
        break
    except mysql.connector.Error as e:
        print("Waiting for MySQL...", e)
        time.sleep(3)

# ---------------------------
# Configure Stocks
# ---------------------------
stocks = ["AAPL", "GOOG", "MSFT", "AMZN", "TSLA"]

# Ensure stocks exist in DB
for symbol in stocks:
    cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
            (symbol, f"{symbol} Inc.")
        )
conn.commit()

# ---------------------------
# Initialize last prices
# ---------------------------
last_prices = {symbol: round(random.uniform(100, 500), 2) for symbol in stocks}

print("Starting price generator (MySQL only)...")

# ---------------------------
# Generate prices loop
# ---------------------------
while True:
    try:
        for symbol in stocks:
            # جلب stock_id
            cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
            stock = cursor.fetchone()
            stock_id = stock["id"]

            # إنشاء سعر جديد قريب من السعر السابق
            change = random.uniform(-1, 1)
            price = round(max(0.01, last_prices[symbol] + change), 2)
            last_prices[symbol] = price
            timestamp = datetime.utcnow()

            # إضافة السعر للـ MySQL
            cursor.execute(
                "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
                (stock_id, price, timestamp)
            )

        # commit مرة واحدة لكل جولة
        conn.commit()

        # طباعة الأسعار على الشاشة
        print({symbol: last_prices[symbol] for symbol in stocks})

    except Exception as e:
        print("Error:", e)

    # الانتظار ثانية واحدة قبل الجولة التالية
    time.sleep(1)
