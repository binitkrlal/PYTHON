"""Run from the repository root after installing requirements."""
import sqlite3
from pathlib import Path
import pandas as pd

raw = pd.read_csv('data/raw.csv')
orders = raw.drop_duplicates().copy()
assert orders.OrderID.is_unique and orders.OrderID.notna().all(), 'Conflicting IDs'
orders.City = orders.City.str.strip().str.title().replace('', 'Unknown').fillna('Unknown')
orders.Date = pd.to_datetime(orders.Date,errors='raise').dt.strftime('%Y-%m-%d')
assert not orders.isna().any().any()
assert orders.Returned.isin([0,1]).all() and orders.Discount.between(0,100).all()
assert (orders[['Price','Cost','Freight']] >= 0).all().all()
# All sale prices in this sample are whole rupees.
assert ((orders.Price*(100-orders.Discount))%100 == 0).all()
db = sqlite3.connect(':memory:')
orders.to_sql('orders',db,index=False)
db.executescript(Path('analysis.sql').read_text())
result = pd.read_sql('SELECT * FROM economics ORDER BY OrderID',db)
paid = orders.Price - orders.Price*orders.Discount//100
kept = 1-orders.Returned
revenue = paid*kept
contribution = revenue-orders.Cost*kept-orders.Freight*(1+orders.Returned)
for field, series in [('Paid',paid),('Revenue',revenue),('Contribution',contribution)]:
    pd.testing.assert_series_equal(result.set_index('OrderID')[field].sort_index(),
        series.set_axis(orders.OrderID).sort_index(),check_names=False)
result.to_csv('data/orders.csv',index=False)
for name in ['category_summary','promo_review','monthly']:
    table = pd.read_sql('SELECT * FROM '+name,db)
    table.to_csv('results/'+name+'.csv',index=False)
db.close()
print(len(raw)-len(orders),'duplicates removed;',len(result),'orders validated')
print(result[['Returned','Revenue','Contribution']].sum())
print('Unknown cities:',orders.City.eq('Unknown').sum())
