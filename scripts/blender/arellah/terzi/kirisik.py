"""Creases of worn denim, each with its own place on the pattern (metres, left panel): knee back, crotch, under the seat, over the shoe.
field(x,y,front,side) -> height in metres; used both for the mesh and for the painted normal and wear."""
import numpy as np
def creases(front,sg):
    r=np.random.default_rng(11+7*front+(3 if sg>0 else 0)); j=lambda a:r.uniform(-a,a); L=[]   # x0,y0,slope,bend,half length,width,height
    if front:
        for i in range(5): L.append((.080+.012*i+j(.006),.985-.030*i+j(.004),.42-.17*i+j(.05),-1.2+j(.5),.062-.004*i+j(.008),.0068+j(.001),.0024-.0002*i))   # from the crotch out to the hip
        for i in range(3): L.append((.075+j(.03),.585-.05*i+j(.008),(.25 if i%2 else -.22)+j(.06),j(2),.045+j(.01),.0085,.0011))                                   # around the knee, soft
        for i in range(4): L.append((.105+j(.03),.215-.034*i+j(.005),(.30 if i%2 else -.26)+j(.08),2.0+j(1.),.050+j(.012),.0080+j(.001),.0026-.0002*i))      # the break over the shoe
    else:
        for i in range(7): L.append((.112+(.030 if i%2 else -.028)+j(.010),.612-.026*i+j(.004),(.30 if i%2 else -.30)+j(.07),(1.5 if i%2 else 1.2)+j(.8),.058+j(.012),.0062+j(.001),.0034-.0003*abs(i-3)))   # knee back
        for i in range(3): L.append((.020+.035*i+j(.006),.880-.022*i+j(.004),-.42+.10*i+j(.05),-1.+j(.5),.060+j(.008),.0080,.0024))                             # under the seat
        for i in range(4): L.append((.110+j(.03),.230-.034*i+j(.005),(.28 if i%2 else -.30)+j(.08),1.5+j(1.),.055+j(.012),.0082+j(.001),.0026-.0002*i))
    return L
def field(x,y,front,sg):
    h=np.zeros_like(x)
    for x0,y0,m,c,l,w,a in creases(front,sg):
        u=x-x0; d=(y-(y0+m*u+c*u*u))/np.sqrt(1+m*m); t=np.exp(-np.abs(u/l)**3); q=d/w; h=h+a*t*(np.exp(-q*q)-.55*np.exp(-((q-1.9)/1.3)**2)-.35*np.exp(-((q+1.9)/1.3)**2))
    return h
