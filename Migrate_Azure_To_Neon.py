"""
Azure PostgreSQL to Neon PostgreSQL Migration

Purpose:
Migrates historical weather records from Azure PostgreSQL
to Neon PostgreSQL.

Key Features:
- Secure database credentials through environment variables
- PostgreSQL connectivity using pg8000
- Historical data migration with original record IDs
- Duplicate prevention using ON CONFLICT
- Identity sequence synchronization
- Source and destination record count verification
- Migration error handling and rollback

Part of the Real-Time Weather Analytics Project.
"""


import os
import pg8000
from dotenv import load_dotenv
from urllib.parse import urlparse, unquote

load_dotenv()

azure_conn = None
neon_conn = None

try:
    # -----------------------------------
    # 1. Connect to Azure PostgreSQL
    # -----------------------------------
    print("Connecting to Azure PostgreSQL...")

    azure_conn = pg8000.connect(
        host=os.getenv("AZURE_DB_HOST"),
        port=os.getenv("AZURE_DB_PORT"),
        database=os.getenv("AZURE_DB_NAME"),
        user=os.getenv("AZURE_DB_USER"),
        password=os.getenv("AZURE_DB_PASSWORD"),
        ssl_context=True
    )

    # -----------------------------------
    # 2. Connect to Neon PostgreSQL
    # -----------------------------------
    print("Connecting to Neon PostgreSQL...")

    neon_url = urlparse(os.getenv("NEON_DATABASE_URL"))

    print("Neon host:", neon_url.hostname)
    print("Neon database:", neon_url.path.lstrip("/"))
    print("Neon port:", neon_url.port)

    neon_conn = pg8000.connect(
        host=neon_url.hostname,
        port=neon_url.port or 5432,
        database=neon_url.path.lstrip("/"),
        user=unquote(neon_url.username),
        password=unquote(neon_url.password),
        ssl_context=True
    )
    # -----------------------------------
    # 3. Read Azure records
    # -----------------------------------
    with azure_conn.cursor() as source_cursor:
        source_cursor.execute("""
            SELECT
                id,
                "timestamp",
                city,
                temperature,
                humidity,
                precipitation,
                wind_speed,
                cloud_cover,
                weather_code
            FROM public.weather_data
            ORDER BY id;
        """)

        records = source_cursor.fetchall()

    print(f"Records fetched from Azure: {len(records)}")

    # -----------------------------------
    # 4. Insert records into Neon
    # -----------------------------------
    insert_query = """
        INSERT INTO public.weather_data (
            id,
            "timestamp",
            city,
            temperature,
            humidity,
            precipitation,
            wind_speed,
            cloud_cover,
            weather_code
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT ("timestamp", city) DO NOTHING;
    """

    with neon_conn.cursor() as target_cursor:
        target_cursor.executemany(insert_query, records)

        inserted_count = target_cursor.rowcount

        # Reset identity sequence for future inserts
        target_cursor.execute("""
            SELECT setval(
                pg_get_serial_sequence('public.weather_data', 'id'),
                COALESCE((SELECT MAX(id) FROM public.weather_data), 1),
                EXISTS (SELECT 1 FROM public.weather_data)
            );
        """)

    neon_conn.commit()

    # -----------------------------------
    # 5. Verify migration
    # -----------------------------------
    with azure_conn.cursor() as source_cursor:
        source_cursor.execute(
            "SELECT COUNT(*) FROM public.weather_data;"
        )
        azure_count = source_cursor.fetchone()[0]

    with neon_conn.cursor() as target_cursor:
        target_cursor.execute(
            "SELECT COUNT(*) FROM public.weather_data;"
        )
        neon_count = target_cursor.fetchone()[0]

        target_cursor.execute("""
            SELECT
                COUNT(DISTINCT city),
                MIN("timestamp"),
                MAX("timestamp")
            FROM public.weather_data;
        """)
        city_count, first_timestamp, latest_timestamp = (
            target_cursor.fetchone()
        )

    print("\n========== MIGRATION REPORT ==========")
    print(f"Azure records:       {azure_count}")
    print(f"Records fetched:     {len(records)}")
    print(f"New records inserted:{inserted_count}")
    print(f"Neon records:        {neon_count}")
    print(f"Distinct cities:     {city_count}")
    print(f"First timestamp:     {first_timestamp}")
    print(f"Latest timestamp:    {latest_timestamp}")

    if azure_count == neon_count:
        print("\nSUCCESS: Record counts match!")
    else:
        print("\nWARNING: Record counts do not match.")

except Exception as error:
    if neon_conn:
        neon_conn.rollback()

    print("\nMIGRATION FAILED:")
    print(error)

finally:
    if azure_conn:
        azure_conn.close()

    if neon_conn:
        neon_conn.close()

    print("\nDatabase connections closed.")
