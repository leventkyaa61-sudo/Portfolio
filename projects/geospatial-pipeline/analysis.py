from pathlib import Path
import sqlite3, json
import pandas as pd
import numpy as np
from pyproj import Geod
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
c=pd.read_csv(P/'coordinates.csv'); p=pd.read_csv(P/'population.csv')
assert c.id.is_unique and c.district.is_unique and p.district.is_unique
assert c.lat.between(-90,90).all() and c.lon.between(-180,180).all() and (p.population_2025>0).all()
d=c.merge(p,on='district',validate='one_to_one',how='outer',indicator=True)
assert len(d)==18 and (d._merge=='both').all(); d=d.drop(columns='_merge')
assert d.population_2025.sum()==823323
ref=d.loc[d.district=='Ortahisar'].iloc[0]; g=Geod(ellps='WGS84')
d['distance_km']=g.inv(np.full(len(d),ref.lon),np.full(len(d),ref.lat),d.lon.to_numpy(),d.lat.to_numpy())[2]/1000
d['share_pct']=100*d.population_2025/d.population_2025.sum()
d.to_csv(P/'districts.csv',index=False,float_format='%.6f')
with sqlite3.connect(P/'trabzon.sqlite') as db:
    d.to_sql('districts',db,if_exists='replace',index=False)
    db.executescript('DROP TABLE IF EXISTS district_index; CREATE VIRTUAL TABLE district_index USING rtree(id,min_lon,max_lon,min_lat,max_lat); INSERT INTO district_index SELECT rowid,lon,lon,lat,lat FROM districts;')
    ranked=pd.read_sql_query('SELECT district,population_2025,share_pct,distance_km FROM districts ORDER BY population_2025 DESC',db)
    bands=pd.read_sql_query('''SELECT CASE WHEN distance_km<20 THEN '0–<20 km' WHEN distance_km<40 THEN '20–<40 km' ELSE '40+ km' END AS band, COUNT(*) AS districts, SUM(population_2025) AS population FROM districts GROUP BY 1 ORDER BY MIN(distance_km)''',db)
    box=pd.read_sql_query('SELECT d.district,d.population_2025 FROM district_index r JOIN districts d ON d.rowid=r.id WHERE r.min_lon<=40 AND r.max_lon>=39.5 AND r.min_lat<=41.1 AND r.max_lat>=40.8 ORDER BY d.population_2025 DESC',db)
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
bands.to_csv(P/'distance_bands.csv',index=False); box.to_csv(P/'bounding_box.csv',index=False)
features=[{'type':'Feature','geometry':{'type':'Point','coordinates':[r.lon,r.lat]},'properties':{'id':r.id,'district':r.district,'population':int(r.population_2025),'distance_km':round(r.distance_km,3)}} for r in d.itertuples()]
(P/'districts.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False,indent=2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(10,5.6)); sc=ax.scatter(d.lon,d.lat,s=30+850*d.population_2025/d.population_2025.max(),c=d.distance_km,cmap='viridis',edgecolor='white',linewidth=.8); 
for r in d.itertuples(): ax.annotate(r.district,(r.lon,r.lat),xytext=(4,5),textcoords='offset points',fontsize=8)
ax.set(xlabel='Longitude (°E)',ylabel='Latitude (°N)',title='District representative points • Trabzon, Türkiye'); ax.set_aspect(1/np.cos(np.deg2rad(d.lat.mean()))); ax.margins(.13); fig.colorbar(sc,ax=ax,label='Geodesic distance from Ortahisar (km)'); fig.text(.1,.025,'Symbol area scales with population; points are not district boundaries. Source: Open Admin Data / TÜİK via TurkiyeMap.',fontsize=8); fig.savefig(P/'point-map.png',dpi=180,bbox_inches='tight'); plt.close(fig)
fig,ax=plt.subplots(figsize=(9,6)); r=ranked.sort_values('population_2025'); ax.barh(r.district,r.population_2025,color='#187c83'); ax.set(xlabel='Population (2025)',title='Population distribution across 18 districts'); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(P/'population.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5)); ax.scatter(d.distance_km,d.population_2025,color='#187c83'); ax.set(xlabel='Geodesic distance from Ortahisar point (km)',ylabel='District population',title='Population and distance from Ortahisar'); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(P/'distance.png',dpi=180); plt.close(fig)
print(ranked.head(3).to_string(index=False)); print(bands.to_string(index=False)); print(box.to_string(index=False)); print(d.loc[d.distance_km.idxmax()].to_dict()); print('total',d.population_2025.sum(),'top2 share',ranked.head(2).share_pct.sum())
# Population and distance correlation analysis

x = d["distance_km"]
y = d["population_2025"]

pearson = x.corr(y)
spearman = x.rank().corr(y.rank())

print("\n--- Correlation Analysis ---")
print(f"Pearson: {pearson:.4f}")
print(f"Spearman: {spearman:.4f}")

fig, ax = plt.subplots(figsize=(9, 6))

ax.scatter(x, y, color="steelblue")

for row in d.itertuples():
    ax.annotate(
        row.district,
        (row.distance_km, row.population_2025),
        fontsize=8
    )

ax.set_xlabel("Distance from Ortahisar (km)")
ax.set_ylabel("Population (2025)")
ax.set_title("Population vs. Geodesic Distance")
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(P / "correlation.png", dpi=300)
plt.close(fig)
# Sensitivity analysis excluding Ortahisar

subset = d[d["district"] != "Ortahisar"]

x2 = subset["distance_km"]
y2 = subset["population_2025"]

pearson2 = x2.corr(y2)
spearman2 = x2.rank().corr(y2.rank())

print("\n--- Sensitivity Analysis ---")
print(f"Districts: {len(subset)}")
print(f"Pearson: {pearson2:.4f}")
print(f"Spearman: {spearman2:.4f}")