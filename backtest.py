import pandas as pd
import numpy as np

from MTF import min1_df, calculate_rsi

pd.set_option('display.max_columns',None)
pd.set_option('display.max_rows',None)
pd.set_option('display.width',None)

def calculate_rsi(data,period=14):
    delta=data.diff()
    gain=(delta.where(delta>0,0)).rolling(window=14).mean()
    loss=(-delta.where(delta<0,0)).rolling(window=14).mean()
    rs=gain/loss
    rsi=100-(100/(1+rs))
    return rsi

df=pd.read_csv("NewForexData.csv")
df['timestamp']=pd.to_datetime(df['timestamp'])
df.set_index('timestamp',inplace=True)
min1_data={
    'open': df['open'].resample('15min').first(),
    'high': df['high'].resample('15min').max(),
    'low': df['low'].resample('15min').min(),
    'close': df['close'].resample('15min').last(),
    'volume': df['volume'].resample('15min').sum()
}
one_df=pd.DataFrame(min1_data).dropna()
one_df['SMA20']=one_df['close'].rolling(window=20).mean()
one_df['SMA5']=one_df['close'].rolling(window=5).mean()
one_df['RSI']=calculate_rsi(one_df['close'],period=14)
one_df['Trade']='No action'
one_df.loc[(one_df['SMA5']>one_df['SMA20'])& (one_df['RSI']<30),'Trade']='BUY'
one_df.loc[(one_df['SMA5']<one_df['SMA20']) & (one_df['RSI']>70),'Trade']='SELL'

position_size=0.1
spreads=1.0
pip_value=10
spread_cost=spreads*pip_value
in_position=False
equity=1000

one_df['Position']=0
one_df['Trade_Profit']=0.0
one_df['Equity']=[]
Trades=[]

for i in  range(1,len(one_df)):
    if one_df['Signal'].iloc[i]=='BUY' and not in_position:
     entryprice=one_df['close'].iloc[i]+(spreads/1000)
     one_df['Position'].iloc[i]=1
     in_position=True
     Trades.append(
         {
             'entry_time':one_df.index[i],
             'entryprice':entryprice,
             'trade':'BUY'
         }
     )

     if one_df['Signal'].iloc[i] == 'SELL' and in_position:
      exitprice = one_df['close'].iloc[i] - (spreads / 1000)
      one_df['Position'].iloc[i] = 1
      in_position = True
      profit=pip_value*abs((exitprice-entryprice)*1000)-spread_cost
      one_df['Profits'].iloc[i]=profit
      equity+=profit
      one_df['Equity']=equity
      in_position=False
     Trades.append(
      {
        'exit_time': one_df.index[i],
        'exitprice': exitprice,
        'trade': 'SELL'
      }
      )
     if in_position:
      one_df['Position'].iloc[i] = 1
      one_df['Equity'].iloc[i] = equity

total_profits=one_df['Profits'].sum()
wins=len([t for t in Trades if 'profit' in t and t['Profit']>0])
total_trades=len([t for t in Trades if 'profit' in t])
win_rate=(wins/total_trades*100)
















