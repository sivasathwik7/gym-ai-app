"""
All numeric fitness formulas live here in one place, documented, so they're
easy to audit. These are widely-used population-level estimates, NOT medical
measurements — every consumer of this module should present results as such.
"""

from app.models.user import Gender, ActivityLevel, Goal

ACTIVITY_MULTIPLIERS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.light: 1.375,
    ActivityLevel.moderate: 1.55,
    ActivityLevel.active: 1.725,
    ActivityLevel.very_active: 1.9,
}

# kcal/day adjustment applied to TDEE depending on goal
GOAL_CALORIE_ADJUSTMENT = {
    Goal.weight_loss: -500,
    Goal.fat_loss: -400,
    Goal.muscle_gain: 300,
    Goal.strength_gain: 200,
    Goal.body_recomposition: -150,
    Goal.general_fitness: 0,
    Goal.endurance: 100,
}

# grams of protein per kg bodyweight, by goal
GOAL_PROTEIN_PER_KG = {
    Goal.weight_loss: 2.0,
    Goal.fat_loss: 2.0,
    Goal.muscle_gain: 1.8,
    Goal.strength_gain: 1.8,
    Goal.body_recomposition: 2.0,
    Goal.general_fitness: 1.4,
    Goal.endurance: 1.4,
}


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: Gender | None) -> float:
    """Mifflin-St Jeor equation."""
    base = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    if gender == Gender.male:
        return round(base + 5, 0)
    if gender == Gender.female:
        return round(base - 161, 0)
    # Unknown/other: average the male/female offset
    return round(base - 78, 0)


def calculate_tdee(bmr: float, activity_level: ActivityLevel | None) -> float:
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.375)
    return round(bmr * multiplier, 0)


def calculate_calorie_target(tdee: float, goal: Goal | None) -> float:
    adjustment = GOAL_CALORIE_ADJUSTMENT.get(goal, 0)
    return max(1200, round(tdee + adjustment, 0))


def calculate_protein_target(weight_kg: float, goal: Goal | None) -> float:
    per_kg = GOAL_PROTEIN_PER_KG.get(goal, 1.6)
    return round(weight_kg * per_kg, 0)


def calculate_all_metrics(weight_kg: float | None, height_cm: float | None, age: int | None,
                           gender: Gender | None, activity_level: ActivityLevel | None,
                           goal: Goal | None) -> dict:
    """Returns None for any metric whose required inputs are missing."""
    result = {"bmi": None, "bmr": None, "tdee": None, "calorie_target": None, "protein_target_g": None}
    if weight_kg and height_cm:
        result["bmi"] = calculate_bmi(weight_kg, height_cm)
    if weight_kg and height_cm and age:
        bmr = calculate_bmr(weight_kg, height_cm, age, gender)
        result["bmr"] = bmr
        tdee = calculate_tdee(bmr, activity_level)
        result["tdee"] = tdee
        result["calorie_target"] = calculate_calorie_target(tdee, goal)
    if weight_kg:
        result["protein_target_g"] = calculate_protein_target(weight_kg, goal)
    return result


def epley_1rm(weight_kg: float, reps: int) -> float:
    """Estimated one-rep max via the Epley formula. Exact at reps=1."""
    if reps <= 1:
        return round(weight_kg, 1)
    return round(weight_kg * (1 + reps / 30), 1)


def set_volume(weight_kg: float | None, reps: int | None) -> float:
    return round((weight_kg or 0) * (reps or 0), 1)
