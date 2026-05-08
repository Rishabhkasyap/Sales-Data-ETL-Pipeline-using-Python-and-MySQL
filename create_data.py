import pandas as pd
import random
import os
from datetime import datetime, timedelta

random.seed(42)

CUSTOMERS = [("C001","Acme Corp"),("C002","Globex Industries"),("C003","Initech LLC"),("C004","Umbrella Ltd"),("C005","Hooli Inc")]
PRODUCTS = [("P001","Laptop Pro 15",1299.99,"Electronics"),("P002","Wireless Mouse",29.99,"Electronics"),("P003","Keyboard",89.99,"Electronics"),("P004","Office Chair",349.99,"Furniture"),("P005","Monitor",399.99,"Electronics")]
REGIONS = ["North","South","East","West"]
REPS = ["Alice Johnson","Bob Smith","Carol White"]
STATUSES = ["Completed","Completed","Completed","Pending","Refunded"]

def rdate():
    s = datetime(2023,1,1)
    return (s + timedelta(days=random.randint(0,730))).strftime("%Y-%m-%d")

rows = []
for i in range(1000):
    c,cn = random.choice(CUSTOMERS)
    p,pn,up,cat = random.choice(PRODUCTS)
    q = random.randint(1,20)
    d = random.choice([0,0,0.05,0.10,0.15])
    rows.append({
        "order_id": f"ORD-{10000+i}",
        "order_date": rdate(),
        "customer_id": c,
        "customer_name": cn,
        "product_id": p,
        "product_name": pn,
        "category": cat,
        "unit_price": up,
        "quantity": q,
        "discount": d,
        "total_amount": round(up*q*(1-d),2),
        "region": random.choice(REGIONS),
        "sales_rep": random.choice(REPS),
        "status": random.choice(STATUSES)
    })

os.makedirs("E:\\Python\\sales_etl\\data\\raw", exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv("E:\\Python\\sales_etl\\data\\raw\\sales_data.csv", index=False)
print("Done! File saved to E:\\Python\\sales_etl\\data\\raw\\sales_data.csv")
print("Total rows:", len(df))