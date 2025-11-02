import pandas as pd
from typing import List, Dict, Optional
from google.cloud import storage
import io
import os


def save_to_gcs(df: pd.DataFrame, gcs_path: str):
    """
    Uploads a pandas DataFrame as a CSV to Google Cloud Storage.
    Example gcs_path: gs://cement-ai-model-bucket/fuel_costs.csv
    """
    bucket_name = gcs_path.replace("gs://", "").split("/")[0]
    blob_path = "/".join(gcs_path.replace("gs://", "").split("/")[1:])

    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)

    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_path)
    blob.upload_from_string(csv_buffer.getvalue(), content_type="text/csv")

    print(f"✅ Uploaded to GCS: {gcs_path}")


def calculate_fuel_costs(
    fuel_data: Optional[List[Dict]] = None,
    scarcity_coef: float = 0.25,
    save_csv: bool = True,
    output_path: str = "gs://cement-ai-model-bucket/fuel_costs.csv"
):
    """
    Dynamically calculates Cost_per_GJ for all fuels,
    considering transport, handling & availability.

    Args:
        fuel_data: List of fuel parameter dictionaries. 
                   If None, defaults to static sample data.
        scarcity_coef: Multiplier for availability impact (default=0.25)
        save_csv: Whether to write to CSV file
        output_path: Path for CSV output file (local or GCS)
    """
    if fuel_data is None:
        fuel_data = [
            {"Fuel": "Coal", "base_cost_t": 9000, "CV_MJ_per_kg": 25.0, "transport_t": 800, "handling_t": 200, "avail_idx": 0.90},
            {"Fuel": "PetCoke", "base_cost_t": 12000, "CV_MJ_per_kg": 30.0, "transport_t": 1200, "handling_t": 300, "avail_idx": 0.60},
            {"Fuel": "Biomass", "base_cost_t": 4500, "CV_MJ_per_kg": 15.0, "transport_t": 1200, "handling_t": 400, "avail_idx": 0.80},
            {"Fuel": "RDF", "base_cost_t": 3500, "CV_MJ_per_kg": 12.0, "transport_t": 1500, "handling_t": 500, "avail_idx": 0.70},
            {"Fuel": "TyreChips", "base_cost_t": 6000, "CV_MJ_per_kg": 28.0, "transport_t": 1000, "handling_t": 400, "avail_idx": 0.60},
        ]

    rows = []
    for r in fuel_data:
        gJ_per_tonne = r["CV_MJ_per_kg"]
        total_tonne_cost = r["base_cost_t"] + r["transport_t"] + r["handling_t"]
        scarcity_mult = 1 + scarcity_coef * (1 - r["avail_idx"])
        final_cost_t = total_tonne_cost * scarcity_mult
        cost_per_GJ = final_cost_t / gJ_per_tonne

        rows.append({
            "Fuel": r["Fuel"],
            "Cost_per_GJ": round(cost_per_GJ, 2),
            "CO2_per_GJ": None,
            "Quality": None,
            "base_cost_t": r["base_cost_t"],
            "transport_t": r["transport_t"],
            "handling_t": r["handling_t"],
            "avail_idx": r["avail_idx"],
            "scarcity_mult": round(scarcity_mult, 3)
        })

    df = pd.DataFrame(rows)

    if save_csv:
        if output_path.startswith("gs://"):
            save_to_gcs(df, output_path)
        else:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            df.to_csv(output_path, index=False)
            print(f"✅ Saved locally at: {output_path}")

    return df


if __name__ == "__main__":
    calculate_fuel_costs(save_csv=True)
