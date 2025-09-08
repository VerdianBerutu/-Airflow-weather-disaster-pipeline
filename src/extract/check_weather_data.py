import json
from pathlib import Path

def check_weather_data():
    file_path = Path("/opt/airflow/data_raw/weather_raw.json")

    if not file_path.exists():
        print("⚠️ File tidak ditemukan:", file_path)
        return

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("🔑 Keys di level atas:", list(data.keys()))

    # print contoh raw JSON agar tahu strukturnya
    print("\n📂 Contoh isi file (dipotong 500 karakter):")
    raw_preview = json.dumps(data, indent=2, ensure_ascii=False)[:500]
    print(raw_preview)

    # cek apakah ada key lain di dalam 'cuaca'
    if isinstance(data.get("cuaca"), list):
        print("\nℹ️ 'cuaca' berisi list, panjang:", len(data["cuaca"]))
    else:
        print("\n⚠️ Struktur 'cuaca' bukan list, tipe:", type(data.get("cuaca")))

if __name__ == "__main__":
    check_weather_data()
