import pandas as pd
pd.set_option('display.max_columns',None)
pd.set_option('display.max_rows',None)
pd.set_option('display.width',None)
def calculate_rsi(data,period=14):
    delta=data.diff()
    gain=(delta.where(delta>0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0)).rolling(window=period).mean()
    rs=gain/loss
    rsi=100-(100/(1+rs))
    return rsi

df=pd.read_csv("NewForexData.csv")
df['timestamp']=pd.to_datetime(df['timestamp'])
df.set_index('timestamp',inplace=True)
min1_TF={
    'open':df['open'].resample('1min').first(),
    'high':df['high'].resample('1min').max(),
    'low':df['high'].resample('1min').min(),
    'close':df['close'].resample('1min').last(),
    'volume':df['volume'].resample('1min').sum()
}
min1_df=pd.DataFrame(min1_TF).dropna()
min1_df['SMA5']=min1_TF['close'].rolling(window=5).mean()
min1_df['SMA10']=min1_TF['close'].rolling(window=10).mean()
min1_df['RSI']=calculate_rsi(df['close'],period=14)

min5_TF={
    'open':df['open'].resample('5min').first(),
    'high':df['high'].resample('5min').max(),
    'low':df['high'].resample('5min').min(),
    'close':df['close'].resample('5min').last(),
    'volume':df['volume'].resample('5min').sum()
}
min5_df=pd.DataFrame(min5_TF).dropna()
min5_df['SMA5']=min1_TF['close'].rolling(window=5).mean()
min5_df['SMA10']=min1_TF['close'].rolling(window=10).mean()
min5_df['RSI']=calculate_rsi(df['close'],period=14)

min1_df['1min_Signal']='No action'
min1_df.loc[(min1_df['SMA5']>min1_df['SMA10'])&(min1_df['RSI']<30),'1min_Signal']='Buy'
min1_df.loc[(min1_df['RSI']>70),'1min_Signal']='Sell'
min5_df['5min_Signal']='No action'
min5_df.loc[(min5_df['SMA5']>min5_df['SMA10'])&(min5_df['RSI']<30),'5min_Signal']='Buy'
min5_df.loc[(min5_df['RSI']>70),'5min_Signal']='Sell'

combo=min1_df[['close','SMA5','RSI','1min_Signal']].join(min5_df[['close','SMA5','RSI','5min_Signal']],rsuffix='5min').dropna()
combo['Go_Signal']='No action'
combo.loc[(combo['1min_Signal']=='Buy')&(combo['5min_Signal']=='Buy'),'Go_Signal']='Buy'
combo.loc[(combo['1min_Signal']=='Sell')&(combo['5min_Signal']=='Sell'),'Go_Signal']='Sell'

print(combo[['close','RSI','SMA5','Go_Signal']])













