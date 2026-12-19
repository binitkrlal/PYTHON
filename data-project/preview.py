"""Render a static companion to the Power BI report."""
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('data/orders.csv')
ink,green,red = '#142f49','#008477','#c4442c'
plt.rcParams.update({'text.color':ink,'xtick.color':ink,'ytick.color':ink,'svg.fonttype':'none'})
fig=plt.figure(figsize=(13,6.7),facecolor='#f3f6fa')
fig.text(.055,.925,'Retail returns and discount review',fontsize=24,weight='bold')
fig.text(.055,.866,'BINIT KUMAR LAL    /    2025 SIMULATED ORDERS    /    INR',fontsize=10,color=green,weight='bold')
for i,(name,value) in enumerate([('Orders',f'{len(df):,}'),('Net sales',f'{df.Revenue.sum():,}'),('Contribution',f'{df.Contribution.sum():,}'),('Return rate',f'{df.Returned.mean():.2%}')]):
    x=.055+i*.235
    fig.text(x,.76,name,fontsize=12)
    fig.text(x,.695,value,fontsize=21,weight='bold')
for i,(key,title) in enumerate([('Category','Return rate by category'),('Discount','Average contribution per order (INR)')]):
    ax=fig.add_axes([.055+i*.47,.205,.42,.36])
    s=df.groupby(key).Returned.mean().sort_values(ascending=False)*100 if not i else df.groupby(key).Contribution.mean()
    bars=ax.bar([str(x)+('%' if i else '') for x in s.index],s,width=.57,color=[red if v<0 else green for v in s])
    ax.bar_label(bars,labels=[f'{v:.2f}'+('' if i else '%') for v in s],padding=5,weight='bold')
    ax.set_ylim(min(0,s.min()*1.9),s.max()*1.25)
    ax.axhline(0,color=ink,lw=.7)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis='x',length=0,pad=9)
    ax.set_title(title,loc='left',pad=13,weight='bold',color=ink,fontsize=14)
fig.text(.055,.065,'At 30% off, all four categories averaged a loss. In Audio, even a kept item sold below cost.',fontsize=14,weight='bold')
fig.savefig('results/dashboard.svg')
fig.savefig('results/dashboard.png',dpi=140)
