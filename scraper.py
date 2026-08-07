import os
import sqlite3
import urllib.request
import json
import time
import csv
from datetime import datetime


class CryptoScraper:
    def __init__(self, db_path="scraper_data.db", csv_path="scraper_data.csv"):
        self.db_path = db_path
        self.csv_path = csv_path
        self._init_db()
        self._init_csv()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS crypto_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                price REAL NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def _init_csv(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'symbol', 'price'])

    def fetch_price(self, symbol="BTCUSDT"):
        url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            return float(data['price'])

    def save_record(self, symbol, price, timestamp_str=None):
        if not timestamp_str:
            timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO crypto_prices (timestamp, symbol, price) VALUES (?, ?, ?)",
            (timestamp_str, symbol, price)
        )
        conn.commit()
        conn.close()

        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp_str, symbol, price])

        return timestamp_str

    def run_scraping(self, symbols=("BTCUSDT",), iterations=5, interval=1):
        collected = []
        for _ in range(iterations):
            for symbol in symbols:
                try:
                    price = self.fetch_price(symbol)
                    ts = self.save_record(symbol, price)
                    collected.append((ts, symbol, price))
                except Exception as e:
                    pass
            time.sleep(interval)
        return collected


if __name__ == "__main__":
    scraper = CryptoScraper()
    records = scraper.run_scraping(symbols=["BTCUSDT"], iterations=3, interval=1)
    for r in records:
        print(f"Collected: {r}")
