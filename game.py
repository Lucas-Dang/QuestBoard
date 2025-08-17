# game.py — XP/coins/streak math (spec rules)

from math import floor

# -------- Base XP by type --------
BASE_XP = {
    "one_off": 10,
    "daily": 8,
    "weekly": 15,
    "monthly": 25,
    "quest_step": 15,   # "quest" in spec → our type name is quest_step
}

# Difficulty multipliers
DIFF_MUL = {"easy": 1.0, "normal": 1.5, "hard": 2.0, "boss": 3.0}

# Coins base by type
BASE_COINS = {
    "daily": 1, "weekly": 2, "monthly": 3, "quest_step": 2, "one_off": 1
}

def level_curve(n: int) -> int:
    # level_n = round(50 * n * (1 + 0.2*n))
    return round(50 * n * (1 + 0.2 * n))

def streak_bonus_mult(streak_days: int) -> float:
    """
    +3% per day (cap +25%)
    milestones 10/50/100 add +5% each (max +40% total)
    returns multiplier (e.g., 1.18)
    """
    linear = min(streak_days * 0.03, 0.25)
    milestone = 0.0
    if streak_days >= 10:  milestone += 0.05
    if streak_days >= 50:  milestone += 0.05
    if streak_days >= 100: milestone += 0.05
    total = min(linear + milestone, 0.40)
    return 1.0 + total

def anti_grind_xp_mult(estimate_min: int, tiny_done_today: int) -> float:
    """
    - if estimate < 5m → 0 XP
    - count “tiny” (≤10m) items: after 5/day −20%, after 8/day −40% (tiny only)
    """
    if estimate_min < 5:
        return 0.0
    if estimate_min <= 10:
        if tiny_done_today > 8: return 0.60
        if tiny_done_today > 5: return 0.80
    return 1.0

def base_xp(task_type: str) -> int:
    return BASE_XP.get(task_type, 0)

def award_xp(task_type: str, difficulty: str, estimate_min: int,
             tiny_done_today: int, streak_days: int = 0) -> int:
    bx = base_xp(task_type)
    mul = DIFF_MUL.get(difficulty, 1.0)
    grind = anti_grind_xp_mult(estimate_min, tiny_done_today)
    streak = streak_bonus_mult(streak_days)
    xp = bx * mul * grind * streak
    return int(round(xp))

def award_coins(task_type: str, difficulty: str, streak_days: int = 0) -> int:
    """
    Coins: Daily 1, Weekly 2, Monthly 3, Quest 2, One-off 1
    Apply difficulty & (Daily/Weekly) streak; coins = max(base, floor(base*mult))
    Streak applies only to Daily/Weekly per spec.
    """
    base = BASE_COINS.get(task_type, 0)
    mul = DIFF_MUL.get(difficulty, 1.0)
    streak_mul = 1.0
    if task_type in ("daily", "weekly"):
        streak_mul = streak_bonus_mult(streak_days)
    coins = floor(base * mul * streak_mul)
    return max(base, coins)

# Freeze tokens rules (store logic elsewhere)
FREEZE_COST = 15
FREEZE_START = 2
FREEZE_MAX = 4

# Fail window helper (07:00 next day for missed Daily)
def daily_fail_cutoff(hour=7):
    """Return hour used as cutoff; actual clock logic handled in scheduler."""
    return hour
    # e.g., 7 AM next day for Daily tasks