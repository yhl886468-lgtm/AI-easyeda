"""Planar segment vs segment/circular pad, coordinates mm. Not polygon DRC."""
from math import dist,isfinite
def point(p,a,b):
    x,y=a;u,v=b[0]-x,b[1]-y
    t=0 if a==b else max(0,min(1,((p[0]-x)*u+(p[1]-y)*v)/(u*u+v*v)))
    return dist(p,(x+t*u,y+t*v))
def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def gap(a,b,w,c,d,v):
    if not all(len(p)==2 and all(map(isfinite,p)) for p in (a,b,c,d)) or not (0<=w<1e9 and 0<=v<1e9):raise ValueError('geometry')
    hit=cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0
    center=0 if hit else min(point(a,c,d),point(b,c,d),point(c,a,b),point(d,a,b))
    return center-(w+v)/2
def protected(a,b,w,rect):
    x,y,X,Y=rect
    if not(x<X and y<Y):raise ValueError('bounds')
    corners=[(x,y),(x,Y),(X,Y),(X,y),(x,y)]
    return (x<=a[0]<=X and y<=a[1]<=Y) or any(gap(a,b,w,c,d,0)<=0 for c,d in zip(corners,corners[1:]))
if __name__=='__main__':
    import json,sys
    req=json.load(sys.stdin)
    print(json.dumps([{'gap':gap(**item)} if 'rect' not in item else {'intersects':protected(**item)} for item in req]))
