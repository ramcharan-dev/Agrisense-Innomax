"""
Fertilizer Recommendation Engine
Calculates NPK requirements based on soil health, crop, and stage
"""
from typing import Dict, List, Optional
from decimal import Decimal
from datetime import date, timedelta

# Crop NPK requirements (kg/ha for entire season)
CROP_NPK_REQUIREMENTS = {
    "rice": {"N": 120, "P": 60, "K": 40},
    "wheat": {"N": 120, "P": 60, "K": 40},
    "maize": {"N": 150, "P": 75, "K": 40},
    "cotton": {"N": 120, "P": 60, "K": 60},
    "sugarcane": {"N": 250, "P": 115, "K": 115},
    "groundnut": {"N": 25, "P": 50, "K": 75},
    "soybean": {"N": 30, "P": 60, "K": 40},
    "tomato": {"N": 150, "P": 100, "K": 100},
    "chilli": {"N": 150, "P": 75, "K": 75},
}

# Fertilizer products with NPK content (%)
FERTILIZER_PRODUCTS = {
    "Urea": {"N": 46, "P": 0, "K": 0, "price_per_kg": 6.0},
    "DAP": {"N": 18, "P": 46, "K": 0, "price_per_kg": 27.0},
    "MOP": {"N": 0, "P": 0, "K": 60, "price_per_kg": 17.0},
    "SSP": {"N": 0, "P": 16, "K": 0, "price_per_kg": 8.0},
    "NPK_19_19_19": {"N": 19, "P": 19, "K": 19, "price_per_kg": 25.0},
    "NPK_10_26_26": {"N": 10, "P": 26, "K": 26, "price_per_kg": 24.0},
}


def calculate_npk_requirement(
        crop: str,
        soil_n: Optional[float],
        soil_p: Optional[float],
        soil_k: Optional[float],
        area_ha: float,
        crop_stage: str = "full_season"
) -> Dict[str, float]:
    """
    Calculate NPK requirement based on crop and soil health

    Args:
        crop: Crop name
        soil_n, soil_p, soil_k: Soil nutrient levels (kg/ha)
        area_ha: Field area in hectares
        crop_stage: Growth stage

    Returns:
        {"N": float, "P": float, "K": float} in kg
    """
    crop_lower = crop.lower()
    if crop_lower not in CROP_NPK_REQUIREMENTS:
        crop_lower = "rice"  # Default

    crop_req = CROP_NPK_REQUIREMENTS[crop_lower]

    # Calculate deficiency
    n_deficit = max(0, crop_req["N"] - (soil_n or 0))
    p_deficit = max(0, crop_req["P"] - (soil_p or 0))
    k_deficit = max(0, crop_req["K"] - (soil_k or 0))

    # Adjust for crop stage
    stage_multipliers = {
        "sowing": 0.3,
        "vegetative": 0.4,
        "flowering": 0.2,
        "maturity": 0.1,
        "full_season": 1.0
    }
    multiplier = stage_multipliers.get(crop_stage, 1.0)

    return {
        "N": round(n_deficit * area_ha * multiplier, 2),
        "P": round(p_deficit * area_ha * multiplier, 2),
        "K": round(k_deficit * area_ha * multiplier, 2)
    }


def optimize_fertilizer_cost(
        n_required: float,
        p_required: float,
        k_required: float
) -> List[Dict]:
    """
    Optimize fertilizer combination for minimum cost

    Returns:
        List of fertilizer products with quantities and costs
    """
    # Simple greedy optimization
    # Priority: Meet P first (most expensive), then K, then N

    products = []
    remaining_n = n_required
    remaining_p = p_required
    remaining_k = k_required

    # Meet Phosphorus requirement with DAP
    if remaining_p > 0:
        dap_kg = (remaining_p / FERTILIZER_PRODUCTS["DAP"]["P"]) * 100
        products.append({
            "name": "DAP",
            "quantity_kg": round(dap_kg, 2),
            "cost": round(dap_kg * FERTILIZER_PRODUCTS["DAP"]["price_per_kg"], 2),
            "npk_ratio": "18-46-0",
            "nutrients_provided": {
                "N": round(dap_kg * 0.18, 2),
                "P": round(dap_kg * 0.46, 2),
                "K": 0
            }
        })
        remaining_n -= dap_kg * 0.18
        remaining_p = 0

    # Meet Potassium requirement with MOP
    if remaining_k > 0:
        mop_kg = (remaining_k / FERTILIZER_PRODUCTS["MOP"]["K"]) * 100
        products.append({
            "name": "MOP",
            "quantity_kg": round(mop_kg, 2),
            "cost": round(mop_kg * FERTILIZER_PRODUCTS["MOP"]["price_per_kg"], 2),
            "npk_ratio": "0-0-60",
            "nutrients_provided": {
                "N": 0,
                "P": 0,
                "K": round(mop_kg * 0.60, 2)
            }
        })
        remaining_k = 0

    # Meet remaining Nitrogen with Urea
    if remaining_n > 0:
        urea_kg = (remaining_n / FERTILIZER_PRODUCTS["Urea"]["N"]) * 100
        products.append({
            "name": "Urea",
            "quantity_kg": round(urea_kg, 2),
            "cost": round(urea_kg * FERTILIZER_PRODUCTS["Urea"]["price_per_kg"], 2),
            "npk_ratio": "46-0-0",
            "nutrients_provided": {
                "N": round(urea_kg * 0.46, 2),
                "P": 0,
                "K": 0
            }
        })

    return products


def calculate_application_schedule(
        sowing_date: date,
        crop: str
) -> List[Dict]:
    """
    Calculate fertilizer application schedule

    Returns:
        List of application timings
    """
    schedules = {
        "rice": [
            {"stage": "Basal", "days_after_sowing": 0, "n_percent": 50, "p_percent": 100, "k_percent": 50},
            {"stage": "Tillering", "days_after_sowing": 21, "n_percent": 25, "p_percent": 0, "k_percent": 25},
            {"stage": "Panicle", "days_after_sowing": 42, "n_percent": 25, "p_percent": 0, "k_percent": 25},
        ],
        "wheat": [
            {"stage": "Basal", "days_after_sowing": 0, "n_percent": 50, "p_percent": 100, "k_percent": 100},
            {"stage": "CRI", "days_after_sowing": 21, "n_percent": 25, "p_percent": 0, "k_percent": 0},
            {"stage": "Flowering", "days_after_sowing": 60, "n_percent": 25, "p_percent": 0, "k_percent": 0},
        ],
    }

    crop_schedule = schedules.get(crop.lower(), schedules["rice"])

    application_dates = []
    for app in crop_schedule:
        app_date = sowing_date + timedelta(days=app["days_after_sowing"])
        application_dates.append({
            "stage": app["stage"],
            "date": app_date.isoformat(),
            "n_percent": app["n_percent"],
            "p_percent": app["p_percent"],
            "k_percent": app["k_percent"]
        })

    return application_dates