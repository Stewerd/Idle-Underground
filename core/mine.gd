extends RefCounted

signal changed
var career := preload("res://core/career.gd").new()
const Tuning = preload("res://data/tuning.gd")
const CFG: Tuning = preload("res://data/mine.tres")
enum Gear { CREW, PICK, CART, LIFT, MILL }
var levels := PackedInt32Array([0,0,0,0,0])
var wallet := preload("res://core/wallet.gd").new()
var zone := 0
var deepest := 0
var bins: Array = []
var refined := PackedInt64Array()
var stock: PackedInt64Array:
	get:
		return bins[zone]
var coins: int:
	get:
		return wallet.balance()

func _init() -> void:
	for i in CFG.depths.size():
		bins.append(PackedInt64Array([0,0,0,0]))
		refined.append(0)

func travel(index: int) -> bool:
	if index < 0 or index > deepest:
		return false
	zone = index
	changed.emit()
	return true

func excavate() -> bool:
	if deepest+1 >= bins.size() or refined[deepest] < CFG.quota[deepest]:
		return false
	if not wallet.spend(CFG.permits[deepest+1]):
		return false
	deepest += 1
	return travel(deepest)

var stamp: int = 0
var haptic := true
var sound := true
var style := 0
var owned := 1
var narration := false
var coached := false
var seal_seen := false

func equip(index: int) -> bool:
	if index < 0 or index >= CFG.style_prices.size():
		return false
	var bit := 1 << index
	if not (owned & bit):
		if not wallet.spend(CFG.style_prices[index]):
			return false
		owned |= bit
	style = index
	changed.emit()
	return true

func rate(i: int) -> int:
	return CFG.rates[i] * (levels[i] + int(i != Gear.CREW)) + career.bonus(i)

func cost(i: int) -> int:
	return CFG.prices[i] << levels[i]

func buy(i: int) -> bool:
	if i < 0 or i >= levels.size() or levels[i] >= CFG.max_level or coins < cost(i):
		return false
	wallet.spend(cost(i))
	levels[i] += 1
	changed.emit()
	return true

func strike() -> int:
	var amount := mini(rate(Gear.PICK), CFG.storage - stock[0])
	bins[zone][0] += amount
	career.record(amount,0)
	changed.emit()
	return amount

func sell() -> int:
	var value := _cash()
	changed.emit()
	return value

func ready_value() -> int:
	var value := 0
	for j in deepest+1:
		value += bins[j][3] * CFG.values[j]
	return value

func _cash() -> int:
	var value := ready_value()
	if value:
		wallet.add(value)
		for j in deepest+1:
			bins[j][3] = 0
	return value

func advance(seconds: int) -> int:
	var income := 0
	var limits := [rate(Gear.CART),rate(Gear.LIFT),rate(Gear.MILL)]
	for tick in range(seconds):
		# Shared machinery drains inactive seams before the staffed face.
		for i in range(2,-1,-1):
			var capacity: int = limits[i]
			for offset in range(1,deepest+2):
				var j := (zone+offset) % (deepest+1)
				if bins[j][i] == 0:
					continue
				var moved := mini(bins[j][i],mini(capacity, CFG.storage-bins[j][i+1]))
				bins[j][i] -= moved
				bins[j][i+1] += moved
				if i == 2:
					refined[j] = mini(CFG.quota[j],refined[j]+moved)
				capacity -= moved
				if capacity == 0:
					break
		if levels[Gear.CREW]:
			income += _cash()
			var mined := mini(CFG.storage-stock[0],rate(Gear.CREW))
			career.record(0,mined)
			bins[zone][0] += mined
	changed.emit()
	return income

func resume(now: int) -> int:
	var earned := 0
	if stamp > 0:
		earned = advance(clampi(now - stamp, 0, CFG.offline_limit))
	stamp = maxi(stamp,now)
	return earned

func snapshot() -> Dictionary:
	return {"v":4, "seal_seen":seal_seen, "style":style, "owned":owned, "narration":narration, "coached":coached, "career":career.snapshot(), "levels":levels, "bins":bins.duplicate(true), "wallet":wallet.snapshot(), "stamp":stamp, "sound":sound, "haptic":haptic, "zone":zone, "deepest":deepest, "refined":refined}

func restore(d: Dictionary) -> bool:
	if d.get("v") == 1:
		d = d.duplicate(true)
		d.v = 2
		d.career = preload("res://core/career.gd").new().snapshot()
	if d.get("v") == 2:
		if typeof(d.get("coins")) != TYPE_INT or typeof(d.get("stock")) != TYPE_PACKED_INT64_ARRAY:
			return false
		d = d.duplicate(true)
		d.v = 3
		d.zone = 0
		d.deepest = 0
		d.wallet = str(d.coins)
		d.bins = bins.duplicate(true)
		d.bins[0] = d.stock
		d.refined = refined.duplicate()
	if d.get("v") == 3:
		d = d.duplicate(true)
		d.v = 4
		d.style = 0
		d.owned = 1
		d.narration = false
		d.coached = true
	if not d.has("seal_seen"):
		d = d.duplicate(true)
		d.seal_seen = false
	var template := snapshot()
	for key in template:
		if typeof(d.get(key)) != typeof(template[key]):
			return false
	if d.v != 4 or d.levels.size() != levels.size() or d.bins.size() != bins.size() or d.refined.size() != bins.size():
		return false
	if d.zone < 0 or d.zone > d.deepest or d.deepest >= bins.size() or d.stamp < 0:
		return false
	for n in d.levels:
		if n < 0 or n > CFG.max_level:
			return false
	for i in bins.size():
		if typeof(d.bins[i]) != TYPE_PACKED_INT64_ARRAY or d.bins[i].size() != 4:
			return false
		if d.refined[i] < 0 or d.refined[i] > CFG.quota[i]:
			return false
		for n in d.bins[i]:
			if n < 0 or n > CFG.storage or (i > d.deepest and n != 0):
				return false
	if d.style < 0 or d.style >= CFG.style_prices.size() or d.owned < 1 or d.owned >= (1 << CFG.style_prices.size()):
		return false
	if not (d.owned & 1) or not (d.owned & (1 << d.style)):
		return false
	var candidate := preload("res://core/wallet.gd").new()
	if not candidate.restore(d.wallet) or not career.restore(d.career):
		return false
	wallet = candidate
	levels = d.levels.duplicate()
	bins = d.bins.duplicate(true)
	refined = d.refined.duplicate()
	zone = d.zone
	deepest = d.deepest
	stamp = d.stamp
	sound = d.sound
	style = d.style
	owned = d.owned
	narration = d.narration
	coached = d.coached
	seal_seen = d.seal_seen
	haptic = d.haptic
	return true
