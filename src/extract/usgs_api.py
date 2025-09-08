import requests
import pandas as pd
from pathlib import Path
import datetime as dt

# Folder untuk menyimpan data raw
RAW_DATA_DIR = Path(__file__).resolve().parents[1] / "data_raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_earthquake_data(starttime: str = None, min_magnitude: float = 0.0):
    """
    Ambil data gempa dari USGS API.
    Default: 1 hari terakhir, magnitude > 0.
    """
    if starttime is None:
        # default: kemarin
        starttime = (dt.datetime.utcnow() - dt.timedelta(days=1)).strftime("%Y-%m-%d")

    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query?"
        f"format=geojson&starttime={starttime}&minmagnitude={min_magnitude}"
    )

    print(f">> Ambil data gempa USGS mulai {starttime}, M>{min_magnitude} ...")

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        data = response.json()

        records = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            coords = feature.get("geometry", {}).get("coordinates", [None, None, None])

            records.append({
                "time": pd.to_datetime(props.get("time"), unit="ms", errors="coerce"),
                "place": props.get("place"),
                "magnitude": props.get("mag"),
                "longitude": coords[0],
                "latitude": coords[1],
                "depth": coords[2],
            })

        return pd.DataFrame(records)

    except Exception as e:
        print(f"❌ Error saat ambil data USGS: {e}")
        return pd.DataFrame()


def extract_earthquake(starttime: str = None, min_magnitude: float = 0.0):
    """
    Wrapper untuk ETL/Airflow.
    Data disimpan ke CSV di folder data_raw.
    """
    df = get_earthquake_data(starttime, min_magnitude)

    if df.empty:
        print("⚠ Tidak ada data gempa ditemukan.")
        return None

    output_file = RAW_DATA_DIR / "earthquake_raw.csv"
    df.to_csv(output_file, index=False, encoding="utf-8-sig")

    print(f"✔ Data gempa tersimpan di {output_file}")
    return str(output_file)


# ====== CONTOH PEMAKAIAN MANUAL ======
if __name__ == "__main__":
    extract_earthquake()
