# 🌦️ Real-Time Weather Analytics Project

## 📌 Project Overview

This project is an end-to-end **real-time weather data analytics pipeline** built to collect, store, analyze, and visualize weather data for five major Indian cities.

Weather data is collected from the **Open-Meteo API** using Python. GitHub Actions automates data collection at 15-minute intervals, and the collected records are stored in **Neon PostgreSQL**. SQL is used for data analysis, and Power BI provides interactive visualizations.

The project demonstrates a complete Data Analyst workflow — from API integration and automated data collection to cloud database management, SQL analysis, and business-focused visualization.

## 🎯 Project Objectives

- Collect real-time weather data from an external API.
- Automate data collection using GitHub Actions.
- Collect weather information for multiple cities.
- Store structured data in cloud PostgreSQL.
- Perform data cleaning and validation.
- Analyze weather trends using SQL.
- Apply CTEs, subqueries, window functions, and correlation analysis.
- Build an interactive Power BI dashboard.
- Generate insights from temperature, humidity, precipitation, wind speed, and weather conditions.

## 🏙️ Cities Covered

- Mumbai
- Pune
- Hyderabad
- Chennai
- Delhi

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | API data collection and processing |
| Requests | API communication |
| Pandas | Data cleaning and transformation |
| pg8000 | PostgreSQL database connectivity |
| Neon PostgreSQL | Cloud database storage |
| SQL | Data analysis and insight generation |
| GitHub Actions | Scheduled workflow automation |
| Power BI | Interactive dashboard and visualization |
| Open-Meteo API | Weather and geocoding data source |
| Git & GitHub | Version control and project hosting |

## 🔄 Project Architecture

```text
                 Open-Meteo API
                       |
                       v
               GitHub Actions
              (Every 15 Minutes)
                       |
                       v
             Python Weather Collector
                       |
              +--------+--------+
              |                 |
              v                 v
         Geocoding API      Weather API
              |                 |
              +--------+--------+
                       |
                       v
                Data Cleaning
                       |
                       v
                Neon PostgreSQL
                       |
                 +-----+-----+
                 |           |
                 v           v
             SQL Analysis  Power BI
                               |
                               v
                     Interactive Dashboard
```

## 📡 Data Collection

The Python pipeline uses two Open-Meteo APIs.

### 1. Geocoding API

Converts city names into their corresponding latitude and longitude.

### 2. Weather API

Uses the coordinates to retrieve current weather information.

The project collects:

- Temperature
- Relative Humidity
- Precipitation
- Wind Speed
- Cloud Cover
- Weather Code
- Timestamp
- City

## ⏱️ Automated Data Collection

The project uses **GitHub Actions** to execute the Python weather collector automatically.

The workflow is configured with a 15-minute cron schedule and also supports manual execution through `workflow_dispatch`.

```text
GitHub Actions Scheduler
          |
          v
Install Python Dependencies
          |
          v
Run Weather_Collector.py
          |
          v
Fetch Weather Data
          |
          v
Clean and Validate Data
          |
          v
Connect to Neon PostgreSQL
          |
          v
Insert New Weather Records
```

The collector includes API retry handling, request timeouts, and duplicate-record protection.

GitHub Actions executes the scheduled workflow on cloud-hosted runners, so the local computer does not need to remain switched on.

Scheduled executions may occasionally be delayed by GitHub.

## 🗄️ Neon PostgreSQL Database

The collected weather data is stored in **Neon PostgreSQL**, a cloud-hosted PostgreSQL database.

Database table:

```text
public.weather_data
```

Main fields:

```text
id
timestamp
city
temperature
humidity
precipitation
wind_speed
cloud_cover
weather_code
```

A unique constraint on:

```text
(timestamp, city)
```

prevents duplicate weather records.

Python connects to Neon using `pg8000` and an environment-based database connection string.

Database credentials are maintained securely using environment variables and GitHub repository secrets. Sensitive credentials are not committed to GitHub.

## 🔁 Database Migration

The project involved a two-stage database migration:

**Stage 1: Local PostgreSQL to Azure PostgreSQL**

Historical weather records were migrated from the local PostgreSQL database to Azure PostgreSQL Flexible Server.

**Stage 2: Azure PostgreSQL to Neon PostgreSQL**

Historical records were migrated from Azure PostgreSQL to Neon PostgreSQL, with record counts and data consistency verified.

Migration scripts:

- `Weather_Migration.py`
- `Migrate_Azure_To_Neon.py`

The final application pipeline uses Neon PostgreSQL.

## 🧹 Data Cleaning & Validation

Before storing weather data, the Python pipeline performs several checks:

- Removes leading and trailing spaces from city names.
- Removes records with missing timestamps or city names.
- Prevents duplicate `(timestamp, city)` combinations.
- Checks whether expected cities were successfully collected.
- Handles API failures using retry logic.
- Uses request timeouts to prevent indefinite API calls.

## 📊 SQL Analysis

The project contains a dedicated SQL file documenting the analytical work.

### Data Validation

- Database and table inspection
- Record counts
- Duplicate checks
- Missing data checks
- Collection completeness
- Missing-city detection

### Weather Analysis

- Average temperature by city
- Average humidity by city
- Average wind speed
- Total precipitation
- Temperature range
- City-level comparisons

### Time-Series Analysis

- Temperature changes over time
- `LAG()` window function
- Largest temperature increase
- Largest temperature decrease
- Hourly temperature analysis
- Temperature variation by city

### Advanced SQL

- CTEs
- Subqueries
- Window functions
- `ROW_NUMBER()`
- Aggregations
- `GROUP BY`
- `HAVING`
- `ORDER BY`
- Correlation analysis

### Example Analytical Question

**Which city has the second-highest average temperature?**

The historical analysis identified Delhi at 31.98°C.

## 📈 Power BI Dashboard

The weather data stored in Neon PostgreSQL is analyzed and visualized using Power BI.

### Dashboard Preview

#### Dashboard — Page 1

![Real-Time Weather Analytics Dashboard - Page 1](Weather_Project_Page1.png)

#### Dashboard — Page 2

![Real-Time Weather Analytics Dashboard - Page 2](Weather_Project_Page2.png)

### Key Dashboard Features

- **KPI Cards:** Average temperature, average humidity, and average wind speed.
- **Average Temperature by City:** Compare temperature levels across five cities.
- **Temperature Trends Over Time:** Analyze temperature variations across timestamps.
- **Scatter Chart:** Explore relationships between weather variables.
- **City-Wise Comparison:** Compare weather metrics across different cities.
- **Interactive Visualizations:** Explore weather patterns through dashboard charts.

The existing Power BI dashboard has been reconnected to Neon PostgreSQL.

## 🔎 Key Insights

The following observations are from the validated historical dataset (10 October 2026):

- **Temperature Comparison:** Chennai recorded the highest average temperature at 33.81°C, while Pune recorded the lowest at 27.80°C.
- **Humidity Comparison:** Mumbai recorded the highest average relative humidity at 71.08%, while Hyderabad recorded the lowest at 49.71%.
- **Multi-City Monitoring:** The pipeline collects weather attributes across five cities.
- **Time-Series Analysis:** Timestamped records support temperature trend analysis and comparisons between cities.
- **Automated Collection:** GitHub Actions schedules weather collection every 15 minutes.

*Note: These numerical findings represent a historical dataset snapshot and are not long-term climate averages.*

## 🗂️ Project Files

| File | Description |
|---|---|
| `Weather_Collector.py` | Python weather collection script |
| `Weather_Migration.py` | Local PostgreSQL to Azure migration |
| `Migrate_Azure_To_Neon.py` | Azure to Neon migration |
| `Weather_Project_Queries.sql` | SQL analytical queries |
| `Real_Time_Weather_Analysis.pbix` | Power BI dashboard |
| `requirements.txt` | Python dependencies |
| `.github/workflows/weather_collector.yml` | GitHub Actions automation workflow |
| `Weather_Data.csv` | Exported weather dataset |
| `Weather_Project_Page1.png` | Dashboard screenshot, Page 1 |
| `Weather_Project_Page2.png` | Dashboard screenshot, Page 2 |

## 🚀 How the Project Works

### Step 1 — Fetch Weather Data

The Python collector retrieves weather information from the Open-Meteo APIs for five cities.

### Step 2 — Process the Data

Pandas is used to structure, clean, and validate the weather records.

### Step 3 — Store the Data

The processed records are inserted into Neon PostgreSQL using `pg8000`.

### Step 4 — Automate Collection

GitHub Actions executes the collector on a scheduled 15-minute workflow.

### Step 5 — Analyze the Data

SQL queries perform data validation, statistical analysis, time-series analysis, and city-level comparisons.

### Step 6 — Visualize the Results

Power BI connects to Neon PostgreSQL to present the collected data through an interactive dashboard.

## 💡 Skills Demonstrated

- Python
- REST API Integration
- Data Collection
- Data Cleaning
- Pandas
- PostgreSQL
- Neon Cloud Database
- SQL
- CTEs and Subqueries
- Window Functions
- Time-Series Analysis
- Correlation Analysis
- Git and GitHub
- GitHub Actions
- Workflow Automation
- Power BI
- Data Visualization
- Dashboard Development
- Database Migration

## 🎓 Project Learning

Through this project, I gained practical experience in building an end-to-end automated data analytics workflow rather than working only with static datasets.

The project helped me understand how to:

**Collect → Clean → Store → Automate → Analyze → Visualize → Generate Insights**

using REST APIs, Python, Neon PostgreSQL, SQL, GitHub Actions, and Power BI.

## 👨‍💻 Author

**Aniket Jagtap**

GitHub: [Aniketjagtap45](https://github.com/Aniketjagtap45)
