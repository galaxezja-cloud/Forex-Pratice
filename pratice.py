import pandas as pd
from datetime import datetime

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

timequery = datetime(2023,10,1,12,00,2)
df = pd.read_csv('forexdatapratice.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])
timequery_df = df[df['timestamp'] <= timequery]

print("\nTrying the Price Change Shift\n")

manual_data = {
    'High': [1.1075, 1.1085,1.1092, 1.1097, 1.1101,
        1.1110, 1.1105, 1.1100,
        1.1098, 1.1095, 1.1090],
    'Low': [1.1035, 1.1055,1.1076, 1.1080,
        1.1083,
        1.1095, 1.1088, 1.1080,
        1.1075, 1.1072, 1.1069],
    'timestamp': ['2023-10-01 12:00:00',
        '2023-10-01 12:00:01',
        '2023-10-01 12:00:02',
        '2023-10-01 12:00:03',
        '2023-10-01 12:00:04',
        '2023-10-01 12:00:05',
        '2023-10-01 12:00:06',
        '2023-10-01 12:00:07',
        '2023-10-01 12:00:08',
        '2023-10-01 12:00:09',
        '2023-10-01 12:00:10'],
    'open_values': [1.1050, 1.1055, 1.1065, 1.1070, 1.1080, 1.1090, 1.1100, 1.1105, 1.1102, 1.1097, 1.1088],
    'close_values': [1.1055, 1.1065, 1.1070, 1.1080, 1.1085, 1.1098, 1.1103, 1.1109, 1.1100, 1.1093, 1.1080]
}

manual_df = pd.DataFrame(manual_data)
manual_df['timestamp'] = pd.to_datetime(manual_df['timestamp'])

# Merge the dataframes
merged_df = pd.merge(df, manual_df, on='timestamp', how='left', suffixes=('_x', '_y'))

print(merged_df)

# Use the correct column names for High and Low (from manual_df which has _y suffix)
merged_df['Range'] = merged_df['High_y'] - merged_df['Low_y']
high_volatility = merged_df[merged_df['Range'] > 0.002]
merged_df.set_index('timestamp', inplace=True)
print(merged_df)

dohlc = pd.DataFrame({
    'open_values': merged_df['open_values_y'].resample('s').first(),
    'High': merged_df['High_y'].resample('s').max(),
    'Low': merged_df['Low_y'].resample('s').min(),
    'volume': merged_df['volume'].resample('s').sum(),
    'close_values': merged_df['close_values_y'].resample('s').last()
}).dropna()

dohlc['Returns'] = dohlc['close_values'].pct_change()*100
print(dohlc[['open_values', 'High', 'Low', 'Returns']])
dohlc['Signal'] = dohlc['Returns'].apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
dohlc['P/L'] = dohlc['Returns']*dohlc['Signal']
dohlc_reset = dohlc.reset_index()



try:
    dohlc.to_csv('forexdatapratice.csv')
    print("Successful")
except:
    print("An error occurred")