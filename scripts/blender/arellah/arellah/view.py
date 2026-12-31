import bpy, sys
S=(__import__("os").path.expanduser("~/Documents/Arellah/yapim/")+"arellah/"); sc=bpy.data.scenes["Arellah"]; bpy.context.window_manager.windows[0].scene=sc; Q={}; exec(open(S+"shoot.py").read(),Q); tag,n=sys.argv[-2:]
VW=dict(on=Q["FULL"],arka=Q["BACK"],ust=("ust",(-.8,-2.8,1.45),(0,0,1.34),100,1000,1000),bel=("bel",(-.5,-1.9,1.12),(0,0,1.05),100,1000,900),paca=("paca",(-1.,-2.4,.5),(0,0,.28),90,900,1000),popo=("popo",(.8,2.4,1.1),(0,0,1.03),110,900,800))
Q["shoot"](tag,[VW[n]])
