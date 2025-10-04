import random
from engine import PricingEngine

engine = PricingEngine()

categories_pool = ["hygiene", "personal care", "kitchen", "electronics", "stationery", "kids", "clothing - mens", "clothing - womens", "sports"]

def excel_column_name(n):
    name = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        name = chr(65 + r) + name
    return name

def random_categories(min_count=1, max_count=2):
    return random.sample(categories_pool, k=random.randint(min_count, max_count))

def generate_item(item_index, base_id=1001):
    item_id = base_id + item_index
    description = f"item - {excel_column_name(item_index + 1)}"
    cost = round(random.uniform(5, 30), 2)
    price = round(cost * random.uniform(1.2, 1.5), 2)
    stock = random.randint(10, 300)
    last_week_sale = random.randint(0, 60)
    category = random_categories()
    cart_categories = random_categories(2, 5)
    shipping_delay = random.randint(0, 10)
    season_demand_factor = round(random.uniform(0.9, 1.3), 2)

    return {
        "id": item_id,
        "description": description,
        "cost": cost,
        "currentPrice": price,
        "stock": stock,
        "category": category,
        "lastWeekSale": last_week_sale,
        "cart_categories": cart_categories,
        "shipping_delay": shipping_delay,
        "season_demand_factor": season_demand_factor
    }

# Generate and insert 20 items
for i in range(50):
    item = generate_item(i)
    engine.insert_item(item)

# ✅ Trigger optimal price calculation for a few items
for item_id in [1001, 1002, 1010]:
    result = engine.set_optimal_price(item_id)
    print(f"\n--- Optimal Price for Item ID {item_id} ---")
    print("Suggested Price:", result["optimal_price"])
    print("Explanation:")
    for line in result["explanation"]:
        print("-", line)
