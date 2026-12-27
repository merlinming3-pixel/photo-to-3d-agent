#!/usr/bin/env python3
"""太阳高度和方位（NOAA 近似公式，误差约 0.5 度）。
  sun.py --lat 34.056 --lon -118.2365 --date 2026-12-24 --time 15:30 --tz -8
也可被导入：sun(lat,lon,date,hour,tz) → (高度°, 方位°，北=0 顺时针)"""
import argparse,datetime as D,math
def sun(lat,lon,date,hour,tz):
    n=date.timetuple().tm_yday; g=2*math.pi/365*(n-1+(hour-12)/24); s,c=math.sin,math.cos
    eq=229.18*(.000075+.001868*c(g)-.032077*s(g)-.014615*c(2*g)-.040849*s(2*g))
    de=.006918-.399912*c(g)+.070257*s(g)-.006758*c(2*g)+.000907*s(2*g)-.002697*c(3*g)+.00148*s(3*g)
    la=math.radians(lat); ha=math.radians((hour*60+eq+4*lon-60*tz)/4-180); el=math.asin(s(la)*s(de)+c(la)*c(de)*c(ha))
    return math.degrees(el),(math.degrees(math.atan2(s(ha),c(ha)*s(la)-math.tan(de)*c(la)))+180)%360
def direction(el,az,north=(0,1)):
    """指向太阳的单位向量（Blender：z 向上；north 是正北在 xy 平面的方向）"""
    e,a=math.radians(el),math.radians(az); nx,ny=north; k=math.hypot(nx,ny); nx,ny=nx/k,ny/k; ex,ey=ny,-nx
    return (math.cos(e)*(math.sin(a)*ex+math.cos(a)*nx),math.cos(e)*(math.sin(a)*ey+math.cos(a)*ny),math.sin(e))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); [p.add_argument('--'+k,type=float,required=True) for k in ('lat','lon','tz')]; p.add_argument('--date',required=True); p.add_argument('--time',required=True); a=p.parse_args()
    h,m=map(int,a.time.split(':')); e,z=sun(a.lat,a.lon,D.date.fromisoformat(a.date),h+m/60,a.tz); print(f'太阳高度 {e:.1f}°，方位 {z:.1f}°（北=0，顺时针）'+('；太阳在地平线下' if e<0 else ''))
