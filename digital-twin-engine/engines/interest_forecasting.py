"""Bounded, interpretable trend forecasts; no calibrated probability claims."""
from datetime import date, timedelta
import numpy as np


def forecast(points, horizon_weeks=4):
    points = sorted(points, key=lambda p: p['snapshot_day'])
    dates = [date.fromisoformat(p['snapshot_day']) for p in points]
    y = np.array([float(p['mean_interest']) for p in points])
    if not len(y):
        raise ValueError('Empty topic series')
    if len(set(dates)) != len(dates) or not np.isfinite(y).all() or np.any((y<0)|(y>1)):
        raise ValueError('Invalid topic history')
    x = np.array([(d-dates[0]).days/7 for d in dates])
    # Last-point anchored trend, evaluated against persistence on held-out dates.
    def slope(a,b):
        return float(np.polyfit(a,b,1)[0]) if len(a)>=2 and a[-1]>a[0] else 0.0
    enough = len(y)>=5 and x[-1]>=4
    raw_slope = slope(x,y) if enough else None
    naive_errors, trend_errors = [], []
    if enough:
        for i in range(3,len(y)):
            naive_errors.append(abs(y[i]-y[i-1]))
            pred=np.clip(y[i-1]+slope(x[:i],y[:i])*(x[i]-x[i-1]),0,1)
            trend_errors.append(abs(y[i]-pred))
    naive_mae=float(np.mean(naive_errors)) if naive_errors else None
    trend_mae=float(np.mean(trend_errors)) if trend_errors else None
    use_trend=enough and trend_mae+1e-12<naive_mae
    applied=raw_slope if use_trend else 0.0
    future=[{'date':(dates[-1]+timedelta(weeks=w)).isoformat(),'mean_interest':float(np.clip(y[-1]+applied*w,0,1))} for w in range(1,horizon_weeks+1)] if enough else []
    change=float(y[-1]-y[0]) if len(y)>1 else None
    direction='insufficient_history' if not enough else ('rising' if raw_slope>=0.005 else 'declining' if raw_slope<=-0.005 else 'stable')
    return {'current_interest':float(y[-1]),'history_points':len(y),'history_span_days':(dates[-1]-dates[0]).days,'change_percentage_points':None if change is None else change*100,'weekly_change_points':None if raw_slope is None else raw_slope*100,'direction':direction,'method':('anchored_linear_trend' if use_trend else 'persistence_baseline') if enough else 'insufficient_history','backtest':{'naive_mae':naive_mae,'trend_mae':trend_mae,'evaluations':len(naive_errors)},'forecast':future,'forecast_interest':future[-1]['mean_interest'] if future else None}
