import pandas as pd

# =========================================================
# MOCK INSURANCE DATABASE
# =========================================================

insurance_provider_mapping = {
    "Star Health": [
        "Ruby Hall Clinic",
        "Sahyadri Hospital"
    ],

    "HDFC Ergo": [
        "Jehangir Hospital",
        "CityCare Hospital"
    ],

    "ICICI Lombard": [
        "Ruby Hall Clinic",
        "AIIMS Pune"
    ],

    "Ayushman Bharat": [
        "AIIMS Pune"
    ]
}

# =========================================================
# INSURANCE SCORE ENGINE
# =========================================================

def calculate_insurance_score(
    hospital_name,
    provider,
    emergency=False,
    cashless=True
):

    score = 0
    reasons = []

    # ---------------------------------------------
    # Provider Match
    # ---------------------------------------------

    supported_hospitals = insurance_provider_mapping.get(
        provider,
        []
    )

    if hospital_name in supported_hospitals:
        score += 40
        reasons.append("Insurance provider accepted")

    # ---------------------------------------------
    # Cashless Support
    # ---------------------------------------------

    if cashless:
        score += 30
        reasons.append("Cashless treatment available")

    # ---------------------------------------------
    # Emergency Coverage
    # ---------------------------------------------

    if emergency:
        score += 20
        reasons.append("Emergency coverage supported")

    # ---------------------------------------------
    # Base Compatibility
    # ---------------------------------------------

    score += 10
    reasons.append("Basic insurance compatibility")

    # ---------------------------------------------
    # Final Score Limit
    # ---------------------------------------------

    score = min(score, 100)

    return score, reasons

# =========================================================
# INSURANCE BADGE ENGINE
# =========================================================

def get_insurance_badges(score):

    badges = []

    if score >= 85:
        badges.append("💳 Excellent Insurance Match")

    if score >= 70:
        badges.append("🏥 Cashless Friendly")

    if score >= 60:
        badges.append("🚑 Emergency Coverage")

    return badges