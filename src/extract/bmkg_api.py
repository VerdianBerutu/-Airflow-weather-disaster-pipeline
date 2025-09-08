import requests
import json
from pathlib import Path
from typing import Dict, Any, Optional
from airflow.models import Variable


# ========== HELPER: KODE KONVERSI ==========
def format_bmkg_code(code: str) -> str:
    if len(code) == 10:  # adm4
        return f"{code[0:2]}.{code[2:4]}.{code[4:6]}.{code[6:]}"
    elif len(code) == 6:  # adm3
        return f"{code[0:2]}.{code[2:4]}.{code[4:6]}"
    return code


# ========== PATH MANAGEMENT ==========
def get_raw_data_dir() -> Path:
    try:
        raw_path = Variable.get("DATA_RAW_PATH", "/opt/airflow/data_raw")
    except Exception:
        raw_path = "/opt/airflow/data_raw"

    raw_dir = Path(raw_path)
    raw_dir.mkdir(parents=True, exist_ok=True)
    return raw_dir


# ========== BMKG API REQUEST ==========
def get_weather(adm4_code: str, adm3_code: str) -> Optional[Dict[str, Any]]:
    base_url = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
    timeout = 30

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; AirflowPipeline/1.0)",
        "Accept": "application/json",
    }

    adm4_fmt = format_bmkg_code(adm4_code)
    adm3_fmt = format_bmkg_code(adm3_code)

    # --- Coba pakai adm4 ---
    url_adm4 = f"{base_url}?adm4={adm4_fmt}"
    try:
        print(f"🌐 Requesting data (adm4): {url_adm4}")
        r = requests.get(url_adm4, headers=headers, timeout=timeout)
        r.raise_for_status()
        data = r.json()

        # cek apakah ada cuaca
        if "data" in data and isinstance(data["data"], list) and len(data["data"]) > 0:
            print(f"✅ Data cuaca ditemukan (adm4: {adm4_fmt})")
            return data

    except Exception as e:
        print(f"⚠️ Gagal ambil adm4 {adm4_fmt}: {e}")

    # --- Fallback pakai adm3 ---
    url_adm3 = f"{base_url}?adm3={adm3_fmt}"
    try:
        print(f"🌐 Requesting data (adm3): {url_adm3}")
        r = requests.get(url_adm3, headers=headers, timeout=timeout)
        r.raise_for_status()
        data = r.json()

        if "data" in data and isinstance(data["data"], list) and len(data["data"]) > 0:
            print(f"✅ Data cuaca ditemukan (adm3: {adm3_fmt})")
            return data

    except Exception as e:
        print(f"❌ Gagal ambil adm3 {adm3_fmt}: {e}")

    return None


# ========== EXTRACTION WRAPPER ==========
def extract_weather(adm4_code: str = "3171031001", adm3_code: str = "317103") -> Optional[str]:
    print("🚀 Starting BMKG weather extraction")
    data = get_weather(adm4_code, adm3_code)

    if not data:
        print("⚠️ Tidak ada data cuaca tersedia.")
        return None

    output_file = get_raw_data_dir() / "weather_raw.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # coba ambil jumlah record cuaca dari full response
    cuaca_count = 0
    if "data" in data and isinstance(data["data"], list) and len(data["data"]) > 0:
        cuaca_count = len(data["data"][0].get("cuaca", []))

    print(f"💾 Data cuaca disimpan ke {output_file}")
    print(f"📋 Sample keys: {list(data.keys())[:3]}")
    print(f"☁️ Jumlah record cuaca (sample lokasi pertama): {cuaca_count}")

    return str(output_file)


# ========== TEST FUNCTION ==========
def test_extraction():
    print("🧪 Testing BMKG API extraction...")
    try:
        data = get_weather("3171031001", "317103")
        if data and "data" in data and len(data["data"]) > 0:
            cuaca = data["data"][0].get("cuaca", [])
            print(f"✅ Test OK, jumlah record cuaca: {len(cuaca)}")
            return True
        else:
            print("⚠️ Test selesai tapi tidak ada data cuaca")
            return False
    except Exception as e:
        print(f"❌ Test error: {e}")
        return False


# ========== MAIN ==========
if __name__ == "__main__":
    if test_extraction():
        result = extract_weather("3171031001", "317103")
        print(f"🎉 File saved: {result}")
