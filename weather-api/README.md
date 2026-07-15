# Global Weather API

## Project Overview

Global Weather API is a REST API built using FastAPI and the Open-Meteo API. It provides current and historical weather information for any city.

The project also includes production-style logging, request tracking, health monitoring, and configuration using environment variables.

---

## Features

- Get current weather by city
- Get historical weather by city and date
- Temperature, humidity, rainfall, sunrise, and sunset information
- Centralized error handling
- Request ID for every request
- Structured logging
- Request lifecycle logging
- Log rotation
- Health check endpoint
- Environment variables using `.env`

---

## Technologies Used

- Python
- FastAPI
- Requests
- Open-Meteo API
- Python Logging
- python-dotenv

---

## Run the Project

Install the required packages:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
python -m uvicorn main:app --reload
```

The API will run at:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

## API Endpoints

### Get Current Weather

```
GET /weather/latest
```

Example:

```
/weather/latest?city=London
```

---

### Get Historical Weather

```
GET /weather/history
```

Example:

```
/weather/history?city=London&date=2026-07-10
```

---

### Health Check

```
GET /health
```

Returns:

- Application Status
- Uptime
- Application Version

---

## Logging

The project uses Python Logging.

Each request logs:

- Timestamp
- Request ID
- HTTP Method
- URL
- Client IP
- Response Status
- Response Time

The request lifecycle is also logged:

```
Incoming Request
↓
Authentication
↓
Business Logic
↓
Database
↓
Response
↓
Log Completed
```

Logs are stored inside:

```
logs/app.log
```

Log rotation is enabled automatically.

---

## Environment Variables

Configuration is stored inside the `.env` file.

Example:

```env
APP_NAME=Global Weather API
APP_VERSION=1.0.0
DEBUG=True
LOG_LEVEL=INFO
PORT=8000
```

---

## Error Handling

The API handles:

- Invalid city names
- Missing parameters
- Weather API failures
- Timeout errors
- Unexpected server errors

All exceptions are logged with a stack trace.

---

## Note

This project was created for learning FastAPI, REST APIs, logging, middleware, monitoring, and third-party API integration.