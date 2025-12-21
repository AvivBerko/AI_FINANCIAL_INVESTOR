import os
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# --- IMPORT MODULES ---
from etf_data_aggregator import ETFDataAggregator
import morning_star_rating
import allocations_temp  # <--- CHANGED FROM allocations

load_dotenv()

# ---------------- CONFIGURATION ----------------
INVESTOR_FILE = 'synthetic_investor_data_20251115170624.csv'


# -----------------------------------------------

def main():
    print("=== STARTING PIPELINE ===")

    # ---------------------------------------------------------
    # STREAM A: LOAD INVESTOR DATA
    # ---------------------------------------------------------
    print(f"\n[STREAM A] Loading Investor Data: {INVESTOR_FILE}...")

    if os.path.exists(INVESTOR_FILE):
        investors_df = pd.read_csv(INVESTOR_FILE)
        print(f"✅ Loaded {len(investors_df)} investors.")
    else:
        print(f"❌ CRITICAL ERROR: Could not find file: {INVESTOR_FILE}")
        return

    # ---------------------------------------------------------
    # STREAM B: FETCH & RATE ETFs
    # ---------------------------------------------------------
    print("\n[STREAM B] Starting ETF Pipeline...")

    print("   -> Fetching Live Data...")
    finhub_key = os.getenv("FINHUB_API_KEY")
    aggregator = ETFDataAggregator(finnhub_api_key=finhub_key)

    # --- FULL TICKER LIST ---
    tickers = [
        "VOO", "IVV", "SPY", "VTI", "QQQ", "VTV", "BND", "AGG", "IWF", "VXUS",
        "VGT", "VWO", "VIG", "IJH", "SPYM", "XLK", "VO", "IJR", "ITOT", "RSP",
        "BNDX", "IBIT", "SCHD", "QQQM", "IWM", "VB", "EFA", "VYM", "IWD", "IVW",
        "IAU", "SGOV", "SCHX", "VCIT", "VT", "SCHF", "VEU", "SCHG", "XLF", "IXUS",
        "TLT", "QUAL", "IVE", "VV", "IWR", "IWB", "SPYG", "IEF", "BIL", "VTEB",
        "BSV", "MUB", "JEPI", "DIA", "XLV", "VCSH", "DFAC", "MBB", "SCHB", "SMH",
        "VGIT", "DGRO", "VONG", "JPST", "VNQ", "IUSB", "LQD", "GOVT", "MGK", "SPDW",
        "VBR", "JEPQ", "TQQQ", "SPYV", "SLV", "DYNF", "OEF", "VGK", "XLE", "EFV",
        "BIV", "XLC", "IUSG", "CGDV", "VGSH", "USHY", "JAAA", "VXF", "XLI", "ACWI",
        "IUSV", "GLDM", "GDX", "SHY", "IDEV"
    ]

    raw_data_list = []

    # --- SIMPLIFIED LOOP ---
    for t in tickers:
        print(f"Fetching combined data for {t}...")
        data = aggregator.fetch_complete_etf_data(t)
        if data:
            raw_data_list.append(data)
        else:
            print(f"Warning: No data for {t}")

    print(f"\n      ✅ Fetched {len(raw_data_list)} ETFs.")

    etf_raw_df = pd.DataFrame(raw_data_list)

    # 2. Rate
    print("   -> Calculating Star Ratings...")
    etf_rated_df = morning_star_rating.calculate_star_ratings(etf_raw_df)
    print(f"✅ ETF Stream Ready.")

    # ---------------------------------------------------------
    # MERGE: RUN ALLOCATIONS
    # ---------------------------------------------------------
    print("\n[MERGE] Running Final Allocations...")

    # CALLING THE RENAMED MODULE HERE
    final_df = allocations_temp.run_allocations_pipeline(etf_rated_df, investors_df)

    # Save
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"FINAL_PORTFOLIOS_{timestamp}.csv"
    final_df.to_csv(output_filename, index=False)

    print(f"\n🚀 SUCCESS! Final output saved to: {output_filename}")


if __name__ == "__main__":
    main()