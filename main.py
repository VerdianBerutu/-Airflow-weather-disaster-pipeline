from extract import bmkg_api, usgs_api

def main():
    print("=== Mulai Extract Data ===")

    # Extract BMKG
    print("\n>> Ambil data cuaca BMKG...")
    bmkg_api.run()   # fungsi run() nanti kita bikin di bmkg_api.py

    # Extract USGS
    print("\n>> Ambil data gempa USGS...")
    usgs_api.run()   # fungsi run() nanti kita bikin di usgs_api.py

    print("\n=== Selesai Extract Data ===")

if __name__ == "__main__":
    main()
