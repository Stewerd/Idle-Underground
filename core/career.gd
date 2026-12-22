extends RefCounted

# Counters track accepted production. A full bin never grants XP.
const Config = preload("res://data/career_config.gd")
const CFG: Config = preload("res://data/career.tres")
const RANKS := ["Common", "Uncommon", "Rare", "Epic"]
const STUDIES := ["Steel tips", "Twin cables", "Ore screens"]
const EFFECTS := ["tap", "lift", "mill"]
const RELICS := ["Brass tally", "Survey compass", "Foreman's seal"]
const AWARDS := ["First shift", "Clockwork", "Deep reserves"]
const DAY := 86400
const LIMIT := 4000000000000000000

var manual := 0
var xp := 0
var studies := 0
var last_day := -1
var streak := 0

func record(hand: int, auto_units: int) -> void:
	manual += clampi(hand, 0, LIMIT - manual)
	xp += clampi(auto_units, 0, LIMIT - xp)

func _rank() -> int:
	return CFG.promotion_xp.bsearch(xp, false)

func bonus(gear: int) -> int:
	if gear == 0:
		return CFG.crew_bonus[_rank()]
	var amount := 0
	for i in CFG.gear.size():
		if gear == CFG.gear[i] and _owned(i):
			amount += CFG.boost[i]
	return amount

func _owned(i: int) -> bool:
	return (studies & (1 << i)) != 0

func _open(i: int) -> bool:
	var needed := CFG.required[i]
	return needed < 0 or _owned(needed)

func research(i: int, wallet: int) -> int:
	if i < 0 or i >= STUDIES.size() or _owned(i) or not _open(i):
		return 0
	if wallet < CFG.prices[i]:
		return 0
	studies |= 1 << i
	return CFG.prices[i]

func research_rows() -> PackedStringArray:
	var rows := PackedStringArray()
	for i in STUDIES.size():
		var state := str(CFG.prices[i])
		if _owned(i):
			state = tr("Done")
		elif not _open(i):
			state = tr("Locked")
		rows.append(tr("%s   +%d %s   /   %s") % [tr(STUDIES[i]), CFG.boost[i], tr(EFFECTS[i]), state])
	return rows

func worker_text() -> String:
	var rank := _rank()
	var progress := str(xp)
	if rank < CFG.promotion_xp.size():
		progress += "/" + str(CFG.promotion_xp[rank])
	return tr("%s crew   •   %s XP") % [tr(RANKS[rank]), progress]

func museum_rows() -> PackedStringArray:
	var rows := PackedStringArray()
	for i in RELICS.size():
		var target := CFG.discoveries[i]
		if manual + xp >= target:
			rows.append(tr("Found   /   %s") % tr(RELICS[i]))
		else:
			rows.append(tr("Hidden   /   %d of %d mined") % [manual + xp, target])
	var totals := [manual, xp, manual + xp]
	for i in AWARDS.size():
		var state := tr("Earned")
		if totals[i] < CFG.trophies[i]:
			state = "%d / %d" % [totals[i], CFG.trophies[i]]
		rows.append("%s   •   %s" % [tr(AWARDS[i]), state])
	return rows

# UTC days. Never grant for a repeated or older day.
func _next(day: int) -> int:
	if day <= last_day:
		return 0
	if day == last_day + 1:
		return (streak % CFG.daily.size()) + 1
	return 1

func daily_text(now: int) -> String:
	var next := _next(now / DAY)
	if not next:
		return tr("Daily pay collected")
	return tr("Day %d   /   Claim %d coins") % [next, CFG.daily[next-1]]

func claim(now: int) -> int:
	var day := now / DAY
	var next := _next(day)
	if not next or now < 0:
		return 0
	last_day = day
	streak = next
	return CFG.daily[next-1]

func snapshot() -> Dictionary:
	return {"manual":manual, "xp":xp, "studies":studies, "last_day":last_day, "streak":streak}

func restore(d: Dictionary) -> bool:
	for key in snapshot():
		if typeof(d.get(key)) != TYPE_INT:
			return false
	if d.manual < 0 or d.manual > LIMIT or d.xp < 0 or d.xp > LIMIT:
		return false
	if d.studies < 0 or d.studies >= (1 << STUDIES.size()):
		return false
	for i in STUDIES.size():
		var need := CFG.required[i]
		if need >= 0 and (d.studies & (1 << i)) and not (d.studies & (1 << need)):
			return false
	if d.last_day < -1 or d.last_day > LIMIT / DAY or d.streak < 0 or d.streak > CFG.daily.size():
		return false
	if (d.last_day == -1) != (d.streak == 0):
		return false
	manual = d.manual
	xp = d.xp
	studies = d.studies
	last_day = d.last_day
	streak = d.streak
	return true
