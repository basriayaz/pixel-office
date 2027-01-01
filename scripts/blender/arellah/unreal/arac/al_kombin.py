"""The office outfits in Unreal: python3 al_kombin.py 1 2 3 ...  -> SK_Plaza_NN on her skeleton. "hareket" brings the skirt-friendly motions."""
from al_ortak import *
import sys
for a in sys.argv[1:]:
    if a=="hareket":
        for n in("oturma_e","yazma_e","yuruyus_e"): print(n,go(HAREKET%n)[:120])
        continue
    n="Plaza_%02d"%int(a); print(n,go(ICE%(n,n,n))[-260:]); print(go(MAL%(n,n))[-200:],flush=True)
