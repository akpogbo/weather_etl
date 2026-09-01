import os
import requests
import psycopg
from dotenv import load_dotenv

load_dotenv()


def extract():
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 9.0765,
        "longitude": 7.3986,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    return data


def transform(data):
    weather_data = {
        "latitude": data["latitude"],
        "longitude": data["longitude"],
        "temperature": data["current"]["temperature_2m"],
        "humidity": data["current"]["relative_humidity_2m"],
        "wind_speed": data["current"]["wind_speed_10m"],
        "time": data["current"]["time"]
    }

    return weather_data


def load(weather_data):
    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO weather_data (
            latitude,
            longitude,
            temperature,
            humidity,
            wind_speed,
            time
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            weather_data["latitude"],
            weather_data["longitude"],
            weather_data["temperature"],
            weather_data["humidity"],
            weather_data["wind_speed"],
            weather_data["time"]
        )
    )

    connection.commit()

    cursor.close()
    connection.close()


raw_data = extract()

weather_data = transform(raw_data)

load(weather_data)

print("Weather data loaded successfully!")