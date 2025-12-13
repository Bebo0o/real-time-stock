from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
import redis
from datetime import datetime
import time
import json
import logging
from fastapi.middleware.cors import CORSMiddleware

# ------------------- Logging -------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# ------------------- MySQL Connection -------------------
while True:
    try:
        conn = mysql.connector.connect(
            host="mysql",
            user="root",
            password="12345",
            database="stock_service"
        )
        logging.info("Connected to MySQL")
        break
    except Exception:
        logging.warning("Waiting for MySQL...")
        time.sleep(3)

# ------------------- Redis Connection -------------------
while True:
    try:
        redis_client = redis.Redis(host="redis", port=6379, decode_responses=True)
        redis_client.ping()
        logging.info("Connected to Redis")
        break
    except Exception:
        logging.warning("Waiting for Redis...")
        time.sleep(3)

# ------------------- FastAPI App -------------------
app = FastAPI(title="Real-Time Stock Price Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace "*" with your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------- Models -------------------
class Stock(BaseModel):
    symbol: str
    company_name: str


class PriceUpdate(BaseModel):
    price: float


# ------------------- Endpoints -------------------

# Add Stock
@app.post("/stocks")
def add_stock(stock: Stock):
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
            (stock.symbol, stock.company_name)
        )
        conn.commit()
        return {"status": "created"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Stock already exists")
    finally:
        cursor.close()


# Update Price manually
@app.post("/stocks/{symbol}/update_price")
def update_price(symbol: str, price_update: PriceUpdate):
    cursor = conn.cursor(dictionary=True)
    try:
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

        redis_client.set(
            f"latest_price:{symbol}",
            json.dumps({"price": price_update.price, "timestamp": now.isoformat()}),
            ex=60  # cache expires in 60 seconds
        )

        return {"status": "updated", "symbol": symbol, "price": price_update.price}
    finally:
        cursor.close()


# Get Latest Price
@app.get("/stocks/{symbol}/price")
def get_latest_price(symbol: str):
    # Try Redis cache first
    cached = redis_client.get(f"latest_price:{symbol}")
    if cached:
        try:
            data = json.loads(cached)
            return {
                "symbol": symbol,
                "price": float(data["price"]),
                "timestamp": data["timestamp"]
            }
        except Exception as e:
            logging.warning(f"Redis data corrupted for {symbol}: {e}")

    # Fallback to MySQL
    cursor = conn.cursor(dictionary=True)
    try:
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

        # Update Redis cache
        try:
            redis_client.set(
                f"latest_price:{symbol}",
                json.dumps({"price": float(row["price"]), "timestamp": row["timestamp"].isoformat()}),
                ex=60
            )
        except Exception as e:
            logging.warning(f"Redis update failed for {symbol}: {e}")

        return {
            "symbol": symbol,
            "price": float(row["price"]),
            "timestamp": row["timestamp"].isoformat()
        }
    finally:
        cursor.close()


# Get Price History
@app.get("/stocks/{symbol}/history")
def get_price_history(symbol: str, limit: int = 10):
    cursor = conn.cursor(dictionary=True)
    try:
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
    finally:
        cursor.close()
