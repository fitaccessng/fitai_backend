def calculate_bmi(weight_kg: float | None, height_cm: float | None) -> float | None:
    if not weight_kg or not height_cm:
        return None
    height_m = height_cm / 100
    return round(weight_kg / (height_m * height_m), 1)


def calculate_daily_calories(weight: float | None, height: float | None, age: int | None, gender: str | None) -> int | None:
    if not all([weight, height, age, gender]):
        return None
    base = 10 * weight + 6.25 * height - 5 * age
    base += 5 if gender == "male" else -161 if gender == "female" else -78
    return max(int(base * 1.35), 1200)


def calculate_goal_weeks(weight: float | None, target_weight: float | None) -> int | None:
    if not weight or not target_weight or weight == target_weight:
        return None
    delta = abs(target_weight - weight)
    weekly_change = 0.5
    return max(1, round(delta / weekly_change))


def determine_goal_strategy(weight: float | None, target_weight: float | None) -> str:
    if not weight or not target_weight:
        return "maintenance"
    if target_weight < weight:
        return "calorie_deficit"
    if target_weight > weight:
        return "calorie_surplus"
    return "maintenance"

