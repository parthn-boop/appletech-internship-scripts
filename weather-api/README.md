# Global Weather API

This project is a Weather API built using FastAPI and the Open Meteo API. It provides current and historical weather information for any city, including temperature, humidity, rainfall, sunrise, and sunset. It also includes error handling for invalid cities, missing parameters, rate limits, and server errors.

## Features

Current weather by city

Historical weather by city and date

Temperature humidity rainfall sunrise and sunset information

Error handling for invalid requests and API failures

REST API built with FastAPI

## Technologies Used

Python

FastAPI

Requests

Open Meteo API

## Run the Project

```bash
pip install fastapi uvicorn requests
uvicorn main:app --reload
```

## API Endpoints

GET /weather/latest

GET /weather/history

## Note

This project is created for learning REST API development using FastAPI and integrating third party weather APIs.