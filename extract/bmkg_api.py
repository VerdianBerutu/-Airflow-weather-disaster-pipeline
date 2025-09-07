import requests
import json
from pathlib import Path

# Folder untuk menyimpan data raw
RAW_DATA_DIR = Path(__file__).resolve().parents[1] / "data_raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_weather(adm4_code: str, adm3_code: str):
    """
    Ambil data prakiraan cuaca dari BMKG API.
    - Prioritas pakai adm4 (desa/kelurahan).
    - Jika gagal (404 / error), fallback ke adm3 (kecamatan).
    """
    base_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"

    # 1. Coba ambil berdasarkan adm4
    url_adm4 = f"{base_url}?adm4={adm4_code}"
    try:
        r = requests.get(url_adm4, timeout=10)
        r.raise_for_status()
        print(f"✅ Data cuaca ditemukan (adm4: {adm4_code})")
        return r.json()
    except requests.exceptions.HTTPError:
        print(f"⚠️ adm4 {adm4_code} tidak ditemukan, fallback ke adm3...")
    except Exception as e:
        print(f"❌ Error ambil adm4 {adm4_code}: {e}")

    # 2. Fallback ke adm3
    url_adm3 = f"{base_url}?adm3={adm3_code}"
    try:
        r = requests.get(url_adm3, timeout=10)
        r.raise_for_status()
        print(f"✅ Data cuaca ditemukan (adm3: {adm3_code})")
        return r.json()
    except Exception as e:
        print(f"❌ Error ambil adm3 {adm3_code}: {e}")
        return None


def extract_weather(adm4_code: str = "3204392001", adm3_code: str = "320439"):
    """
    Wrapper untuk dipakai di Airflow.
    Hasil data disimpan ke file JSON di folder data_raw.
    """
    data = get_weather(adm4_code, adm3_code)

    if data:
        output_file = RAW_DATA_DIR / "weather_raw.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Data cuaca disimpan ke {output_file}")
        return str(output_file)
    else:
        print("⚠️ Tidak ada data cuaca tersedia.")
        return None


# ====== CONTOH PEMAKAIAN MANUAL ======
if __name__ == "__main__":
    extract_weather()
