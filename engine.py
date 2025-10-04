from collections import defaultdict
from statistics import mean


class PricingEngine:
    def __init__(self):
        self.inventory = {}  # item_id -> item
        self.category_table = defaultdict(set)

    def insert_item(self, item):
        item_id = item["id"]
        self.inventory[item_id] = item
        for category in item["category"]:
            self.category_table[category].add(item_id)

    def delete_item(self, item_id):
        if item_id not in self.inventory:
            return
        item = self.inventory[item_id]
        for category in item["category"]:
            self.category_table[category].discard(item_id)
            if not self.category_table[category]:
                del self.category_table[category]
        del self.inventory[item_id]

    def get_category_analytics(self):
        analytics = {}
        for category, item_ids in self.category_table.items():
            items = [self.inventory[i] for i in item_ids if i in self.inventory]
            if not items:
                continue
            avg_cost = mean(item["cost"] for item in items)
            avg_price = mean(item["currentPrice"] for item in items)
            avg_profit = avg_price - avg_cost
            analytics[category] = {
                "itemIds": item_ids,
                "avgCost": avg_cost,
                "avgPrice": avg_price,
                "avgProfit": avg_profit
            }
        return analytics

    def set_optimal_price(self, item_id):
        """
        Compute optimal price for the item with given ID, using internal state only.
        """
        if item_id not in self.inventory:
            return {"error": "Item not found."}

        item = self.inventory[item_id]
        cost = item["cost"]
        stock = item["stock"]
        last_week_sale = item.get("lastWeekSale", 0)
        categories = item.get("category", [])

        cart_categories = item.get("cart_categories", [])
        season_factor = item.get("season_demand_factor", 1.0)
        shipping_delay = item.get("shipping_delay", 0)

        category_analytics = self.get_category_analytics()

        relevant = [c for c in categories if c in category_analytics]
        if not relevant:
            baseline_price = cost * 1.3
            explanation = ["No category match — used 30% markup"]
        else:
            avg_prices = [category_analytics[c]["avgPrice"] for c in relevant]
            baseline_price = mean(avg_prices)
            explanation = [f"Used avg category price of {baseline_price:.2f} from categories: {', '.join(relevant)}"]

        # Stock-based factor
        if stock < 20:
            urgency_factor = 1.05
            explanation.append("Low stock — applied urgency factor 1.05")
        elif stock > 200:
            urgency_factor = 0.95
            explanation.append("High stock — applied overstock discount factor 0.95")
        else:
            urgency_factor = 1.0

        # Sales velocity
        if last_week_sale > 30:
            velocity_factor = 1.1
            explanation.append("High sales velocity — increased price by 10%")
        elif last_week_sale == 0 and stock > 100:
            velocity_factor = 0.85
            explanation.append("Dead stock — reduced price by 15%")
        else:
            velocity_factor = 1.0

        # Cart-based factor
        if any(cart_categories.count(cat) >= 2 for cat in categories):
            cart_factor = 0.9
            explanation.append("Frequent category in cart — applied 10% discount")
        else:
            cart_factor = 1.0

        # Seasonal factor
        if season_factor != 1.0:
            explanation.append(f"Seasonal demand factor applied: {season_factor}")
        else:
            explanation.append("No seasonal adjustment")

        # Shipping delay
        if shipping_delay > 5:
            logistics_factor = 0.95
            explanation.append("Slow shipping — reduced price by 5%")
        else:
            logistics_factor = 1.0

        # Final price calculation
        price = baseline_price * urgency_factor * velocity_factor * cart_factor * season_factor * logistics_factor

        # Minimum margin
        min_price = cost * 1.2
        if price < min_price:
            price = min_price
            explanation.append(f"Enforced minimum margin — price raised to {min_price:.2f}")

        return {
            "current_price": item.get("currentPrice"),
            "optimal_price": round(price, 2),
            "explanation": explanation,
            "item_id": item_id,
            "item_name": item.get("description")
        }

    def update_item(self, item_id, updates: dict):
        """
        Update an item with new fields (e.g., delay, cart_categories).
        """
        if item_id not in self.inventory:
            return False
        self.inventory[item_id].update(updates)
        return True

    def get_item_by_id(self, item_id):
        return self.inventory.get(item_id)

    def print_inventory(self):
        for item_id, item in self.inventory.items():
            print(f"{item_id}: {item}")

    def print_category_table(self):
        analytics = self.get_category_analytics()
        for cat, data in analytics.items():
            print(f"Category: {cat}, Avg Price: {data['avgPrice']:.2f}, Avg Cost: {data['avgCost']:.2f}, Avg Profit: {data['avgProfit']:.2f}")
