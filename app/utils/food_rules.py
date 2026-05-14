from collections import defaultdict

HEALTHY = {"oats", "beans", "fish", "vegetables", "fruit", "brown rice", "eggs", "greek yogurt", "chicken"}
UNHEALTHY = {"soda", "fries", "donut", "pizza", "burger", "chips", "ice cream", "fried rice"}
REPLACEMENTS = {
    "soda": "infused water",
    "fries": "roasted sweet potatoes",
    "donut": "protein oats muffins",
    "pizza": "whole wheat flatbread wrap",
    "burger": "grilled turkey burger bowl",
    "chips": "nuts and carrots",
    "ice cream": "greek yogurt parfait",
    "fried rice": "vegetable quinoa",
}


def analyze_food_habits(dietary_habits: str) -> dict:
    tokens = [item.strip().lower() for item in dietary_habits.split(",") if item.strip()]
    grouped: dict[str, list] = defaultdict(list)
    for item in tokens:
        if item in HEALTHY:
            grouped["healthy"].append(item)
        elif item in UNHEALTHY:
            grouped["unhealthy"].append({"food": item, "replacement": REPLACEMENTS[item]})
        else:
            grouped["neutral"].append(item)
    return dict(grouped)


def build_weekly_meal_plan(food_analysis: dict, strategy: str) -> dict:
    breakfast = "Overnight oats, berries, and boiled eggs"
    lunch = "Chicken grain bowl with vegetables"
    dinner = "Baked fish with greens and sweet potatoes"
    if strategy == "calorie_surplus":
        breakfast = "Peanut butter oats, banana, and scrambled eggs"
        lunch = "Rice bowl with salmon, avocado, and beans"
        dinner = "Chicken pasta with vegetables and yogurt"
    if strategy == "calorie_deficit":
        lunch = "Lean chicken salad wrap with fruit"
        dinner = "Vegetable stir-fry with grilled protein"

    unhealthy = food_analysis.get("unhealthy", [])
    swap_line = ", ".join(item["replacement"] for item in unhealthy[:2]) or "fruit-forward smart swaps"
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return {
        day: {
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "focus": f"Use swaps like {swap_line}",
        }
        for day in days
    }

