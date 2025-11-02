from fastapi import APIRouter, Body
from app.utils.fuel_cost_calculator import calculate_fuel_costs
import pandas as pd
import os

router = APIRouter(prefix="/fuel", tags=["Fuel Cost Calculator"])

FUEL_COST_PATH = "/Users/souravpal/Desktop/cement-ai-platform/ingest-service/app/fuel_costs.csv"

@router.post("/recalculate")
def recalculate_fuel_costs(
    payload: dict = Body(
        default={
            "data": [
                {"Fuel": "Coal", "base_cost_t": 9000, "CV_MJ_per_kg": 25.0, "transport_t": 800, "handling_t": 200, "avail_idx": 0.90},
                {"Fuel": "PetCoke", "base_cost_t": 12000, "CV_MJ_per_kg": 30.0, "transport_t": 1200, "handling_t": 300, "avail_idx": 0.60}
            ],
            "scarcity_coef": 0.25
        }
    )
):
    fuels_data = payload.get("data", [])
    scarcity_coef = payload.get("scarcity_coef", 0.25)

    df = calculate_fuel_costs(fuel_data=fuels_data, scarcity_coef=scarcity_coef, save_csv=True)
    return {"message": "✅ Fuel costs recalculated.", "data": df.to_dict(orient="records")}


@router.get("/latest")
def get_latest_fuel_costs():
    """
    📄 Fetch the most recent fuel cost data from CSV (if exists).
    """
    if not os.path.exists(FUEL_COST_PATH):
        return {"error": "❌ fuel_costs.csv not found. Please recalculate first."}
    
    df = pd.read_csv(FUEL_COST_PATH)
    return {
        "message": "✅ Latest fuel cost data fetched successfully.",
        "data": df.to_dict(orient="records")
    }
