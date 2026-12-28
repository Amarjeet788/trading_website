import requests
import time
import datetime
import pandas as pd
from typing import Optional
from historical_data.models import HistoricalData
# Configuration
YEARS = 2                 # number of years to fetch
CHUNK_DAYS = 60 * 12 * 7            # chunk size in days for each API call
END_DATE = int(time.time())
START_DATE = END_DATE - int(YEARS * 365 * 24 * 60 * 60)  # epoch seconds
SYMBOL = "ETHUSD"
RESOLUTION = "1d"

API_URL = "https://api.india.delta.exchange/v2/history/candles"
REQUEST_TIMEOUT = 60  # seconds

def fetch_historical_data_in_chunks(start_date: int, end_date: int, chunk_days: int = CHUNK_DAYS) -> pd.DataFrame:
    """
    Fetch historical candle data in consecutive chunks and return a single DataFrame.
    """
    start_date, end_date = int(start_date), int(end_date)
    if start_date >= end_date:
        raise ValueError("start_date must be earlier than end_date")

    chunk_seconds = int(chunk_days * 24 * 60 * 60)
    current_from = start_date
    dfs = []

    while current_from <= end_date:
        current_to = min(current_from + chunk_seconds - 1, end_date)
        from_str = datetime.datetime.fromtimestamp(current_from, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        to_str = datetime.datetime.fromtimestamp(current_to, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"Fetching chunk: {from_str} -> {to_str}")

        try:
            params = {
                "resolution": RESOLUTION,
                "symbol": SYMBOL,
                "start": current_from,
                "end": current_to,
            }
            r = requests.get(API_URL, params=params, headers={"Accept": "application/json"}, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            payload = r.json()
            result = payload.get("result", [])

            if not result:
                print(f"  ...No data returned for chunk.")
            else:
                df = pd.DataFrame(result)
                # Standard Delta Exchange mapping: [open, high, low, close, time, volume]
                if df.shape[1] >= 6:
                    df = df.iloc[:, :6]
                    df.columns = ["Open", "High", "Low", "Close", "time", "Volume"]
                else:
                    df = df.rename(columns={0: "Open", 1: "High", 2: "Low", 3: "Close", 4: "time", 5: "Volume"})

                # Convert to datetime immediately to maintain consistency
                # df["time"] = df["time"].apply(lambda x: pd.to_datetime(x, unit='s'))
                # df["time"] = df["time"].dt.tz_localize('UTC').dt.tz_convert('Asia/Kolkata')
                dfs.append(df)
                print(f"  ...Success! Fetched {len(df)} candles.")

        except Exception as e:
            print(f"  ...Error for chunk: {e}")

        current_from = current_to + 1
        time.sleep(0.2)

    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

def process_and_save_data(df: Optional[pd.DataFrame], output_file: str = "bitcoin_1hour_historical_data.csv") -> None:
    if df is None or df.empty:
        print("No data was fetched. Exiting.")
        return

    # 1. Clean up column names (Lower case for logic, Title case for output)
    df.columns = [c.capitalize() if c.lower() != "time" else "time" for c in df.columns]

    # 2. Ensure 'time' is datetime
    # df["time"] = pd.to_datetime(df["time"], utc=True)
    
    # 3. Sort and Drop Duplicates
    df = df.dropna(subset=["time"])
    df = df.drop_duplicates(subset=["time"])
    df = df.sort_values(by="time").reset_index(drop=True)

    # 4. Final Column Reorder
    expected = ["time", "Open", "High", "Low", "Close", "Volume"]
    df = df[[c for c in expected if c in df.columns]]

    # Save
    for i in range(len(df)):
        row = df.iloc[i]
        HistoricalData.objects.get_or_create(
            symbol = SYMBOL,
            timeframe = RESOLUTION,
            timestamp = row['time'],
            c_open = row['Open'],
            c_close = row['Close'],
            c_high = row['High'],
            c_low = row['Low'],
            c_volume = row['Volume'],
            )
        
    # print(f"\nProcessed {len(df)} unique candles. Saved to {output_file}")
    # print(df.head(3))

def main():
    print("--- Starting Historical Data Fetcher ---")
    try:
        output_file = f"./ohlc_data/{SYMBOL}_{RESOLUTION}_{YEARS}.csv"
        data = fetch_historical_data_in_chunks(START_DATE, END_DATE)
        process_and_save_data(data, output_file=output_file)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except Exception as e:
        print(f"Fatal error: {e}")

