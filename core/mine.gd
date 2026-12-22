extends RefCounted

signal changed
var career := preload("res://core/career.gd").new()
const Tuning = preload("res://data/tuning.gd")
const CFG: Tuning = preload("res://data/mine.tres")
enum Gear { CREW, PICK, CART, LIFT, MILL }
var levels := PackedInt32Array([0,0,0,0,0])
var stock := PackedInt64Array([0,0,0,0])
var coins: int = 0
var stamp: int = 0
var haptic := true
var sound := true

func rate(i: int) -> int:
	return CFG.rates[i] * (levels[i] + int(i != Gear.CREW)) + career.bonus(i)

func cost(i: int) -> int:
	return CFG.prices[i] << levels[i]

func buy(i: int) -> bool:
	if i < 0 or i >= levels.size() or levels[i] >= CFG.max_level or coins < cost(i):
		return false
	coins -= cost(i)
	levels[i] += 1
	changed.emit()
	return true

func strike() -> int:
	var amount := mini(rate(Gear.PICK), CFG.storage - stock[0])
	stock[0] += amount
	career.record(amount,0)
	changed.emit()
	return amount

func sell() -> int:
	var value := _cash()
	changed.emit()
	return value

func _cash() -> int:
	var value := stock[3] * CFG.sale
	coins += value
	stock[3] = 0
	return value

func advance(seconds: int) -> void:
	for tick in range(seconds):
		# Drain downstream first. Each unit crosses one boundary per second.
		for i in range(2,-1,-1):
			var amount := mini(stock[i], mini(rate(i + Gear.CART), CFG.storage - stock[i+1]))
			stock[i] -= amount
			stock[i+1] += amount
		if levels[Gear.CREW]:
			_cash()
			var mined := mini(CFG.storage-stock[0],rate(Gear.CREW))
			career.record(0,mined)
			stock[0] += mined
	changed.emit()

func resume(now: int) -> int:
	var before := coins
	if stamp > 0:
		advance(clampi(now - stamp, 0, CFG.offline_limit))
	stamp = maxi(stamp,now)
	return coins - before

func snapshot() -> Dictionary:
	return {"v":2, "career":career.snapshot(), "levels":levels, "stock":stock, "coins":coins, "stamp":stamp, "sound":sound, "haptic":haptic}

func restore(d: Dictionary) -> bool:
	if d.get("v") == 1:
		d = d.duplicate(true)
		d.v = 2
		d.career = preload("res://core/career.gd").new().snapshot()
	var template := snapshot()
	for key in template:
		if typeof(d.get(key)) != typeof(template[key]):
			return false
	if d.v != 2 or d.levels.size() != levels.size() or d.stock.size() != stock.size():
		return false
	if d.coins < 0 or d.coins > 8000000000000000000 or d.stamp < 0:
		return false
	for n in d.levels:
		if n < 0 or n > CFG.max_level:
			return false
	for n in d.stock:
		if n < 0 or n > CFG.storage:
			return false
	if not career.restore(d.career):
		return false
	levels = d.levels.duplicate()
	stock = d.stock.duplicate()
	coins = d.coins
	stamp = d.stamp
	sound = d.sound
	haptic = d.haptic
	return true
