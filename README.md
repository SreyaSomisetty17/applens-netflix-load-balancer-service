# Load Balancer Service

Microservice for load balancing and traffic distribution in the Netflix platform.

## Features
- Load balancing and traffic distribution

## Endpoints
- `GET /` - Health check
- `GET /health` - Detailed health status

## Environment Variables
- `KAFKA_BOOTSTRAP_SERVERS` - Kafka broker address (default: localhost:9092)

## Running
```bash
pip install -r requirements.txt
python app.py
```

Service runs on port 9050
