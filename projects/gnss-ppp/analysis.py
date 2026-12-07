from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
p=Path(__file__).parent
# Download original data from source if not already present.
f=p/'gps_only_ppp.pos.txt'
if not f.exists():
 import urllib.request
 urllib.request.urlretrieve('https://raw.githubusercontent.com/yagizalbayrak/ppp-tiger/main/gps_only_ppp.pos',f)
d=pd.read_csv(f,comment='%',sep=r'\s+',header=None,names='date time X Y Z Q ns sx sy sz sxy syz szx age ratio'.split())
t=pd.to_datetime(d.date+' '+d.time); d['seconds']=(t-t.iloc[0]).dt.total_seconds()
ref=np.array([-3962108.,3381308.,3668679.]); delta=d[['X','Y','Z']].to_numpy()-ref
# WGS84 geodetic latitude via iteration, then local ENU rotation.
x,y,z=ref; lon=np.arctan2(y,x); rho=np.hypot(x,y); a=6378137.; e2=0.00669437999014; lat=np.arctan2(z,rho*(1-e2))
for _ in range(10):
 N=a/np.sqrt(1-e2*np.sin(lat)**2); lat=np.arctan2(z+e2*N*np.sin(lat),rho)
s,c=np.sin,np.cos
R=np.array([[-s(lon),c(lon),0],[-s(lat)*c(lon),-s(lat)*s(lon),c(lat)],[c(lat)*c(lon),c(lat)*s(lon),s(lat)]])
d[['E','N','U']]=delta@R.T; d['horizontal']=np.hypot(d.E,d.N); d['distance3d']=np.linalg.norm(delta,axis=1)
cols=['E','N','U','horizontal','distance3d']; v=d[cols]; stats=pd.DataFrame({'mean_m':v.mean(),'std_m':v.std(ddof=1),'rms_m':np.sqrt((v*v).mean()),'p95_abs_m':v.abs().quantile(.95)})
stats.to_csv(p/'statistics.csv'); d.to_csv(p/'results.csv',index=False)
for name,columns,title in [('enu',['E','N','U'],'Local coordinate offsets from header reference'),('distance',['horizontal','distance3d'],'Distance from header reference'),('uncertainty',['sx','sy','sz'],'Reported coordinate standard deviations')]:
 fig,ax=plt.subplots(figsize=(10,4));
 for col in columns: ax.plot(d.seconds,d[col],label=col,linewidth=1.3)
 ax.set(xlabel='Elapsed time (s)',ylabel='Metres',title=title); ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(p/(name+'.png'),dpi=160); plt.close(fig)
print(len(d),t.iloc[0],t.iloc[-1],d.Q.value_counts().to_dict(),d.ns.value_counts().to_dict()); print(stats.to_string()); print(d[['sx','sy','sz']].iloc[[0,-1]])

# Descriptive time-window analysis and horizontal offset scatter.
d['window'] = pd.cut(d.seconds, [-0.001,10,20,30], right=False, labels=['0–10','10–20','20–30'])
windows = d.groupby('window',observed=True).agg(epochs=('seconds','size'), horizontal_rms_m=('horizontal',lambda v: np.sqrt(np.mean(v**2))), rms_3d_m=('distance3d',lambda v: np.sqrt(np.mean(v**2))))
windows.to_csv(p/'windows.csv')
fig,ax=plt.subplots(figsize=(7,5)); scatter=ax.scatter(d.E,d.N,c=d.seconds,s=9,cmap='viridis'); ax.scatter([0],[0],marker='+',s=110,color='black',label='Header reference'); ax.set(xlabel='East offset (m)',ylabel='North offset (m)',title='Horizontal solution offsets'); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.legend(); fig.colorbar(scatter,ax=ax,label='Elapsed time (s)'); fig.tight_layout(); fig.savefig(p/'scatter.png',dpi=160); plt.close(fig)
