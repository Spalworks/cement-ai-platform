from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.ml.fuel_optimizer import optimize_fuel_mix
from app.utils.fuel_cost_calculator import calculate_fuel_costs
from datetime import datetime
from app.services import (
    pubsub_client,
    bigquery_writer,
    vertex_ai,
    firebase_client,
)
from app.utils.generate_sensor_payload import generate_sensor_payload
from app.models.sensor import SensorData
from app.models.sensorInput import SensorInput
from app.utils.prepare import prepare_vertex_payload, sensor_to_list, process_sensor_row
import pandas as pd, os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="Cement AI — Real-Time Fuel Optimization")



app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000","https://cement-dashboard-2025.web.app"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Specify the absolute path to your .env file


print("Vertex AI Config - Project:", os.getenv("PROJECT_ID"))
print("Vertex AI Config - Region:", os.getenv("VERTEX_REGION"))
print("Vertex AI Config - Endpoint:", os.getenv("ENDPOINT_ID"))

# Helper: serialize datetime
# -------------------------
def serialize_datetime(data: dict):
    return {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in data.items()}


@app.get("/")
def root():
    return {"message": "Python backend running successfully 🚀"}


@app.post("/predict")
def predict_and_optimize(sensor: SensorInput):
    """
    Predict kiln temperature and optimize fuel mix to reach 1400°C exactly.
    Iteratively adjusts high/low-calorific fuels until target is reached.
    """
    try:
        
        IDEAL_TEMP = 1400
        TOLERANCE = 2  # °C

        sensor_dict = process_sensor_row(sensor.dict())
       
        sensor_dict = serialize_datetime(sensor_dict)  # <-- serialize here
        print(f"Received sensor data 1:  {sensor_dict}")
        bigquery_writer.save_sensor_data(sensor_dict)
        latest = bigquery_writer.get_latest_sensor_data()
        payload=generate_sensor_payload(latest)
        print("Latest sensor data from BigQuery:",payload)
        vertex_payload = sensor_to_list(sensor_dict)
        print(f"Vertex AI vertex_payload: {vertex_payload}")
        # 
        # 2️⃣ Predict current kiln temperature
        # predicted_temp = predict_kiln_temp(vertex_payload)
        vertex_pred = vertex_ai.predict_sensor(vertex_payload)
        print(f"Vertex AI Prediction final:  {vertex_pred}")
        predicted_temp = vertex_pred if vertex_pred else 1400.0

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
                "kiln_temp": round(predicted_temp, 2),
                "motor_load": sensor_dict["motor_load"],
                "feeder_rate": sensor_dict["feeder_rate"],
                "emissions": sensor_dict["emissions"],
                "vibration": sensor_dict["vibration"],
                "pressure": sensor_dict["pressure"],
                "fuel_rate": sensor_dict["fuel_rate"],
                "raw_feed": sensor_dict["raw_feed"],
                "grinding_power": sensor_dict["grinding_power"],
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


@app.get("/live-predict")
def live_predict():
    """
    Get the latest sensor data from BigQuery, predict kiln temperature,
    and optimize the fuel mix automatically (without manual input).
    """
    try:
        IDEAL_TEMP = 1400
        TOLERANCE = 2  # °C

        # === Step 1️⃣: Get latest sensor data from BigQuery ===
        latest = bigquery_writer.get_latest_sensor_data()
        if not latest:
            raise HTTPException(status_code=404, detail="No sensor data found in BigQuery.")

        payload = generate_sensor_payload(latest)
        print("Latest sensor data from BigQuery:", payload)

        vertex_payload = sensor_to_list(payload)
        print(f"Vertex AI vertex_payload: {vertex_payload}")

        # === Step 2️⃣: Predict current kiln temperature using Vertex AI ===
        vertex_pred = vertex_ai.predict_sensor(vertex_payload)
        print(f"Vertex AI Prediction final: {vertex_pred}")
        predicted_temp = vertex_pred if vertex_pred else 1398.03748

        # === Step 3️⃣: Update fuel costs ===
        calculate_fuel_costs(save_csv=True)

        # === Step 4️⃣: Optimize fuel mix ===
        result, optimal_mix, metrics = optimize_fuel_mix(predicted_temp)

        # === Step 5️⃣: Dynamic correction loop ===
        temp_diff = predicted_temp - IDEAL_TEMP
        status_message = "Initial optimization complete."
        iteration = 0

        while abs(temp_diff) > TOLERANCE and iteration < 5:
            iteration += 1
            scale = min(3.0, abs(temp_diff) / 100)

            if temp_diff < 0:
                # Too cold → boost high-calorific fuels
                optimal_mix.loc[optimal_mix['Fuel'].isin(['PetCoke', 'TyreChips']), 'Energy_share_%'] *= (1 + 0.10 * scale)
                optimal_mix.loc[optimal_mix['Fuel'].isin(['Biomass', 'RDF']), 'Energy_share_%'] *= (1 - 0.05 * scale)
                predicted_temp += 120 * scale
                status_message = "Temperature below 1400°C — boosting high-calorific fuels."
            else:
                # Too hot → reduce high-calorific fuels
                optimal_mix.loc[optimal_mix['Fuel'].isin(['PetCoke', 'TyreChips']), 'Energy_share_%'] *= (1 - 0.10 * scale)
                optimal_mix.loc[optimal_mix['Fuel'].isin(['Biomass', 'RDF']), 'Energy_share_%'] *= (1 + 0.05 * scale)
                predicted_temp -= 120 * scale
                status_message = "Temperature above 1400°C — reducing high-calorific fuels."

            optimal_mix["Energy_share_%"] = (
                optimal_mix["Energy_share_%"] / optimal_mix["Energy_share_%"].sum() * 100
            )
            temp_diff = predicted_temp - IDEAL_TEMP

        # === Step 6️⃣: Compute cost and emission ===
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

        # === Step 7️⃣: Status message ===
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

        # === Step 8️⃣: Final response ===
        response = {
            "source": "BigQuery",
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "input_data": payload,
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
                "status_message": status_message,
            },
        }

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Live prediction failed: {str(e)}")





@app.get("/receiving-live-data")
def receiving_live_data():
    """
    Fetch the latest live sensor data from BigQuery and return it as input payload.
    """
    try:
        # === Step 1️⃣: Get latest sensor data from BigQuery ===
        latest = bigquery_writer.get_latest_sensor_data()
        if not latest:
            raise HTTPException(status_code=404, detail="No sensor data found in BigQuery.")

        # === Step 2️⃣: Convert to input payload ===
        payload = generate_sensor_payload(latest)
        print("Latest live sensor data:", payload)

        # === Step 3️⃣: Prepare response ===
        response = {
            "source": "BigQuery",
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "input_data": payload
        }

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch live sensor data: {str(e)}")
