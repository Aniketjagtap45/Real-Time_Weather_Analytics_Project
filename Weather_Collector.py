
import requests
import pandas as pd
import pg8000
import ssl
import os
import time
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# ==============================================
# 1. Get Weather Data
# ==============================================

def get_weather_data(city):

    max_retries = 3

    geocode_url = "https://geocoding-api.open-meteo.com/v1/search"

    geocode_params = {
        "name": city,
        "count": 1
    }

    # Geocoding API with retries
    for attempt in range(1, max_retries + 1):

        try:
            geocode_response = requests.get(
                geocode_url,
                params=geocode_params,
                timeout=10
            )

            geocode_response.raise_for_status()
            break

        except requests.exceptions.RequestException as e:

            print(
                f"{city} - Geocoding error "
                f"(Attempt {attempt}/{max_retries}): {e}"
            )

            if attempt < max_retries:
                time.sleep(5)

    else:
        print(f"{city} - Geocoding failed.")
        return None

    geocode_data = geocode_response.json()

    if not geocode_data.get("results"):
        print("City not found:", city)
        return None

    latitude = geocode_data["results"][0]["latitude"]
    longitude = geocode_data["results"][0]["longitude"]

    print(f"City: {city}, Latitude: {latitude}, Longitude: {longitude}")

    # Weather API
    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m,"
            "cloud_cover,"
            "weather_code"
        ),
        "timezone": "Asia/Kolkata"
    }

    # Weather API with retries
    for attempt in range(1, max_retries + 1):

        try:
            response = requests.get(
                weather_url,
                params=weather_params,
                timeout=10
            )

            response.raise_for_status()
            break

        except requests.exceptions.RequestException as e:

            print(
                f"{city} - Weather API error "
                f"(Attempt {attempt}/{max_retries}): {e}"
            )

            if attempt < max_retries:
                time.sleep(5)

    else:
        print(f"{city} - Weather API failed.")
        return None

    weather = response.json()["current"]

    weather_record = {
        "timestamp": weather["time"],
        "city": city,
        "temperature": weather["temperature_2m"],
        "humidity": weather["relative_humidity_2m"],
        "precipitation": weather["precipitation"],
        "wind_speed": weather["wind_speed_10m"],
        "cloud_cover": weather["cloud_cover"],
        "weather_code": weather["weather_code"]
    }

    weather_df = pd.DataFrame([weather_record])

    weather_df["timestamp"] = pd.to_datetime(
        weather_df["timestamp"]
    )

    return weather_df


# ==============================================
# 2. Collect and Store Weather Data in Neon
# ==============================================

def collect_and_store_weather():

    print("\n===================================")
    print("Starting weather data collection")
    print("===================================")

    cities = [
        "Mumbai",
        "Pune",
        "Hyderabad",
        "Chennai",
        "Delhi"
    ]

    all_weather_data = []

    # Collect data for all cities
    for city in cities:

        print(f"\nCollecting weather data for {city}...")

        weather_data = get_weather_data(city)

        if weather_data is not None:
            all_weather_data.append(weather_data)

    # Check if any data was collected
    if not all_weather_data:
        print("No weather data collected. Ending execution.")
        return

    # Combine data
    all_weather_df = pd.concat(
        all_weather_data,
        ignore_index=True
    )

    # Collection summary
    expected_cities = set(cities)
    collected_cities = set(all_weather_df["city"])

    missing_cities = expected_cities - collected_cities

    print("\nCollection Summary")
    print("------------------")
    print("Expected cities :", len(expected_cities))
    print("Collected cities:", len(collected_cities))

    if missing_cities:
        print("Missing cities:", missing_cities)
    else:
        print("All 5 cities collected successfully!")

    # Clean data
    all_weather_df["city"] = all_weather_df["city"].str.strip()

    all_weather_df = all_weather_df.dropna(
        subset=["timestamp", "city"]
    )

    all_weather_df = all_weather_df.drop_duplicates(
        subset=["timestamp", "city"],
        keep="last"
    )

    if all_weather_df.empty:
        print("No valid records available for insertion.")
        return
    # ==========================================
    # 3. Connect to Neon PostgreSQL
    # ==========================================

    print("\nConnecting to Neon PostgreSQL...")

    neon_url = urlparse(os.getenv("NEON_DATABASE_URL"))

    neon_connection = pg8000.connect(
        host=neon_url.hostname,
        port=neon_url.port or 5432,
        database=neon_url.path.lstrip("/"),
        user=unquote(neon_url.username),
        password=unquote(neon_url.password),
        ssl_context=ssl.create_default_context(),
        timeout=20
    )

    print("Neon PostgreSQL connected successfully!")

    try:

        with neon_connection.cursor() as cursor:

            insert_query = """
                INSERT INTO public.weather_data
                (
                    "timestamp",
                    city,
                    temperature,
                    humidity,
                    precipitation,
                    wind_speed,
                    cloud_cover,
                    weather_code
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT ("timestamp", city) DO NOTHING;
            """

            inserted_count = 0

            for _, row in all_weather_df.iterrows():

                cursor.execute(
                    insert_query,
                    (
                        row["timestamp"],
                        row["city"],
                        row["temperature"],
                        row["humidity"],
                        row["precipitation"],
                        row["wind_speed"],
                        row["cloud_cover"],
                        row["weather_code"]
                    )
                )

                inserted_count += cursor.rowcount

        neon_connection.commit()

        print("\n===================================")
        print("Weather data stored in Neon!")
        print("===================================")

        print("Records collected:", len(all_weather_df))
        print("New records inserted:", inserted_count)
        print(
            "Duplicate records skipped:",
            len(all_weather_df) - inserted_count
        )

    except Exception:
        neon_connection.rollback()
        raise

    finally:
        neon_connection.close()

        print("Neon PostgreSQL connection closed!")



# ==============================================
# 4. Execute One Collection Cycle
# ==============================================

if __name__ == "__main__":

    try:
        collect_and_store_weather()

        print("\nWeather collection execution completed.")

    except Exception as e:

        print("\nWeather collection failed:", e)
        raise