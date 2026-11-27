"""
questionnaire.py  --  STEP 1: define the questions, their numeric ranges and weights.
Change weights here and the whole system adapts. No other file needs editing.
"""

# name: (min, max, weight, kind)
#   kind = "scale"  -> closeness matters  (1-|a-b|/range)
#   kind = "time"   -> hour of day, circular handled in features.py
QUESTIONS = {
    "sleep_time":   {"min": 0, "max": 8,  "weight": 0.22, "label": "Bedtime (hours after 8 PM)"},
    "wake_time":    {"min": 0, "max": 8,  "weight": 0.10, "label": "Wake-up (hours after 4 AM)"},
    "study_silence":{"min": 1, "max": 5,  "weight": 0.16, "label": "Needs silence to study (1-5)"},
    "cleanliness":  {"min": 1, "max": 5,  "weight": 0.18, "label": "Cleanliness (1-5)"},
    "noise_level":  {"min": 1, "max": 5,  "weight": 0.12, "label": "Own noise / music level (1-5)"},
    "guests":       {"min": 1, "max": 5,  "weight": 0.12, "label": "Guests frequency (1-5)"},
    "social":       {"min": 1, "max": 5,  "weight": 0.04, "label": "Social / extrovert (1-5)"},
    "temperature":  {"min": 1, "max": 5,  "weight": 0.03, "label": "AC/Cold preference (1-5)"},
    "non_veg":      {"min": 0, "max": 1,  "weight": 0.03, "label": "Eats non-veg (0/1)"},
}

# HARD CONSTRAINT (deal-breaker), asymmetric:
#   smoker = 1 if the student smokes.  smoke_ok = 1 if the student is fine sharing with a smoker.
#   Pair (a,b) is BLOCKED if a smokes and b is not ok with it, or vice-versa.

# Sanity check: weights must sum to 1
assert abs(sum(q["weight"] for q in QUESTIONS.values()) - 1.0) < 1e-9
