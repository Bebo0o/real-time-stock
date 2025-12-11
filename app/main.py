from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
import redis
from datetime import datetime
from kafka import KafkaProducer
import json

# ---------------------------
# Connect to MySQL
# ---------------------------
conn = mysql.connector.connect(
    host="mysql",       # docker-compose service name
    user="root",
    password="12345",
    database="stock_service"
)
cursor = conn.cursor(dictionary=True)

# ---------------------------
# Connect to Redis
# ---------------------------
redis_client = redis.Redis(
    host="redis",       # docker-compose service name
    port=6379,
    decode_responses=True
)

# ---------------------------
# Kafka Producer
# ---------------------------
producer = KafkaProducer(
    bootstrap_servers="kafka:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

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

@app.post("/stocks")
def add_stock(stock: Stock):
    try:
        cursor.execute(
            "INSERT INTO stocks (symbol, company_name) VALUES (%s, %s)",
            (stock.symbol, stock.company_name)
        )
        conn.commit()
        return {"status": "created"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Stock already exists")


@app.post("/stocks/{symbol}/update_price")
def update_price(symbol: str, price_update: PriceUpdate):
    # Send price to Kafka (async)
    producer.send("stock-prices", {
        "symbol": symbol,
        "price": price_update.price,
        "timestamp": datetime.utcnow().isoformat()
    })
    producer.flush()
    return {"status": "sent_to_kafka", "symbol": symbol, "price": price_update.price}


@app.get("/stocks/{symbol}/price")
def get_latest_price(symbol: str):
    cached_price = redis_client.get(f"latest_price:{symbol}")
    cached_timestamp = redis_client.get(f"latest_price_timestamp:{symbol}")
    if cached_price and cached_timestamp:
        return {
            "symbol": symbol,
            "price": float(cached_price),
            "timestamp": cached_timestamp
        }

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

    redis_client.set(f"latest_price:{symbol}", float(result["price"]))
    redis_client.set(f"latest_price_timestamp:{symbol}", result["timestamp"].isoformat())
    return {
        "symbol": symbol,
        "price": float(result["price"]),
        "timestamp": result["timestamp"].isoformat()
    }


@app.get("/stocks/{symbol}/history")
def get_price_history(symbol: str, limit: int = 10):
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
        raise HTTPException(status_code=404, detail="No price history found")
    return [{"price": float(r["price"]), "timestamp": r["timestamp"].isoformat()} for r in results]
