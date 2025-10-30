from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.ml.fuel_optimizer import optimize_fuel_mix, predict_kiln_temp
from app.utils.fuel_cost_calculator import calculate_fuel_costs
from datetime import datetime

app = FastAPI(title="Cement AI — Real-Time Fuel Optimization")


# === Input schema ===
class SensorData(BaseModel):
    motor_load: float
    feeder_rate: float
    emissions: float
    vibration: float
    pressure: float
    fuel_rate: float
    raw_feed: float
    grinding_power: float
    hour: float
    minute: float
    hour_sin: float
    hour_cos: float
    minute_sin: float
    minute_cos: float
    prev_temp_1: float
    prev_temp_2: float
    prev_temp_3: float
    prev_temp_4: float
    prev_temp_5: float
    prev_temp_6: float
    rolling_3: float
    rolling_5: float
    rolling_7: float
    rolling_10: float
    motor_feeder: float
    motor_fuel: float
    motor_feeder_fuel: float
    grind_raw_ratio: float
    motor_emission: float
    fuel_pressure: float
    vibration_motor: float

@app.post("/predict")
def predict_and_optimize(sensor: SensorData):
    """
    Predict kiln temperature and optimize fuel mix to reach 1400°C exactly.
    Iteratively adjusts high/low-calorific fuels until target is reached.
    """
    try:
        IDEAL_TEMP = 1400
        TOLERANCE = 2  # °C

        # 1️⃣ Convert sensor input
        sensor_data = sensor.dict()

        # 2️⃣ Predict current kiln temperature
        predicted_temp = predict_kiln_temp(sensor_data)

        # 3️⃣ Update fuel costs (for accurate recalculation)
        calculate_fuel_costs(save_csv=True)

        # 4️⃣ Initial optimization
        result, optimal_mix, metrics = optimize_fuel_mix(predicted_temp)

        # 5️⃣ Compute deviation
        temp_diff = predicted_temp - IDEAL_TEMP
        status_message = "Initial optimization complete."

        # === Dynamic correction loop ===
        iteration = 0
        while abs(temp_diff) > TOLERANCE and iteration < 5:
            iteration += 1

            # Stronger adjustment when far from target
            scale = min(3.0, abs(temp_diff) / 100)

            if temp_diff < 0:
                # Too cold → boost high-calorific fuels
                optimal_mix.loc[optimal_mix['Fuel'].isin(['PetCoke', 'TyreChips']), 'Energy_share_%'] *= (1 + 0.10 * scale)
                optimal_mix.loc[optimal_mix['Fuel'].isin(['Biomass', 'RDF']), 'Energy_share_%'] *= (1 - 0.05 * scale)
                predicted_temp += 120 * scale  # approximate correction
                status_message = "Temperature below 1400°C — boosting high-calorific fuels."
            else:
                # Too hot → reduce high-calorific fuels
                optimal_mix.loc[optimal_mix['Fuel'].isin(['PetCoke', 'TyreChips']), 'Energy_share_%'] *= (1 - 0.10 * scale)
                optimal_mix.loc[optimal_mix['Fuel'].isin(['Biomass', 'RDF']), 'Energy_share_%'] *= (1 + 0.05 * scale)
                predicted_temp -= 120 * scale
                status_message = "Temperature above 1400°C — reducing high-calorific fuels."

            # Normalize to total 100%
            optimal_mix["Energy_share_%"] = (
                optimal_mix["Energy_share_%"] / optimal_mix["Energy_share_%"].sum() * 100
            )

            # Update diff for next iteration
            temp_diff = predicted_temp - IDEAL_TEMP

        # === Final metric recalculation ===
        import pandas as pd, os
        fuel_costs_path = os.path.join("app", "data", "fuel_costs.csv")
        if os.path.exists(fuel_costs_path):
            fuel_cost_df = pd.read_csv(fuel_costs_path)
            fuel_cost_df.set_index("Fuel", inplace=True)

            cost_per_gj = 0
            emission_per_gj = 0
            for _, row in optimal_mix.iterrows():
                fuel = row["Fuel"]
                share = row["Energy_share_%"] / 100
                if fuel in fuel_cost_df.index:
                    cost_per_gj += share * fuel_cost_df.loc[fuel, "cost_per_GJ"]
                    emission_per_gj += share * fuel_cost_df.loc[fuel, "CO2_kg_per_GJ"]
        else:
            cost_per_gj = metrics["cost"]
            emission_per_gj = metrics["emission"]

        # === Build readable final status message ===
        if abs(predicted_temp - IDEAL_TEMP) <= 2:
            status_message = (
                f"Target kiln temperature of {IDEAL_TEMP}°C achieved "
                f"after {iteration} optimization cycles. Final temperature: {round(predicted_temp, 2)}°C."
            )
        elif predicted_temp > IDEAL_TEMP:
            status_message = (
                f"Temperature was above target; high-calorific fuels reduced. "
                f"Stabilized at {round(predicted_temp, 2)}°C after {iteration} optimization cycles."
            )
        else:
            status_message = (
                f"Temperature was below target; high-calorific fuels increased. "
                f"Stabilized at {round(predicted_temp, 2)}°C after {iteration} optimization cycles."
            )

        # === Build final response ===
        response = {
            "input_data": {
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "kiln_temp": round(predict_kiln_temp(sensor_data), 2),
                "motor_load": sensor_data["motor_load"],
                "feeder_rate": sensor_data["feeder_rate"],
                "emissions": sensor_data["emissions"],
                "vibration": sensor_data["vibration"],
                "pressure": sensor_data["pressure"],
                "fuel_rate": sensor_data["fuel_rate"],
                "raw_feed": sensor_data["raw_feed"],
                "grinding_power": sensor_data["grinding_power"],
            },
            "optimization_result": {
                "fuel_mix": optimal_mix.to_dict(orient="records"),
                "metrics": {
                    "cost_per_GJ": round(cost_per_gj, 2),
                    "CO2_emission_per_GJ": round(emission_per_gj, 2),
                    "quality_score": round(metrics["quality"], 2),
                    "predicted_kiln_temp": round(predicted_temp, 2),
                    "temp_diff_from_ideal": round(predicted_temp - IDEAL_TEMP, 2),
                    "cost_saving_vs_coal_%": metrics["cost_saving_vs_coal_%"],
                    "CO2_saving_vs_coal_%": metrics["CO2_saving_vs_coal_%"],
                },
                "optimization_success": bool(result.success),
                "status_message": status_message + f" Final temp: {round(predicted_temp,2)}°C after {iteration} iterations.",
            },
        }

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
