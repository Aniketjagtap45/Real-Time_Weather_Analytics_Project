
import os
import psycopg2
from dotenv import load_dotenv

# Load database credentials from .env
load_dotenv()

# Local PostgreSQL connection
local_config = {
    "host": os.getenv("LOCAL_DB_HOST"),
    "port": os.getenv("LOCAL_DB_PORT"),
    "database": os.getenv("LOCAL_DB_NAME"),
    "user": os.getenv("LOCAL_DB_USER"),
    "password": os.getenv("LOCAL_DB_PASSWORD")
}

# Azure PostgreSQL connection
azure_config = {
    "host": os.getenv("AZURE_DB_HOST"),
    "port": os.getenv("AZURE_DB_PORT"),
    "database": os.getenv("AZURE_DB_NAME"),
    "user": os.getenv("AZURE_DB_USER"),
    "password": os.getenv("AZURE_DB_PASSWORD"),
    "sslmode": "require"
}

# Columns to migrate (id is generated automatically in Azure)
columns = """
    "timestamp",
    city,
    temperature,
    humidity,
    precipitation,
    wind_speed,
    cloud_cover,
    weather_code
"""

select_query = f"""
    SELECT {columns}
    FROM public.weather_data
    ORDER BY "timestamp", city;
"""

insert_query = f"""
    INSERT INTO public.weather_data (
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

try:
    print("Connecting to local PostgreSQL...")
    with psycopg2.connect(**local_config) as local_conn:

        with local_conn.cursor() as local_cursor:
            local_cursor.execute(select_query)
            records = local_cursor.fetchall()

    print(f"Records fetched from local database: {len(records)}")

    print("Connecting to Azure PostgreSQL...")
    with psycopg2.connect(**azure_config) as azure_conn:

        with azure_conn.cursor() as azure_cursor:

            azure_cursor.executemany(insert_query, records)

            azure_cursor.execute("""
                SELECT COUNT(*)
                FROM public.weather_data;
            """)

            total_records = azure_cursor.fetchone()[0]

    print("\nMigration process completed!")
    print(f"Records fetched: {len(records)}")
    print(f"Records now in Azure: {total_records}")

except Exception as error:
    print("\nMigration failed!")
    print("Error:", error)