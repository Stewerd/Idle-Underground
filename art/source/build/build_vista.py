"""Moving parts of the 5 m cavern: waterfall, foam and lake shimmer. The still scenery is node Vista in shaft.glb.
Origin is the headquarters ground, so the shaft floor is y -4."""
import kit
from cavern import *

reset(6)
W = Node("CavernWater"); W.base = Matrix.Translation((0, -4, 0))
fx, foot, lip = FALL
sheet(W, V(fx - .10, foot, -4.18), V(fx + .10, foot, -4.18), V(fx + .07, lip, -4.18), V(fx - .07, lip, -4.18), hexc("a8f4ea"), nu=2, nv=10)
sheet(W, V(fx - .20, 2.0, -4.20), V(fx - .13, 2.0, -4.20), V(fx - .10, lip, -4.20), V(fx - .15, lip, -4.20), hexc("7fd8d6"), nu=1, nv=6)
kit.bake_ao = lambda objs: None
finalize("vista")
