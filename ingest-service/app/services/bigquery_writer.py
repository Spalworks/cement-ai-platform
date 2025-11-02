import os
import json
import tempfile
from datetime import datetime
from google.cloud import bigquery

# Use ADC in production (Cloud Run service account)
if os.environ.get("GOOGLE_APPLICATION_CREDENTIALS") is None:
    print("Using default credentials from environment (Cloud Run service account)")

# BigQuery Configuration
PROJECT_ID = os.environ.get("PROJECT_ID", "gen-ai-demo-468815")
DATASET_ID = os.environ.get("BQ_DATASET", "cement_plant")
TABLE_ID = os.environ.get("BQ_TABLE", "sensor_data")

# Initialize BigQuery client
client = bigquery.Client(project=PROJECT_ID)

# Schema Columns (must match BigQuery table schema)
COLUMNS = [
    "sensor_id", "kiln_temp", "motor_load", "feeder_rate", "emissions", "vibration",
    "pressure", "fuel_rate", "raw_feed", "grinding_power",
    "hour", "minute", "hour_sin", "hour_cos", "minute_sin", "minute_cos",
    "prev_temp_1", "prev_temp_2", "prev_temp_3", "prev_temp_4", "prev_temp_5", "prev_temp_6",
    "rolling_3", "rolling_5", "rolling_7", "rolling_10",
    "motor_feeder", "motor_fuel", "motor_feeder_fuel",
    "grind_raw_ratio", "motor_emission", "fuel_pressure", "vibration_motor",
    "timestamp", "created_at"
]


def save_sensor_data(data: dict):
    """
    Save sensor data (JSON object) to BigQuery safely.
    Automatically converts datetimes and ensures schema compliance.
    """
    try:
        # Filter only valid schema columns & convert datetime
        row = {
            k: (v.isoformat() if isinstance(v, datetime) else v)
            for k, v in data.items() if k in COLUMNS
        }

        # Add created_at if missing
        if "created_at" not in row:
            row["created_at"] = datetime.utcnow().isoformat()

        # Prepare temp file in binary mode for BigQuery
        with tempfile.NamedTemporaryFile(mode="w+b", delete=True) as tmp_file:
            json_bytes = (json.dumps(row) + "\n").encode("utf-8")
            tmp_file.write(json_bytes)
            tmp_file.flush()
            tmp_file.seek(0)

            # Reference BigQuery table
            table_ref = client.dataset(DATASET_ID).table(TABLE_ID)

            # Load job configuration
            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
                write_disposition=bigquery.WriteDisposition.WRITE_APPEND
            )

            # Upload to BigQuery
            job = client.load_table_from_file(tmp_file, table_ref, job_config=job_config)
            job.result()  # Wait for the job to complete

        print(f"✅ Sensor data inserted into BigQuery at {row.get('timestamp', 'N/A')}")
    
    except Exception as e:
        print(f"❌ Failed to insert sensor data: {e}")


def get_latest_sensor_data():
    """
    Fetch the most recent sensor record from BigQuery.
    Returns the row as a Python dictionary or None if not found.
    """
    try:
        query = f"""
        SELECT *
        FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        ORDER BY timestamp DESC
        LIMIT 1
        """
        query_job = client.query(query)
        results = list(query_job.result())

        if not results:
            print("⚠️ No sensor data found in BigQuery.")
            return None

        latest_row = dict(results[0])
        print(f"✅ Latest sensor data fetched: {latest_row.get('timestamp', 'N/A')}")
        return latest_row

    except Exception as e:
        print(f"❌ Failed to fetch latest sensor data: {e}")
        return None
