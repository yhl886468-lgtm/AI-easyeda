"""SI units, ideal models. No implied component ratings."""
from math import pi,sqrt,isfinite
def calculate(kind,*a):
    if not all(isfinite(x) and x>0 for x in a):raise ValueError('finite positive SI inputs required')
    if kind=='divider':
        v,r1,r2,c=a
        i=v/(r1+r2)
        return dict(V=i*r2,P1_W=i*i*r1,P2_W=i*i*r2,fc_Hz=(1/r1+1/r2)/(2*pi*c))
    if kind=='buck':
        vi,vo,i,l,f=a
        if vi<=vo:raise ValueError('buck headroom')
        d=vo/vi;di=(vi-vo)*d/(l*f)
        if i<=di/2:raise ValueError('outside CCM')
        return dict(D=d,ripple_A=di,peak_A=i+di/2,rms_A=sqrt(i*i+di*di/12))
    raise ValueError(kind)
if __name__=='__main__':
    import sys
    print(calculate(sys.argv[1],*map(float,sys.argv[2:])))
