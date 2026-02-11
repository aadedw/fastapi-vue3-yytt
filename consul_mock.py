#!/usr/bin/env python3
"""
Consul Mock Service
This service mocks the Consul HTTP API for service discovery, allowing APISIX to work with it.
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI()

# Mock services data
SERVICES = {
    "apps": {
        "Address": "ruoyi-fastapi-apps",
        "ServicePort": 9099,
        "ServiceName": "apps"
    },
    "core": {
        "Address": "ruoyi-fastapi-backend",
        "ServicePort": 9099,
        "ServiceName": "core"
    }
}

@app.get("/v1/catalog/services")
async def get_services():
    """Return all registered services."""
    return {
        "apps": [],
        "core": []
    }

@app.get("/v1/catalog/service/{service_name}")
async def get_service(service_name: str):
    """Return service instances for a specific service."""
    if service_name in SERVICES:
        service = SERVICES[service_name]
        return [{
            "Node": service_name,
            "Address": service["Address"],
            "ServiceName": service["ServiceName"],
            "ServicePort": service["ServicePort"],
            "ServiceAddress": service["Address"]
        }]
    return []

@app.get("/v1/health/service/{service_name}")
async def get_service_health(service_name: str):
    """Return health status for service instances."""
    if service_name in SERVICES:
        service = SERVICES[service_name]
        return [{
            "Node": {
                "Node": service_name,
                "Address": service["Address"]
            },
            "Service": {
                "ID": service_name,
                "Service": service["ServiceName"],
                "Tags": [],
                "Address": service["Address"],
                "Port": service["ServicePort"]
            },
            "Checks": [
                {
                    "Node": service_name,
                    "CheckID": f"service:{service_name}:1",
                    "Name": f"Service '{service_name}' check",
                    "Status": "passing",
                    "Notes": "",
                    "Output": "",
                    "ServiceID": service_name,
                    "ServiceName": service["ServiceName"]
                }
            ]
        }]
    return []

if __name__ == "__main__":
    uvicorn.run(
        "consul_mock:app",
        host="0.0.0.0",
        port=8500,
        log_level="info"
    )
