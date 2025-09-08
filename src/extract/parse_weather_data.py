import json
from pathlib import Path

RAW_FILE = "/opt/airflow/data_raw/weather_raw.json"
PARSED_FILE = "/opt/airflow/data_raw/weather_parsed.json"


def parse_weather(raw_file: str = RAW_FILE, parsed_file: str = PARSED_FILE):
    with open(raw_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    lokasi = data.get("lokasi", {})
    cuaca_raw = data.get("cuaca", [])

    # Flatten list of list → single list of dict
    cuaca_list = []
    for inner in cuaca_raw:
        if isinstance(inner, list):
            cuaca_list.extend(inner)
        elif isinstance(inner, dict):
            cuaca_list.append(inner)

    # Gabungkan metadata lokasi ke setiap record cuaca
    flat_records = []
    for rec in cuaca_list:
        merged = {**lokasi, **rec}  # merge dict
        flat_records.append(merged)

    # Simpan hasil parsing
    with open(parsed_file, "w", encoding="utf-8") as f:
        json.dump(flat_records, f, ensure_ascii=False, indent=2)

    print(f"✅ Parsed weather data saved to {parsed_file}")
    print(f"📌 Lokasi: {lokasi.get('desa')}, {lokasi.get('provinsi')}")
    print(f"☁️ Jumlah record cuaca: {len(flat_records)}")
    if flat_records:
        print("📋 Sample cuaca record:")
        sample = flat_records[0]
        for k, v in sample.items():
            print(f"   {k}: {v}")


if __name__ == "__main__":
    parse_weather()
