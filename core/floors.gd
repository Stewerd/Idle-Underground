extends RefCounted

const Tuning = preload("res://data/tuning.gd")
const CFG: Tuning = preload("res://data/mine.tres")
const TRACKS := 6
const SPECIAL := 5
const CELLS := 9
var ranks := PackedInt32Array()
var delivered := PackedInt32Array()
var claimed := PackedInt32Array()
var charge := PackedInt32Array()
var dug := PackedInt32Array()
var rounds := PackedInt32Array()
var collected := PackedInt32Array()

func _init() -> void:
	ranks.resize(CFG.depths.size()*TRACKS)
	for key in ["delivered","claimed","charge","dug","rounds","collected"]:
		var empty := PackedInt32Array()
		empty.resize(CFG.depths.size())
		set(key,empty)

func level(z: int, track: int) -> int:
	return ranks[z*TRACKS+track]

func price(z: int, track: int) -> int:
	return (CFG.floor_cost[z]*CFG.track_prices[track]) << level(z,track)

func bonus(z: int, track: int) -> int:
	var amount := level(z,track)*CFG.track_steps[track]
	if CFG.specialty_stat[z] == track:
		amount += level(z,SPECIAL)*CFG.track_steps[SPECIAL]
	return amount

func record(z: int, amount: int) -> void:
	var index := claimed[z]
	if index < CFG.orders.size():
		delivered[z] = mini(CFG.orders[index],delivered[z]+amount)
	if not collected[z]:
		charge[z] = mini(CFG.survey_cost,charge[z]+amount)

func contract_ready(z: int) -> bool:
	return claimed[z]<CFG.orders.size() and delivered[z]>=CFG.orders[claimed[z]]

func target(z: int) -> int:
	return posmod(hash("%d/%d/ore" % [z,rounds[z]]),CELLS)

func distance(z: int, cell: int) -> int:
	var goal := target(z)
	return absi(goal%3-cell%3)+absi(floori(goal/3.0)-floori(cell/3.0))

func attempts(z: int) -> int:
	var count := 0
	for i in CELLS:
		count += (dug[z] >> i)&1
	return count

func survey_ready(z: int) -> bool:
	return not collected[z] and charge[z] >= CFG.survey_cost

func snapshot() -> Dictionary:
	return {"ranks":ranks.duplicate(),"delivered":delivered.duplicate(),"claimed":claimed.duplicate(),
		"charge":charge.duplicate(),"dug":dug.duplicate(),"rounds":rounds.duplicate(),"collected":collected.duplicate()}

func restore(data: Dictionary, deepest: int) -> bool:
	for key in snapshot():
		if typeof(data.get(key)) != TYPE_PACKED_INT32_ARRAY or data[key].size() != get(key).size():
			return false
		for i in data[key].size():
			var n: int = data[key][i]
			var z: int = floori(i/float(TRACKS)) if key=="ranks" else i
			if n<0 or (z>deepest and n!=0):
				return false
			if key=="ranks" and n>CFG.track_caps[i%TRACKS]:
				return false
		set(key,data[key].duplicate())
	for z in deepest+1:
		if claimed[z]>CFG.orders.size() or collected[z]>1 or charge[z]>CFG.survey_cost or dug[z]>=(1<<CELLS) or rounds[z]>10000000:
			return false
		var cap := CFG.orders[claimed[z]] if claimed[z]<CFG.orders.size() else 0
		if delivered[z]>cap or attempts(z)>=CFG.survey_tries or (dug[z] and not survey_ready(z)) or (dug[z] & (1<<target(z))):
			return false
	return true
