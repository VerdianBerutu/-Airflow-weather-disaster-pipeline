from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import json
import os

# ---------- Fungsi Extract ----------
def extract_bmkg():
    url = "https://data.bmkg.go.id/DataMKG/MEWS/DigitalForecast/DigitalForecast-Indonesia.xml"
    response = requests.get(url)
    with open("/opt/airflow/dags/data_bmkg.xml", "wb") as f:
        f.write(response.content)
    print("BMKG data berhasil diunduh.")

def extract_usgs():
    url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"
    response = requests.get(url)
    data = response.json()
    with open("/opt/airflow/dags/data_usgs.json", "w") as f:
        json.dump(data, f)
    print("USGS data berhasil diunduh.")

# ---------- Fungsi Transform ----------
def transform_data():
    # contoh sederhana: hitung jumlah gempa & simpan ringkasan
    with open("/opt/airflow/dags/data_usgs.json") as f:
        usgs = json.load(f)

    count_eq = len(usgs["features"])
    summary = {
        "total_earthquakes_today": count_eq,
        "timestamp": datetime.now().isoformat()
    }

    with open("/opt/airflow/dags/summary.json", "w") as f:
        json.dump(summary, f)

    print("Transform selesai. Total gempa:", count_eq)

# ---------- Fungsi Load ----------
def load_data():
    # untuk demo, kita cuma print hasil transform
    with open("/opt/airflow/dags/summary.json") as f:
        summary = json.load(f)
    print("=== LOAD STAGE ===")
    print(summary)

# ---------- Default args DAG ----------
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email': ['youremail@example.com'],
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# ---------- Definisi DAG ----------
with DAG(
    'weather_disaster_pipeline',
    default_args=default_args,
    description='ETL BMKG + USGS data',
    schedule_interval=timedelta(hours=1),  # jalan tiap 1 jam
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['weather','disaster'],
) as dag:

    task_extract_bmkg = PythonOperator(
        task_id='extract_bmkg',
        python_callable=extract_bmkg,
    )

    task_extract_usgs = PythonOperator(
        task_id='extract_usgs',
        python_callable=extract_usgs,
    )

    task_transform = PythonOperator(
        task_id='transform_data',
        python_callable=transform_data,
    )

    task_load = PythonOperator(
        task_id='load_data',
        python_callable=load_data,
    )

    [task_extract_bmkg, task_extract_usgs] >> task_transform >> task_load
