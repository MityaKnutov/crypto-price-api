import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def analyze_data(db_path="scraper_data.db", artifacts_dir="artifacts"):
    os.makedirs(artifacts_dir, exist_ok=True)
    if not os.path.exists(db_path):
        return None, None

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT timestamp, symbol, price FROM crypto_prices", conn)
    conn.close()

    if df.empty:
        return None, None

    df['timestamp'] = pd.to_datetime(df['timestamp'])
    summary = df.groupby('symbol')['price'].agg(['count', 'min', 'max', 'mean', 'std']).reset_index()

    summary_csv_path = os.path.join(artifacts_dir, "summary.csv")
    summary.to_csv(summary_csv_path, index=False)

    plt.figure(figsize=(9, 5))
    for symbol, group in df.groupby('symbol'):
        plt.plot(group['timestamp'], group['price'], marker='o', label=symbol)

    plt.title("BTCUSDT Price Monitoring")
    plt.xlabel("Timestamp")
    plt.ylabel("Price (USDT)")
    plt.grid(True)
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    chart_path = os.path.join(artifacts_dir, "price_chart.png")
    plt.savefig(chart_path)
    plt.close()

    return summary, chart_path


if __name__ == "__main__":
    summary, chart = analyze_data()
    print("Summary:")
    print(summary)
    print(f"Chart saved to: {chart}")
