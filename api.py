import sqlite3
import os
from typing import Optional
from fastapi import FastAPI, Query, HTTPException
import uvicorn

app = FastAPI(
    title="Crypto Price API",
    description="API for querying scraped Binance crypto price data",
    version="1.0.0"
)

DB_PATH = "scraper_data.db"


def get_db_connection():
    if not os.path.exists(DB_PATH):
        raise HTTPException(status_code=500, detail="Database file not found")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/")
def root():
    return {
        "message": "Welcome to Binance Crypto Price API",
        "documentation": "/docs"
    }


@app.get("/prices")
def get_prices(
    symbol: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_order: str = Query(default="desc", pattern="^(asc|desc|ASC|DESC)$")
):
    conn = get_db_connection()
    cursor = conn.cursor()

    conditions = []
    params = []

    if symbol:
        conditions.append("symbol = ?")
        params.append(symbol.upper())
    if min_price is not None:
        conditions.append("price >= ?")
        params.append(min_price)
    if max_price is not None:
        conditions.append("price <= ?")
        params.append(max_price)

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    count_query = f"SELECT COUNT(*) FROM crypto_prices {where_clause}"
    cursor.execute(count_query, params)
    total_count = cursor.fetchone()[0]

    order_direction = "DESC" if sort_order.upper() == "DESC" else "ASC"
    data_query = f"""
        SELECT id, timestamp, symbol, price
        FROM crypto_prices
        {where_clause}
        ORDER BY id {order_direction}
        LIMIT ? OFFSET ?
    """
    query_params = params + [limit, offset]
    cursor.execute(data_query, query_params)
    rows = cursor.fetchall()
    conn.close()

    items = [dict(row) for row in rows]
    return {
        "total_matched": total_count,
        "limit": limit,
        "offset": offset,
        "data": items
    }


@app.get("/stats")
def get_stats(symbol: Optional[str] = None):
    conn = get_db_connection()
    cursor = conn.cursor()

    if symbol:
        cursor.execute(
            "SELECT COUNT(*), MIN(price), MAX(price), AVG(price) FROM crypto_prices WHERE symbol = ?",
            (symbol.upper(),)
        )
    else:
        cursor.execute("SELECT COUNT(*), MIN(price), MAX(price), AVG(price) FROM crypto_prices")

    row = cursor.fetchone()
    conn.close()

    count, min_p, max_p, avg_p = row
    if count == 0 or min_p is None:
        return {"message": "No data available"}

    return {
        "symbol": symbol.upper() if symbol else "ALL",
        "count": count,
        "min_price": round(min_p, 4),
        "max_price": round(max_p, 4),
        "avg_price": round(avg_p, 4)
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
