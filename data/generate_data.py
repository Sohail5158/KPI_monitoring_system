import pandas as pd
import random
from datetime import datetime, timedelta

rows = []
start_date = datetime(2025, 1, 1)

for i in range(180):
    date = start_date + timedelta(days=i)
    visitors = random.randint(1000, 3000)
    orders = random.randint(50, 200)
    revenue = orders * random.randint(40, 120)
    failed_transactions = random.randint(0, 25)

    rows.append([date.strftime("%Y-%m-%d"), visitors, orders, revenue, failed_transactions])

df = pd.DataFrame(rows, columns=["date", "visitors", "orders", "revenue", "failed_transactions"])
df.to_csv("data/sales_data.csv", index=False)
print("✅ Generated data/sales_data.csv")