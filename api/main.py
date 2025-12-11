from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
import redis
from datetime import datetime
import time
import json


# --------------------------- Connect to MySQL ---------------------------
while True:
    try:
        conn = mysql.connector.connect(
            host="mysql",
            user="root",
            password="12345",
            database="stock_service"
        )
        print("Connected to MySQL")
        break
    except Exception:
        print("Waiting for MySQL...")
        time.sleep(3)

# --------------------------- Connect to Redis ---------------------------
while True:
    try:
        redis_client = redis.Redis(host="redis", port=6379, decode_responses=True)
        redis_client.ping()
        print("Connected to Redis")
        break
    except Exception:
        print("Waiting for Redis...")
        time.sleep(3)

# --------------------------- FastAPI App ---------------------------
app = FastAPI(title="Real-Time Stock Price Service")

# --------------------------- Models ---------------------------
class Stock(BaseModel):
    symbol: str
    company_name: str


class PriceUpdate(BaseModel):
    price: float


# --------------------------- Endpoints ---------------------------

# 1️⃣ Add Stock
@app.post("/stocks")
def add_stock(stock: Stock):
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
            (stock.symbol, stock.company_name)
        )
        conn.commit()
        return {"status": "created"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Stock already exists")


# 2️⃣ Update Price manually
@app.post("/stocks/{symbol}/update_price")
def update_price(symbol: str, price_update: PriceUpdate):

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM stocks WHERE symbol=%s", (symbol,))
    stock = cursor.fetchone()

    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")

    now = datetime.utcnow()

    cursor.execute(
        "INSERT INTO stock_prices (stock_id, price, timestamp) VALUES (%s, %s, %s)",
        (stock["id"], price_update.price, now)
    )
    conn.commit()

    # Update Redis (same format as consumer)
    redis_client.set(
        f"latest_price:{symbol}",
        json.dumps({"price": price_update.price, "timestamp": now.isoformat()})
    )

    return {"status": "updated", "symbol": symbol, "price": price_update.price}


# 3️⃣ Get Latest Price
# 3️⃣ Get Latest Price (Fixed like History)
@app.get("/stocks/{symbol}/price")
def get_latest_price(symbol: str):

    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT sp.price, sp.timestamp
        FROM stock_prices sp
        JOIN stocks s ON sp.stock_id = s.id
        WHERE s.symbol=%s
        ORDER BY sp.timestamp DESC
        LIMIT 1
    """, (symbol,))

    row = cursor.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="No price data found")

    # حاول تحدث Redis بدون ما يوقف السيرفر لو فيه خطأ
    try:
        redis_client.set(
            f"latest_price:{symbol}",
            json.dumps({"price": float(row["price"]), "timestamp": row["timestamp"].isoformat()})
        )
    except Exception as e:
        print("Redis update failed:", e)

    return {
        "symbol": symbol,
        "price": float(row["price"]),
        "timestamp": row["timestamp"].isoformat()
    }


# 4️⃣ Get Price History
@app.get("/stocks/{symbol}/history")
def get_price_history(symbol: str, limit: int = 10):

    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT sp.price, sp.timestamp
        FROM stock_prices sp
        JOIN stocks s ON sp.stock_id = s.id
        WHERE s.symbol=%s
        ORDER BY sp.timestamp DESC
        LIMIT %s
    """, (symbol, limit))

    rows = cursor.fetchall()
    return [
        {"price": float(r["price"]), "timestamp": r["timestamp"].isoformat()}
        for r in rows
    ]