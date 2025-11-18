"""
Load balancing and traffic distribution
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import httpx
import json
from kafka import KafkaProducer
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Load Balancer Service", version="1.0.0")

# Kafka setup
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)



# Service URLs
API_GATEWAY_SERVICE_URL = os.getenv("API_GATEWAY_SERVICE_URL", "http://localhost:9049")
MONITORING_SERVICE_URL = os.getenv("MONITORING_SERVICE_URL", "http://localhost:9041")

# In-memory data store (for demo purposes)
data_db = {}


@app.get("/")
def health_check():
    return {"service": "applens-netflix-load-balancer-service", "status": "healthy", "port": 9050}


@app.get("/health")
def detailed_health():
    return {
        "service": "applens-netflix-load-balancer-service",
        "status": "healthy",
        "port": 9050,
        "version": "1.0.0"
    }



@app.get("/api/all")
def call_all():
    """Call applens-netflix-monitoring-service service"""
    try:
        with httpx.Client() as client:
            response = client.get(f"{MONITORING_SERVICE_URL}/monitoring/health/all")
            response.raise_for_status()
            return response.json()
    except httpx.RequestError as e:
        logger.error(f"Error calling applens-netflix-monitoring-service: {e}")
        raise HTTPException(status_code=503, detail="applens-netflix-monitoring-service unavailable")


@app.get("/api/routes")
def call_routes():
    """Call applens-netflix-api-gateway-service service"""
    try:
        with httpx.Client() as client:
            response = client.get(f"{API_GATEWAY_SERVICE_URL}/gateway/routes")
            response.raise_for_status()
            return response.json()
    except httpx.RequestError as e:
        logger.error(f"Error calling applens-netflix-api-gateway-service: {e}")
        raise HTTPException(status_code=503, detail="applens-netflix-api-gateway-service unavailable")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9050)
