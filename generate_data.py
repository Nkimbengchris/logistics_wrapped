import json
import random
import datetime
from faker import Faker
from pathlib import Path

# 🎓 Engineering Note:
# We use 'Faker' to generate realistic-looking test data.
# In a real job, you'd often use a subset of production data or tools like 'Synthea'.
# We are also intentionally introducing "Dirty Data" to test our pipeline later.

fake = Faker()
Faker.seed(42)  # 🎓 Reproducibility: Always seed your random generators!

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

NUM_USERS = 100
NUM_ORDERS = 500

def generate_users():
    print(f"Generating {NUM_USERS} users...")
    users = []
    for _ in range(NUM_USERS):
        user = {
            "user_id": fake.uuid4(),
            "name": fake.name(),
            "email": fake.email(),
            "address": fake.address(),
            "signup_date": fake.date_between(start_date='-2y', end_date='today').isoformat(),
            # 🎓 Schema Evolution Challenge: Some users might have a 'preferences' field, others won't.
            "preferences": {"marketing_opt_in": random.choice([True, False])} if random.random() > 0.5 else None
        }
        users.append(user)
    
    with open(DATA_DIR / "users.json", "w") as f:
        json.dump(users, f, indent=2)
    print("✅ users.json created")
    return users

def generate_orders(users):
    print(f"Generating {NUM_ORDERS} orders...")
    orders = []
    shipments = []
    
    for _ in range(NUM_ORDERS):
        user = random.choice(users)
        order_id = fake.uuid4()
        order_date = fake.date_between(start_date='-1y', end_date='today')
        
        # 🎓 Data Quality Challenge: 1% of orders have negative weight (Impossible!)
        weight = round(random.uniform(0.5, 20.0), 2)
        if random.random() < 0.01:
            weight = -5.0 
            
        items = [fake.word() for _ in range(random.randint(1, 5))]
        
        order = {
            "order_id": order_id,
            "user_id": user["user_id"],
            "order_date": order_date.isoformat(),
            "items": items,
            "total_weight_kg": weight,
            "status": random.choice(["DELIVERED", "SHIPPED", "PROCESSING", "CANCELLED"])
        }
        orders.append(order)
        
        # Generate Shipment if shipped/delivered
        if order["status"] in ["DELIVERED", "SHIPPED"]:
            shipment = {
                "shipment_id": fake.uuid4(),
                "order_id": order_id,
                "carrier": random.choice(["FedEx", "UPS", "USPS", "DHL"]),
                "distance_km": random.randint(10, 5000),
                "shipping_method": random.choice(["Standard", "Express", "Overnight"]),
                # 🎓 Schema Evolution: New field 'carbon_offset_g' added recently
                "carbon_offset_g": random.randint(0, 500) if order_date.month > 6 else None
            }
            shipments.append(shipment)

    with open(DATA_DIR / "orders.json", "w") as f:
        json.dump(orders, f, indent=2)
    print("✅ orders.json created")

    with open(DATA_DIR / "shipments.json", "w") as f:
        json.dump(shipments, f, indent=2)
    print("✅ shipments.json created")

if __name__ == "__main__":
    users = generate_users()
    generate_orders(users)
    print("\n🎉 Data Generation Complete! Check the 'data/' folder.")
