"""Mine cage. Deck top is y = 0; structure hangs 0.1 m below it. Guide rails run at x = +-0.62, z = -0.86.

The canopy covers the rear half, so a 1.6 m miner stands at z >= 0.25. The tunnel side (+X) is clear from
z = -0.48 to 0.70 and up to y = 1.10, so a loaded cart rolls straight in along the deck rails.
"""
from props import *

reset(31)
PV = (0, 1.24, -.28)
G = Node("Cage", PV); SH = Node("Sheave", (0, 1.278, -.28), G); LN = Node("CageLantern", (-.575, .80, .615), G)
RL = [Node("GuideRollerL", (-.62, .98, -.632), G), Node("GuideRollerR", (.62, .98, -.632), G),
      Node("GuideRollerLowL", (-.62, .16, -.632), G), Node("GuideRollerLowR", (.62, .16, -.632), G)]

# --- Deck ------------------------------------------------------------------------------
for i in range(6): G.box((1.34, .042, .212), (0, -.021, -.52 + i * .218), strip="planks" if i % 2 else "beam", tint=("timber_old", "ochre", "timber_old", "ochre_dark", "ochre", "timber_old")[i], bevel=.008)
for z in (-.625, .66): G.box((1.44, .1, .07), (0, -.05, z), "Iron", "plain", "mint", bevel=.014)
for x in (-.69, .69): G.box((.06, .1, 1.22), (x, -.05, .02), "Iron", "plain", "mint_dark", bevel=.012, axis=2)
for x in (-.64, 0, .64): G.cyl(.02, .02, (x, -.05, .70 - .008), n=6, tint="brass", r=(90, 0, 0))
for s in (-1, 1):                                                  # deck rails continue the 0.62 m track at the same height
    G.box((1.34, .084, .044), (0, .042, s * .312), tint="ochre_dark", bevel=0)
    G.box((1.34, .02, .06), (0, .094, s * .31), "Iron", "steel", "steel", bevel=.005)

# --- Frame ------------------------------------------------------------------------------
def post(x, z):
    G.box((.075, 1.12, .075), (x, .56, z), "Iron", "plain", "mint", bevel=.014, axis=1)
    G.box((.105, .07, .105), (x, .05, z), "Iron", "steel", "iron_dark", bevel=.012)
    G.box((.10, .05, .10), (x, 1.05, z), "Iron", "steel", "iron_dark", bevel=.012)
for x in (-.685, .685):
    post(x, -.60); G.box((.06, .045, .76), (x, 1.127, -.25), "Iron", "plain", "mint_dark", bevel=.012, axis=2)
post(-.685, .10)
G.beam((-.675, .94, .10), (-.575, 1.12, .10), .04, mat="Iron", strip="plain", tint="mint_dark", bevel=.008)
G.beam((.685, .78, -.575), (.685, 1.12, -.43), .045, mat="Iron", strip="plain", tint="mint_dark", bevel=.008)   # cantilever: keeps the tunnel side open
# closed side: low guard rail and a lantern crook on the front post
G.box((.06, .44, .06), (-.685, .22, .62), "Iron", "plain", "mint", bevel=.012, axis=1)
G.box((.07, .05, .58), (-.685, .445, .36), tint="ochre", bevel=.012, axis=2)
G.rod((-.685, .46, .62), (-.685, .83, .62), .015, 6, tint="iron"); G.rod((-.692, .825, .62), (-.565, .825, .615), .012, 6, tint="iron")
# open side: a kerb block only
G.box((.07, .13, .07), (.685, .06, .62), "Iron", "plain", "mint", bevel=.014); G.cyl(.032, .045, (.685, .145, .62), n=6, tint="brass", r2=.02)

# --- Rear lattice and plank kick panel -----------------------------------------------------
for y in (.33, 1.09): G.box((1.32, .055, .04), (0, y, -.61), "Iron", "plain", "mint_dark", bevel=.01)
for i in range(4):
    x = -.4875 + i * .325
    G.beam((x - .16, .35, -.622), (x + .16, 1.08, -.622), .026, .012, mat="Iron", strip="steel", tint="iron", bevel=0)
    G.beam((x + .16, .35, -.606), (x - .16, 1.08, -.606), .026, .012, mat="Iron", strip="steel", tint="iron", bevel=0)
    G.cyl(.02, .02, (x, .715, -.595), n=6, tint="brass", r=(90, 0, 0))
for i in range(4): G.box((.318, .27, .035), (-.489 + i * .326, .165, -.605), strip="beam", tint=("ochre_dark", "timber_old", "ochre", "ochre_dark")[i], bevel=.01, axis=1)

# --- Folding gate, stowed tight against the rear post on the tunnel side; planked closed side ---
for i in range(4): G.box((.018, .84, .012), (.70, .47, -.535 + i * .024), "Iron", "steel", "copper" if i % 2 else "iron_dark", bevel=0, axis=1)
for y in (.14, .38, .62): G.beam((.713, y, -.54), (.713, y + .17, -.46), .02, .008, mat="Iron", strip="steel", tint="brass", bevel=0)

for y in (.14, .34, .54): G.box((.03, .17, .62), (-.69, y, -.25), strip="beam", tint=("ochre_dark", "timber_old", "ochre")[int(y * 5)], bevel=.008, axis=2)

# --- Arched copper canopy: angled plates with standing seams ----------------------------------
N = 6
def arch(i): x = -.735 + 1.47 * i / N; return x, 1.137 + .083 * (1 - (x / .735) ** 2)
for i in range(N):
    (xa, ya), (xb, yb) = arch(i), arch(i + 1); L = math.hypot(xb - xa, yb - ya)
    G.box((L + .006, .024, .82), ((xa + xb) / 2, (ya + yb) / 2 + .012, -.27), "Iron", "plate", "copper" if i % 2 else "copper_dark", r=(0, 0, math.degrees(math.atan2(yb - ya, xb - xa))), bevel=.004, axis=2, jitter=.05)
for i in range(1, N):
    x, y = arch(i); G.box((.026, .035, .83), (x, y + .032, -.27), "Iron", "steel", "copper_dark", bevel=0, axis=2)
rim = [arch(i) for i in range(N + 1)]
G.extrude([(x, y + .035) for x, y in rim] + [(x * .985, y - .035) for x, y in rim[::-1]], .035, (0, 0, .15), "Iron", "plain", "mint", bevel=.008, label="rim", sharp=40)
# crest: brass shield with a raised pick, the settlement's mark
G.extrude([(0, 1.12), (.10, 1.165), (.10, 1.275), (-.10, 1.275), (-.10, 1.165)], .03, (0, 0, .172), "Iron", "plain", "brass", bevel=.01)
G.box((.017, .105, .012), (0, 1.20, .192), "Iron", "plain", "leather_dark", bevel=0)
G.extrude([(-.08, 1.213), (-.03, 1.242), (.03, 1.242), (.08, 1.213), (.03, 1.262), (-.03, 1.262)], .014, (0, 0, .195), "Iron", "plain", "iron_dark")

# --- Crosshead, sheave yoke and tie rods ---------------------------------------------------------
G.box((.92, .06, .09), (0, 1.252, -.28), "Iron", "plain", "mint", bevel=.014)
for s in (-1, 1):
    G.rod((s * .44, 1.25, -.28), (s * .67, 1.165, -.28), .022, 6, tint="iron")
    G.box((.05, .10, .11), (s * .43, 1.252, -.28), "Iron", "steel", "iron_dark", bevel=.01)
    G.box((.09, .14, .02), (0, 1.285, -.28 + s * .062), "Iron", "plain", "mint_dark", bevel=.008, taper=(.6, 1))
c = (0, 1.278, -.28)
SH.lathe([(.078, -.03), (.104, -.03), (.104, -.02), (.086, -.006), (.086, .006), (.104, .02), (.104, .03), (.078, .03), (.078, -.03)], c, 16, "Iron", "steel", "copper", r=(90, 0, 0), caps=False)
SH.cyl(.026, .17, c, n=8, tint="brass", r=(90, 0, 0))
for a in (0, 60, 120): SH.box((.17, .024, .03), c, "Iron", "steel", "iron_dark", r=(0, 0, a), bevel=0)

# --- Guide rollers facing the shaft rails, still 0.13 m clear of them ---------------------------------
for n in RL:
    p = n.pivot; n.cyl(.05, .075, p, n=10, tint="copper", r=(0, 0, 90), bevel=.012); n.cyl(.02, .13, p, n=6, tint="iron_dark", r=(0, 0, 90))
    n.box((.08, .012, .102), p, "Iron", "steel", "brass", bevel=0)      # key makes the spin readable
    for s in (-1, 1): G.box((.014, .07, .075), (p.x + s * .052, p.y, -.612), "Iron", "plain", "mint_dark", bevel=0)

lantern(LN, (-.575, .655, .615), .85, .02)
Marker("Lamp", (-.575, .655, .615), LN); Marker("Load", (0, 0, .02), G); Marker("Cable", (0, 1.38, -.28), G)

TAU = 2 * math.pi
def anim(o):
    key_loop(o["Cage"], "Idle", 90, lambda t: dict(rot=(0, 0, .12 * math.sin(TAU * t))))
    key_loop(o["CageLantern"], "Idle", 90, lambda t: dict(rot=(1.2 * math.cos(TAU * t), 0, 2.5 * math.sin(TAU * t))))
    key_loop(o["Cage"], "Travel", 60, lambda t: dict(loc=(0, .004 * math.sin(TAU * 4 * t), 0), rot=(0, 0, .55 * math.sin(TAU * t) + .12 * math.sin(TAU * 3 * t))))
    key_loop(o["CageLantern"], "Travel", 60, lambda t: dict(rot=(3 * math.sin(TAU * 2 * t), 0, 8 * math.sin(TAU * t - .9))))
    for n in ["Sheave"] + [r.name for r in RL]:
        ax = 2 if n == "Sheave" else 0
        key_loop(o[n], "Idle", 90, lambda t: dict(rot=(0, 0, 0)))
        key_loop(o[n], "Travel", 60, lambda t: dict(rot=tuple(-360 * t * (2 if ax == 2 else 4) if i == ax else 0 for i in range(3))))


finalize("lift", anim)
