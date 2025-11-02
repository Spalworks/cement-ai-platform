from google.cloud import aiplatform
import os
import json
from dotenv import load_dotenv
# Specify the absolute path to your .env file
PROJECT_ID = os.getenv("PROJECT_ID")
REGION = os.getenv("VERTEX_REGION")
ENDPOINT_ID = os.getenv("ENDPOINT_ID")

print(f"Vertex AI Config - Project: {PROJECT_ID}, Region: {REGION}, Endpoint: {ENDPOINT_ID}")
aiplatform.init(project=PROJECT_ID, location=REGION)

def predict_sensor(vertex_payload):
    """Send numeric payload to Vertex AI endpoint."""
    try:
        # Ensure clean numeric payload (list of lists)
        instances = [vertex_payload]
        endpoint = aiplatform.Endpoint(endpoint_name=ENDPOINT_ID)
      

        # Prediction call
        prediction = endpoint.predict(instances=instances)

        print("✅ Prediction successful")
        print("Raw Response:", prediction)
        return prediction.predictions[0] if prediction.predictions else None

    except Exception as e:
        print("❌ Error calling Vertex AI endpoint:", e)
        return None
