from fastapi import FastAPI
import mysql.connector
import redis

app = FastAPI()

# ---------------------------
# Connect to MySQL
# ---------------------------
conn = mysql.connector.connect(
    host="mysql",
    user="root",
    password="12345",
    database="stock_service"
)
cursor = conn.cursor(dictionary=True)

# ---------------------------
# Connect to Redis
# ---------------------------
redis_client = redis.Redis(
    host="redis",
    port=6379,
    decode_responses=True
)

# ---------------------------
# API Endpoint
# ---------------------------
@app.get("/stocks/{symbol}/price")
def get_stock_price(symbol: str):
    symbol = symbol.upper()

    # Try Redis first
    price = redis_client.get(f"latest_price:{symbol}")
    timestamp = redis_client.get(f"latest_price_timestamp:{symbol}")
    if price and timestamp:
        return {"symbol": symbol, "price": float(price), "timestamp": timestamp}

    # Fall back to MySQL
    cursor.execute("""
        SELECT sp.price, sp.timestamp 
        FROM stock_prices sp
        JOIN stocks s ON sp.stock_id = s.id
        WHERE s.symbol = %s
        ORDER BY sp.timestamp DESC
        LIMIT 1
    """, (symbol,))
    row = cursor.fetchone()
    if row:
        return {"symbol": symbol, "price": float(row["price"]), "timestamp": row["timestamp"].isoformat()}

    return {"detail": "No price data found"}

# from fastapi import FastAPI, HTTPException
# import mysql.connector
# import redis

# app = FastAPI()

# # ---------------------------
# # Connect to MySQL
# # ---------------------------
# conn = mysql.connector.connect(
#     host="mysql",  # اسم خدمة MySQL في docker-compose
#     user="root",
#     password="12345",
#     database="stock_service"
# )

# # ---------------------------
# # Connect to Redis
# # ---------------------------
# redis_client = redis.Redis(
#     host="redis",  # اسم خدمة Redis في docker-compose
#     port=6379,
#     decode_responses=True
# )

# # ---------------------------
# # API Endpoint
# # ---------------------------
# @app.get("/stocks/{symbol}/price")
# def get_stock_price(symbol: str):
#     symbol = symbol.upper()

#     # 1️⃣ جرب Redis أولاً
#     price = redis_client.get(f"latest_price:{symbol}")
#     timestamp = redis_client.get(f"latest_price_timestamp:{symbol}")
#     if price and timestamp:
#         return {"symbol": symbol, "price": float(price), "timestamp": timestamp}

#     # 2️⃣ لو Redis فاضية، اسحب من MySQL
#     cursor = conn.cursor(dictionary=True)
#     try:
#         cursor.execute("""
#             SELECT sp.price, sp.timestamp 
#             FROM stock_prices sp
#             JOIN stocks s ON sp.stock_id = s.id
#             WHERE s.symbol = %s
#             ORDER BY sp.timestamp DESC
#             LIMIT 1
#         """, (symbol,))
#         row = cursor.fetchone()
#     finally:
#         cursor.close()

#     # 3️⃣ لو فيه بيانات، خزّنها في Redis
#     if row:
#         redis_client.set(f"latest_price:{symbol}", row["price"])
#         redis_client.set(f"latest_price_timestamp:{symbol}", row["timestamp"].isoformat())
#         return {"symbol": symbol, "price": float(row["price"]), "timestamp": row["timestamp"].isoformat()}

#     # 4️⃣ لو مفيش بيانات
#     raise HTTPException(status_code=404, detail="No price data found")
