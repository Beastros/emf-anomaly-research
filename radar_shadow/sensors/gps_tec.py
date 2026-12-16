"""GPS ionosphere ripple test. Needs RINEX obs (obs/*.o) for blyt and pie1, days 071-075 of 1997, and IGS sp3 orbits, from the
NOAA CORS archive on AWS (noaa-cors-pds). Writes ipp.csv: detrended TEC at each ionospheric pierce point (350 km)."""
import georinex as gr,numpy as np,pandas as pd,glob,warnings;warnings.filterwarnings("ignore")
c=299792458.0;f1=1575.42e6;f2=1227.60e6;l1=c/f1;l2=c/f2;K=40.3e16*(1/f2**2-1/f1**2)
sp3={}
for f in sorted(glob.glob("igs*.sp3")):
    s=gr.load(f); sp3[f]=s
def satpos(tt,sv):
    for s in sp3.values():
        if s.time.values[0]<=np.datetime64(tt)<=s.time.values[-1] and sv in s.sv.values:
            p=s.position.sel(sv=sv).interp(time=tt,method="cubic").values*1000; return p
    return None
def ecef2lla(x,y,z):
    a=6378137.0;e2=6.69437999014e-3;lon=np.arctan2(y,x);p=np.hypot(x,y);lat=np.arctan2(z,p*(1-e2))
    for _ in range(5):N=a/np.sqrt(1-e2*np.sin(lat)**2);lat=np.arctan2(z+e2*N*np.sin(lat),p)
    return np.degrees(lat),np.degrees(lon)
PHX=(33.45,-112.07);RNG=(32.36,-112.9)
def dist(la,lo,p):return 111.32*np.hypot(la-p[0],(lo-p[1])*np.cos(np.radians(p[0])))
out=[]
for f in sorted(glob.glob("obs/*.o")):
    st=f[4:8];doy=int(f[8:11]);d=gr.load(f,meas=["L1","L2"],use="G");rx=np.array(d.position)
    base=np.datetime64("1997-01-01")+np.timedelta64(doy-1,"D")
    # sidereal-shifted window aligned to Mar14 02:45-05:45 UTC
    shift=np.timedelta64(int((doy-73)*-236),"s")
    t0=base+np.timedelta64(2*3600+45*60,"s")+shift;t1=t0+np.timedelta64(3*3600,"s")
    for sv in d.sv.values:
        x=d.sel(sv=sv);g=(x.L1*l1-x.L2*l2).to_series().dropna()
        g=g[(g.index>=t0-np.timedelta64(1800,"s"))&(g.index<=t1+np.timedelta64(1800,"s"))]
        if len(g)<120: continue
        # split arcs at gaps/cycle slips
        tec=g/K; jump=(tec.diff().abs()>1.0)|(tec.index.to_series().diff()>pd.Timedelta("2min"))
        arc=jump.cumsum()
        for a,s in tec.groupby(arc):
            if len(s)<80: continue
            dt=s-s.rolling(61,center=True,min_periods=40).mean()
            s=s[(s.index>=t0)&(s.index<=t1)];dt=dt.reindex(s.index)
            for tt in s.index[::4]:
                p=satpos(tt,sv)
                if p is None:continue
                u=p-rx;u/=np.linalg.norm(u)
                # IPP at 350 km: intersect ray with sphere R+350
                R=6371e3+350e3;b=2*np.dot(rx,u);cc=np.dot(rx,rx)-R**2;tq=(-b+np.sqrt(b*b-4*cc))/2;ip=rx+tq*u
                el=np.degrees(np.arcsin(np.dot(u,rx/np.linalg.norm(rx))))
                if el<15:continue
                la,lo=ecef2lla(*ip)
                out.append(dict(st=st,doy=doy,sv=sv,t=str(tt),dt_min=float((tt-t0)/np.timedelta64(60,"s")),la=la,lo=lo,el=el,dtec=float(dt.loc[tt]) if np.isfinite(dt.loc[tt]) else np.nan))
pd.DataFrame(out).to_csv("ipp.csv",index=False);print(len(out))
