# TMview Live Data Bridge

A Python FastAPI service for accessing public trademark search data from TMview.

## Features
- GET /health - API health and outbound IP check.
- GET /search?q=nike&page=1 - trademark search endpoint.
- Configurable HTTP proxy using PROXY_URL.
- JSON responses and upstream error handling.

## Technology
- Python 3.12
- FastAPI
- Requests
- Uvicorn
- Docker

## Local Installation

Create a virtual environment:

    python -m venv .venv

Activate it:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run the API

    uvicorn src.main:app --reload

Open API documentation:

    http://127.0.0.1:8000/docs

## API Endpoints

Health check:

    GET /health

Trademark search:

    GET /search?q=nike&page=1

## Proxy Configuration

Set PROXY_URL as an environment variable. Never commit proxy credentials.

## Current Limitations

Direct Python requests to the TMview search endpoint received an HTML Request Rejected response during development. Browser searches returned JSON, but successful live retrieval through this service has not been verified.

The API reports upstream errors rather than presenting cached or sample records as live data.

## Deployment

The included Dockerfile is configured for deployment on a container hosting platform.
