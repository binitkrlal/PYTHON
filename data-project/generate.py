"""Reproduce the fictional store export. Run from the project directory."""
import random
import pandas as pd

rng = random.Random(27)
rows = []
# Base price, unit cost, baseline return probability
catalog = {'Audio': (1600,1130,.09), 'Footwear': (1200,780,.18),
           'Home': (850,540,.06), 'Apparel': (720,430,.15)}
for i in range(12000):
    category = rng.choice(list(catalog))
    price, cost, risk = catalog[category]
    city = rng.choice(['Delhi','Noida','Lucknow','Jaipur','Gurugram'])
    discount = rng.choices([0,10,20,30],[25,40,25,10])[0]
    day = pd.Timestamp('2025-01-01') + pd.Timedelta(days=rng.randrange(365))
    returned = rng.random() < risk + .002 * discount
    rows.append([i+1,day.date(),city,category,price,cost,discount,
                 rng.randint(45,95),int(returned)])
df = pd.DataFrame(rows,columns='OrderID Date City Category Price Cost Discount Freight Returned'.split())
df.loc[:99,'City'] = df.loc[:99,'City'].str.lower()+' '
df.loc[100:124,'City'] = None
pd.concat([df,df.sample(60,random_state=27)]).to_csv('data/raw.csv',index=False)
