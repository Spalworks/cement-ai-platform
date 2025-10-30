import pandas as pd
import numpy as np
import xgboost as xgb
from scipy.optimize import minimize
from datetime import datetime
import os
import time

# === CONFIG ===
MODEL_PATH = "model.bst"
FUEL_DATA_PATH = "fuel_properties.csv"
OUTPUT_LOG = "fuel_optimization_log.csv"

# === Load trained kiln temperature model ===
model = xgb.Booster()
model.load_model(MODEL_PATH)

# === Load fuel data ===
fuels = pd.read_csv(FUEL_DATA_PATH)
fuels["GJ_per_tonne"] = fuels["CV_MJ_per_kg"]
fuels["Cost_per_GJ"] = fuels["Cost_INR_per_tonne"] / fuels["GJ_per_tonne"]

# === Function: predict kiln temperature ===
def predict_kiln_temp(feature_dict):
    df = pd.DataFrame([feature_dict])
    dmatrix = xgb.DMatrix(df)
    pred = model.predict(dmatrix)[0]
    return pred

# === Function: fuel optimization ===
def optimize_fuel_mix(target_temp, w_cost=0.5, w_emission=0.3, w_quality=0.2):
    def objective(x):
        cost = np.sum(x * fuels["Cost_per_GJ"])
        emission = np.sum(x * fuels["CO2_kg_per_GJ"])
        quality = np.sum(x * fuels["Quality_score"])
        penalty = np.abs(target_temp - 1450) / 100  # penalize deviation from ideal
        return (w_cost * cost) + (w_emission * emission) - (w_quality * quality) + penalty

    def quality_constraint(x):
        return np.sum(x * fuels["Quality_score"]) - 8.0

    def total_share_constraint(x):
        return np.sum(x) - 1

    x0 = np.ones(len(fuels)) / len(fuels)
    bounds = [(0, 1)] * len(fuels)
    constraints = [
        {"type": "eq", "fun": total_share_constraint},
        {"type": "ineq", "fun": quality_constraint}
    ]

    result = minimize(objective, x0, bounds=bounds, constraints=constraints)
    return result

# === Function: run one optimization cycle ===
def run_cycle(sensor_data):
    # 1. Predict kiln temperature
    predicted_temp = predict_kiln_temp(sensor_data)
    
    # 2. Optimize fuel mix based on predicted temperature
    result = optimize_fuel_mix(predicted_temp)
    
    # 3. Summarize output
    optimal_mix = pd.DataFrame({
        "Fuel": fuels["Fuel"],
        "Energy_share_%": result.x * 100
    })

    opt_cost = np.sum(result.x * fuels["Cost_per_GJ"])
    opt_emission = np.sum(result.x * fuels["CO2_kg_per_GJ"])
    opt_quality = np.sum(result.x * fuels["Quality_score"])

    # 4. Log result
    summary = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "predicted_kiln_temp": round(predicted_temp, 2),
        "opt_cost": round(opt_cost, 2),
        "opt_emission": round(opt_emission, 2),
        "opt_quality": round(opt_quality, 2)
    }
    for i, row in optimal_mix.iterrows():
        summary[f"{row['Fuel']}_share_%"] = round(row['Energy_share_%'], 2)

    log_exists = os.path.exists(OUTPUT_LOG)
    pd.DataFrame([summary]).to_csv(OUTPUT_LOG, mode='a', index=False, header=not log_exists)

    print(f"\n=== {summary['timestamp']} ===")
    print(f"Predicted Kiln Temp: {predicted_temp:.2f} °C")
    print(optimal_mix.round(2))
    print(f"Cost: ₹{opt_cost:.2f}, CO₂: {opt_emission:.2f} kg/GJ, Quality: {opt_quality:.2f}")

# === Simulate continuous monitoring (or integrate with live sensor API) ===
if __name__ == "__main__":
    print("🚀 Real-Time Fuel Optimization Started...")

    # Simulated input example
    simulated_sensor_data = {
        "motor_load": 95.0,
        "feeder_rate": 380.0,
        "emissions": 450.0,
        "vibration": 2.5,
        "pressure": 980.0,
        "fuel_rate": 11.0,
        "raw_feed": 320.0,
        "grinding_power": 4900.0,
        "hour": 12.0,
        "minute": 30.0,
        "hour_sin": 0.5,
        "hour_cos": -0.866,
        "minute_sin": 0.743,
        "minute_cos": -0.669,
        "prev_temp_1": 1460,
        "prev_temp_2": 1458,
        "prev_temp_3": 1457,
        "prev_temp_4": 1456,
        "prev_temp_5": 1455,
        "prev_temp_6": 1454,
        "rolling_3": 1458,
        "rolling_5": 1456,
        "rolling_7": 1455,
        "rolling_10": 1454,
        "motor_feeder": 36100,
        "motor_fuel": 8.63,
        "motor_feeder_fuel": 3454,
        "grind_raw_ratio": 15.31,
        "motor_emission": 42750,
        "fuel_pressure": 10780,
        "vibration_motor": 237.5
    }

    # Simulate multiple cycles (in production this would come from sensors)
    for i in range(5):
        run_cycle(simulated_sensor_data)
        time.sleep(3)
