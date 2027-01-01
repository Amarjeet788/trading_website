import pandas as pd

def analyze_trades(trade_df:pd.DataFrame)->list:
    """ Transforms trades to humans understandable stats.

    required columns: ['', '', '', '', '']
    output dataframe would have these columns:
        ['', '', '', '', '']
    """
    trade_df['direction'] = trade_df['direction'].replace({'short':-1, 'long':1})
    trade_df['pnl'] = (trade_df['exit_price'] - trade_df['entry_price']) * trade_df['direction']
    trade_df['duration'] = (pd.to_datetime(trade_df['exit_time']) - pd.to_datetime(trade_df['entry_time'])).dt.total_seconds() / 60

    total_trades = len(trade_df)
    wins = (trade_df['pnl'] > 0).sum()
    losses = (trade_df['pnl'] < 0).sum()
    breakeven = (trade_df['pnl'] == 0).sum()
    total_pnl = trade_df['pnl'].sum()
    avg_trade = trade_df['pnl'].mean()
    win_rate = (wins / total_trades) * 100 if total_trades else 0
    avg_win = trade_df.loc[trade_df['pnl'] > 0, 'pnl'].mean() if wins else 0
    avg_loss = trade_df.loc[trade_df['pnl'] < 0, 'pnl'].mean() if losses else 0
    max_win = trade_df['pnl'].max() if total_trades else 0
    max_loss = trade_df['pnl'].min() if total_trades else 0
    gross_profit = trade_df.loc[trade_df['pnl'] > 0, 'pnl'].sum()
    gross_loss = abs(trade_df.loc[trade_df['pnl'] < 0, 'pnl'].sum())
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
    avg_duration = trade_df['duration'].mean() if not trade_df['duration'].empty else 0

    # print('\n=== PERFORMANCE SUMMARY ===')
    output = []
    output.append(f'Total trades       : {total_trades}')
    output.append(f'Wins               : {wins}')
    output.append(f'Losses             : {losses}')
    output.append(f'Breakeven          : {breakeven}')
    output.append(f'Win rate           : {win_rate:.2f}%')
    output.append(f'Total P&L          : {total_pnl:.2f}')
    output.append(f'Average trade      : {avg_trade:.2f}')
    output.append(f'Average win        : {avg_win:.2f}')
    output.append(f'Average loss       : {avg_loss:.2f}')
    output.append(f'Max win            : {max_win:.2f}')
    output.append(f'Max loss           : {max_loss:.2f}')
    output.append(f'Profit factor      : {profit_factor:.2f}')
    output.append(f'Average duration   : {avg_duration:.2f} minutes')
    # print('\nTrade details with P&L:')
    #print(trade_df[['entry_time', 'entry_price', 'direction', 'exit_price', 'exit_time', 'pnl']].to_string(index=False))
    return output
