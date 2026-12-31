import pandas_ta as ta
import pandas as pd 
from historical_data.models import HistoricalData

def supertrend():
    data = HistoricalData.objects.filter(timeframe='1d')
    df = pd.DataFrame([[item.symbol, item.timestamp, item.c_open, item.c_close, item.c_high, item.c_low] for item in data], 
                      columns=['symbol', 'time', 'open', 'close', 'high', 'low'])
    supertrend = ta.supertrend(high=df['high'], low=df['low'], close=df['close'], length=20, multiplier=2)
    df['supertrend'] = supertrend['SUPERT_20_2']
    df['trend'] = supertrend['SUPERTd_20_2']
    df = df[30:]
    
    in_position = False
    direction = ""
    trades = []
    rr_ratio = 1
    columns = ["entry_time", "exit_time", "entry_price", "exit_price", "stoploss_price", "tp_price", "direction"]                    

    for i in range(1, len(df)):
        current_row = df.iloc[i]
        previous_row = df.iloc[i-1]
        if not in_position:
            previous_trend = previous_row["trend"]
            current_trend = current_row["trend"]
            if previous_trend == -1 and current_trend == 1:
                entry_price = current_row["close"]
                entry_time = current_row["time"]
                stoploss_price = current_row["supertrend"]
                risk = abs(entry_price - stoploss_price)
                tp_price = entry_price + risk * rr_ratio
                direction = "long"
                in_position = True

            elif previous_trend == 1 and current_trend == -1:
                entry_price = current_row["close"]
                entry_time = current_row["time"]
                stoploss_price = current_row["supertrend"]
                risk = abs(entry_price - stoploss_price)
                tp_price = entry_price - risk * rr_ratio
                direction = "short"
                in_position = True

        else:
            if direction =="long":
                if stoploss_price > current_row["low"]:
                    exit_time = current_row["time"]
                    exit_price = stoploss_price
                    trades.append([entry_time, exit_time, entry_price, exit_price, stoploss_price, tp_price, direction])
                    in_position = False
                    direction = ""

                elif tp_price < current_row["high"]:
                    exit_time = current_row["time"]
                    exit_price = tp_price
                    trades.append([entry_time, exit_time, entry_price, exit_price, stoploss_price, tp_price, direction])
                    in_position = False
                    direction = ""
            elif direction == "short":
                if stoploss_price < current_row["high"]:
                    exit_time = current_row["time"]
                    exit_price = stoploss_price
                    trades.append([entry_time, exit_time, entry_price, exit_price, stoploss_price, tp_price, direction])
                    in_position = False
                    direction = ""
                elif tp_price > current_row["low"]:
                    exit_time = current_row["time"]
                    exit_price = tp_price
                    trades.append([entry_time, exit_time, entry_price, exit_price, stoploss_price, tp_price, direction])
                    in_position = False
                    direction = ""
    return pd.DataFrame(trades, columns=columns)            
