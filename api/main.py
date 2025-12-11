from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
import redis
from datetime import datetime
import time

# ---------------------------
# Connect to MySQL
# ---------------------------
while True:
    try:
        conn = mysql.connector.connect(
            host="mysql",       # اسم خدمة MySQL في Docker
            user="root",
            password="12345",
            database="stock_service"
        )
        print("Connected to MySQL")
        break
    except mysql.connector.Error:
        print("Waiting for MySQL...")
        time.sleep(3)

# ---------------------------
# Connect to Redis
# ---------------------------
while True:
    try:
        redis_client = redis.Redis(
            host="redis",       # اسم خدمة Redis في Docker
            port=6379,
            decode_responses=True
        )
        redis_client.ping()
        print("Connected to Redis")
        break
    except redis.exceptions.ConnectionError:
        print("Waiting for Redis...")
        time.sleep(3)

# ---------------------------
# FastAPI App
# ---------------------------
app = FastAPI(title="Real-Time Stock Price Service")

# ---------------------------
# Models
# ---------------------------
class Stock(BaseModel):
    symbol: str
    company_name: str

class PriceUpdate(BaseModel):
    price: float

# ---------------------------
# Endpoints
# ---------------------------

# 1️⃣ Add Stock
@app.post("/stocks")
def add_stock(stock: Stock):
    try:
        with conn.cursor(dictionary=True) as cursor:
            # إزالة التكرارات مسبقًا
            cursor.execute("""
                DELETE FROM stocks
                WHERE id NOT IN (
                    SELECT MIN(id) FROM stocks GROUP BY symbol
                )
            """)
            conn.commit()
            
            cursor.execute(
                "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
                (stock.symbol, stock.company_name)
            )
            conn.commit()
        return {"status": "created"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Stock already exists")

# 2️⃣ Update Price
@app.post("/stocks/{symbol}/update_price")
def update_price(symbol: str, price_update: PriceUpdate):
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
        stock = cursor.fetchone()
        if not stock:
            raise HTTPException(status_code=404, detail="Stock not found")
        stock_id = stock["id"]

        now = datetime.utcnow()
        cursor.execute(
            "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
            (stock_id, price_update.price, now)
        )
        conn.commit()

    # Redis: تخزين hash واحد لكل سهم
    redis_client.hset(f"latest_price:{symbol}", mapping={
        "price": price_update.price,
        "timestamp": now.isoformat()
    })

    return {"status": "updated", "symbol": symbol, "price": price_update.price}

# 3️⃣ Get Latest Price


@app.get("/stocks/{symbol}/price")
def get_latest_price(symbol: str):
    cached_data = redis_client.hgetall(f"latest_price:{symbol}")
    
    if cached_data:
        return {
            "symbol": symbol,
            "price": float(cached_data["price"]),
            "timestamp": cached_data["timestamp"]
        }

    with conn.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT sp.price, sp.timestamp
            FROM stock_prices sp
            JOIN stocks s ON sp.stock_id = s.id
            WHERE s.symbol=%s
            ORDER BY sp.timestamp DESC
            LIMIT 1
        """, (symbol,))
        result = cursor.fetchone()
        if not result:
            raise HTTPException(status_code=404, detail="No price data found")

    # cache in Redis
    redis_client.hset(f"latest_price:{symbol}", mapping={
        "price": float(result["price"]),
        "timestamp": result["timestamp"].isoformat()
    })

    return {
        "symbol": symbol,
        "price": float(result["price"]),
        "timestamp": result["timestamp"].isoformat()
    }



# 4️⃣ Get Price History
@app.get("/stocks/{symbol}/history")
def get_price_history(symbol: str, limit: int = 10):
    with conn.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT sp.price, sp.timestamp
            FROM stock_prices sp
            JOIN stocks s ON sp.stock_id = s.id
            WHERE s.symbol=%s
            ORDER BY sp.timestamp DESC
            LIMIT %s
        """, (symbol, limit))
        results = cursor.fetchall()

    if not results:
        return []

    return [{"price": float(r["price"]), "timestamp": r["timestamp"].isoformat()} for r in results]
