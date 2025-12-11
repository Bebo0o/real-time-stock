# import mysql.connector
# import redis
# import random
# import time
# from datetime import datetime

# # --------------------------- Connect to MySQL ---------------------------
# while True:
#     try:
#         conn = mysql.connector.connect(
#             host="mysql",        # اسم خدمة MySQL في Docker
#             user="root",
#             password="12345",    # كلمة المرور
#             database="stock_service"
#         )
#         cursor = conn.cursor(dictionary=True)
#         print("Connected to MySQL")
#         break
#     except mysql.connector.Error as e:
#         print("Waiting for MySQL...", e)
#         time.sleep(3)

# # --------------------------- Connect to Redis ---------------------------
# while True:
#     try:
#         r = redis.Redis(host="redis", port=6379, decode_responses=True)
#         r.ping()
#         print("Connected to Redis")
#         break
#     except redis.exceptions.ConnectionError:
#         print("Waiting for Redis...")
#         time.sleep(3)

# # --------------------------- Stocks Configuration ---------------------------
# stocks = ["AAPL", "GOOG", "MSFT", "AMZN", "TSLA"]

# # Ensure stocks exist in MySQL
# for symbol in stocks:
#     cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
#     if not cursor.fetchone():
#         cursor.execute(
#             "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
#             (symbol, f"{symbol} Inc.")
#         )
# conn.commit()

# # Initialize last prices
# last_prices = {symbol: round(random.uniform(100, 500), 2) for symbol in stocks}

# print("Starting price generator...")

# # --------------------------- Price Generation Loop ---------------------------
# while True:
#     try:
#         for symbol in stocks:
#             cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
#             stock_id = cursor.fetchone()["id"]

#             # Generate new price
#             change = random.uniform(-1, 1)
#             price = round(max(0.01, last_prices[symbol] + change), 2)
#             last_prices[symbol] = price
#             timestamp = datetime.utcnow()

#             # Save to MySQL
#             cursor.execute(
#                 "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
#                 (stock_id, price, timestamp)
#             )

#             # Save to Redis as hash
#             r.hset(f"latest_price:{symbol}", mapping={
#                 "price": price,
#                 "timestamp": timestamp.isoformat()
#             })

#         conn.commit()
#         print({symbol: last_prices[symbol] for symbol in stocks})
#     except Exception as e:
#         print("Error:", e)
#     time.sleep(1)
