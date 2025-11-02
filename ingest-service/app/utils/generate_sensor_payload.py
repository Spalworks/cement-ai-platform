import random
import math
from datetime import datetime, timezone


def generate_sensor_payload(base_data: dict):
    """
    Generate realistic sensor data with minor noise, derived metrics,
    and formatted timestamps for model prediction or ingestion.
    """
    try:
        sensor_data = {}

        # Core numeric readings with noise simulation
        sensor_data["sensor_id"] = base_data.get("sensor_id", "sensor-001")
        sensor_data["kiln_temp"] = base_data["kiln_temp"] + random.uniform(-50, 50)
        sensor_data["motor_load"] = base_data["motor_load"] * random.uniform(0.3, 1.5)
        sensor_data["feeder_rate"] = base_data["feeder_rate"] * random.uniform(0.05, 0.2)
        sensor_data["emissions"] = base_data["emissions"] * random.uniform(0.05, 0.2)
        sensor_data["vibration"] = base_data["vibration"] * random.uniform(5, 25)
        sensor_data["pressure"] = base_data["pressure"] * random.uniform(50, 120)
        sensor_data["fuel_rate"] = base_data["fuel_rate"] * random.uniform(2, 5)
        sensor_data["raw_feed"] = base_data["raw_feed"] * random.uniform(2, 3)
        sensor_data["grinding_power"] = base_data["grinding_power"] * random.uniform(1.8, 2.5)

        # Time features
        now = datetime.now(timezone.utc)
        sensor_data["hour"] = now.hour
        sensor_data["minute"] = now.minute
        sensor_data["hour_sin"] = math.sin(2 * math.pi * now.hour / 24)
        sensor_data["hour_cos"] = math.cos(2 * math.pi * now.hour / 24)
        sensor_data["minute_sin"] = math.sin(2 * math.pi * now.minute / 60)
        sensor_data["minute_cos"] = math.cos(2 * math.pi * now.minute / 60)

        # Rolling temperatures (simulated)
        base_temp = sensor_data["kiln_temp"]
        for i in range(1, 7):
            sensor_data[f"prev_temp_{i}"] = max(0.0, base_temp - i * random.uniform(0.5, 2.5))

        for r in [3, 5, 7, 10]:
            sensor_data[f"rolling_{r}"] = base_temp

        # Derived metrics
        sensor_data["motor_feeder"] = sensor_data["motor_load"] + sensor_data["feeder_rate"]
        sensor_data["motor_fuel"] = sensor_data["motor_load"] / (sensor_data["fuel_rate"] + 1e-5)
        sensor_data["motor_feeder_fuel"] = (
            sensor_data["motor_load"] * sensor_data["feeder_rate"] / (sensor_data["fuel_rate"] + 1e-5)
        )
        sensor_data["grind_raw_ratio"] = sensor_data["grinding_power"] / (sensor_data["raw_feed"] + 1e-5)
        sensor_data["motor_emission"] = sensor_data["motor_load"] * sensor_data["emissions"]
        sensor_data["fuel_pressure"] = sensor_data["fuel_rate"] * sensor_data["pressure"]
        sensor_data["vibration_motor"] = sensor_data["vibration"] * sensor_data["motor_load"]

        # Timestamp fields
        sensor_data["timestamp"] = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
        sensor_data["created_at"] = datetime.now(timezone.utc).isoformat()

        print(f"Received sensor data: {sensor_data}")
        return sensor_data

    except Exception as e:
        print(f"❌ Failed to generate sensor data: {e}")
        return None

