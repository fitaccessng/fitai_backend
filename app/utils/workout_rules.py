def _exercise(name: str, duration: str, sets: str, reps: str, stage: str) -> dict:
    return {"exercise_name": name, "duration": duration, "sets": sets, "reps": reps, "stage": stage}


def build_workout_routines(
    goal: str,
    body_type: str,
    daily_minutes: int,
    gym_access: bool,
    fitness_level: str = "beginner",
) -> tuple[list[dict], list[dict], str]:
    equipment = "gym-based" if gym_access else "bodyweight and bands"
    intensity = "advanced" if fitness_level == "advanced" else "moderate" if fitness_level == "intermediate" else "controlled"
    morning = [
        _exercise("Dynamic warm-up", "5 min", "1", "full flow", "warm-up"),
        _exercise("Bodyweight squats" if fitness_level == "beginner" else "Goblet squats" if gym_access else "Air squats", "5 min", "2", "12", "light activation"),
        _exercise("Push-ups" if not gym_access else "Bench press", "10 min", "3", "10", "moderate intensity"),
        _exercise("Burpees" if fitness_level != "beginner" else "Fast mountain climbers", "5 min", "2", "40 sec", "high intensity"),
        _exercise("Stretch and breathing", "5 min", "1", "cool down", "cooldown"),
    ]
    evening = [
        _exercise("Walk or light cycle", "5 min", "1", "steady pace", "warm-up"),
        _exercise("Lunges", "5 min", "2", "10 each side", "light activation"),
        _exercise("Rows" if gym_access else "Resistance band pulls", "10 min", "3", "12", "moderate intensity"),
        _exercise("High knees" if goal == "calorie_deficit" else "Thrusters", "5 min", "2", "40 sec", "high intensity"),
        _exercise("Stretch and breathing", "5 min", "1", "cool down", "cooldown"),
    ]
    if daily_minutes <= 20:
        morning = [morning[0], morning[1], morning[2], morning[-1]]
        evening = [evening[0], evening[1], evening[2], evening[-1]]
    notes = f"{intensity.capitalize()} {equipment} program tuned for a {daily_minutes}-minute window with progressive intensity from warm-up to cooldown."
    return morning, evening, notes
