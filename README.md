# 🌤️ ETL Weather Pipeline — Mexico Cities

End-to-end ETL pipeline that extracts, transforms, and loads weather data for major Mexican cities using a public REST API.

## 📌 What it does

- **Extracts** daily weather data from the [Open-Meteo API](https://open-meteo.com/) (no API key required)
- **Transforms** raw JSON into a clean, structured DataFrame with derived metrics
- **Loads** the processed data as a timestamped CSV file

## 🏙️ Cities covered
Querétaro · CDMX · Monterrey · Guadalajara

## 📊 Output columns

| Column | Description |
|---|---|
| `date` | Date of observation |
| `city` | City name |
| `temp_max_c` | Max temperature (°C) |
| `temp_min_c` | Min temperature (°C) |
| `temp_avg_c` | Calculated average temperature |
| `precipitation_mm` | Total precipitation |
| `wind_max_kmh` | Max wind speed |
| `rainy_day` | Boolean — precipitation > 1mm |

## 🛠️ Tech Stack
Python · pandas · requests · Open-Meteo API

## 🚀 How to run

```bash
git clone https://github.com/TU-USUARIO/etl-weather-pipeline.git
cd etl-weather-pipeline
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/etl_pipeline.py
```

## 📁 Project Structure
```
etl-weather-pipeline/
├── src/
│   └── etl_pipeline.py
├── data/
│   └── processed/
├── requirements.txt
└── README.md
```