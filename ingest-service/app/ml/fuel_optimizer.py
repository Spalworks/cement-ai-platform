import pandas as pd
import numpy as np
# import xgboost as xgb
from scipy.optimize import minimize
from datetime import datetime
from app.utils.fuel_cost_calculator import calculate_fuel_costs
import os

# === Load model ===
MODEL_PATH = "/Users/souravpal/Desktop/cement-ai-platform/train-model/model/model.bst"

# model = xgb.Booster()
# if os.path.exists(MODEL_PATH):
#     model.load_model(MODEL_PATH)
#     print(f"✅ Loaded XGBoost model from {MODEL_PATH}")
# else:
#     raise FileNotFoundError(f"❌ Model file not found at {MODEL_PATH}")

# # === Kiln temperature prediction ===
# def predict_kiln_temp(sensor_dict: dict) -> float:
#     """
#     Predict kiln temperature using trained XGBoost model (.bst file).
#     """
#     try:
#         df = pd.DataFrame([sensor_dict])
#         dmatrix = xgb.DMatrix(df)
#         prediction = model.predict(dmatrix)
#         return float(prediction[0])
#     except Exception as e:
#         print(f"⚠️ Prediction failed: {e}")
#         # Fallback to default ideal kiln temperature
#         return 1400.0

# === Optimize fuel mix ===
def optimize_fuel_mix(predicted_temp: float):
    """
    Optimize the fuel mix for cement kiln operation.

    Automatically recalculates real-time Cost_per_GJ from the fuel cost calculator,
    ensures Coal ≥ 70%, and limits alternative fuels (Biomass + RDF + Tyre) ≤ 30%.

    Returns:
        result: scipy.optimize result object
        mix_df: DataFrame with optimal fuel shares
        metrics: dict with cost, emission, quality & savings vs 100% Coal
    """

    # --- 1️⃣ Fetch dynamic fuel costs ---
    fuels_df = calculate_fuel_costs(save_csv=False)

    # --- 2️⃣ Enrich with emission & quality data ---
    fuel_specs = {
        "CO2_per_GJ": {"Coal": 90, "PetCoke": 100, "Biomass": 40, "RDF": 35, "TyreChips": 50},
        "Quality": {"Coal": 9, "PetCoke": 9.5, "Biomass": 7, "RDF": 8, "TyreChips": 8.5},
    }
    fuels_df["CO2_per_GJ"] = fuels_df["Fuel"].map(fuel_specs["CO2_per_GJ"])
    fuels_df["Quality"] = fuels_df["Fuel"].map(fuel_specs["Quality"])

    # --- 3️⃣ Prepare data arrays ---
    cost = fuels_df["Cost_per_GJ"].values
    emission = fuels_df["CO2_per_GJ"].values
    quality = fuels_df["Quality"].values
    n = len(fuels_df)

    # --- 4️⃣ Initial guess ---
    x0 = np.ones(n) / n

    # --- 5️⃣ Constraints ---
    constraints = [
        {"type": "eq", "fun": lambda x: np.sum(x) - 1},                 # total share = 1
        {"type": "ineq", "fun": lambda x: np.dot(x, quality) - 8},      # quality ≥ 8
        {"type": "ineq", "fun": lambda x: x[0] - 0.70},                 # Coal ≥ 70%
        {"type": "ineq", "fun": lambda x: 0.30 - np.sum(x[2:])},        # Biomass+RDF+Tyre ≤ 30%
    ]

    # --- 6️⃣ Objective: minimize total cost + emission penalty ---
    def objective(x):
        return np.dot(x, cost) + 0.5 * np.dot(x, emission)

    # --- 7️⃣ Variable bounds (0–1) ---
    bounds = [(0, 1)] * n

    # --- 8️⃣ Run optimization ---
    result = minimize(
        objective,
        x0,
        bounds=bounds,
        constraints=constraints,
        method="SLSQP",
        options={"disp": False, "maxiter": 500}
    )

    # --- 9️⃣ Handle failed optimization safely ---
    if not result.success:
        print("⚠️ Optimization failed, using fallback equal mix.")
        x_opt = x0
    else:
        x_opt = result.x / np.sum(result.x)

    # --- 🔟 Compute metrics ---
    fuels_df["Energy_share_%"] = x_opt * 100
    metrics = {
        "cost": float(np.dot(x_opt, cost)),
        "emission": float(np.dot(x_opt, emission)),
        "quality": float(np.dot(x_opt, quality)),
    }

    # --- 🔹 Compare vs 100% Coal baseline ---
    baseline_cost = cost[0]
    baseline_emission = emission[0]
    metrics["cost_saving_vs_coal_%"] = round((1 - metrics["cost"] / baseline_cost) * 100, 2)
    metrics["CO2_saving_vs_coal_%"] = round((1 - metrics["emission"] / baseline_emission) * 100, 2)

    # --- ✅ Return clean outputs ---
    return result, fuels_df[["Fuel", "Energy_share_%"]], metrics
