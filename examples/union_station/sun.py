import numpy as np, datetime as D
lat,lon=np.radians(34.056),-118.2365
def sun(d,h,tz=-8):
    n=d.timetuple().tm_yday; g=2*np.pi/365*(n-1+(h-12)/24)
    eq=229.18*(.000075+.001868*np.cos(g)-.032077*np.sin(g)-.014615*np.cos(2*g)-.040849*np.sin(2*g))
    de=.006918-.399912*np.cos(g)+.070257*np.sin(g)-.006758*np.cos(2*g)+.000907*np.sin(2*g)-.002697*np.cos(3*g)+.00148*np.sin(3*g)
    ha=np.radians((h*60+eq+4*lon-60*tz)/4-180); el=np.arcsin(np.sin(lat)*np.sin(de)+np.cos(lat)*np.cos(de)*np.cos(ha))
    az=np.degrees(np.arctan2(np.sin(ha),np.cos(ha)*np.sin(lat)-np.tan(de)*np.cos(lat)))+180; return np.degrees(el),az
if __name__=='__main__':
    print('当前场景: 高度12.5°, 方位',279-np.degrees(np.arctan2(.56,.83)),'(立面朝向按279°)')
    for m,d in((10,20),(11,5),(11,20),(12,24),(1,20),(2,5),(2,15),(2,25),(3,5)):
        r=[(h,*sun(D.date(2026,m,d),h,-7 if (m==10) else -8)) for h in(15.5,16,16+10/60,16.5,17)]; print(m,d,' '.join(f'{int(h)}:{int(round(h%1*60)):02d} el{e:.1f} az{a:.0f}' for h,e,a in r))
