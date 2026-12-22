extends SceneTree
const Mine = preload("res://core/mine.gd")
var failed := false

func verify(ok: bool, msg: String) -> void:
	if not ok:
		failed = true
		push_error(msg)

func _initialize() -> void:
	var m := Mine.new()
	var old := {"v":1,"levels":m.levels,"stock":m.stock,"coins":19,"stamp":100,"sound":false,"haptic":true}
	var migrated := Mine.new()
	verify(migrated.restore(old) and migrated.coins == 19 and migrated.zone == 0,"schema migration")
	verify(not m.excavate() and not m.travel(1),"locked")
	for i in 10:
		m.strike()
	m.advance(12)
	m.sell()
	verify(m.buy(0),"hire")
	var seconds := 12
	for i in 8:
		verify(m.zone == i,"zone")
		var target: int = m.CFG.permits[i+1] if i<7 else 0
		while m.coins < target or m.refined[i] < m.CFG.quota[i]:
			m.advance(10)
			seconds += 10
			if seconds > 20000:
				push_error("stalled")
				quit(1)
				return
		print(m.CFG.locations[i]," reached goal at ",seconds," s")
		if i<7:
			verify(m.excavate(),"permit")
			verify(m.bins[i+1][0] == 0,"ore transmutation")
			var copy := Mine.new()
			verify(copy.restore(m.snapshot()) and copy.snapshot() == m.snapshot(),"restore")
	verify(not m.excavate() and not m.travel(8),"seal")
	verify(m.travel(0),"return to tunnel")
	var d := m.snapshot()
	d.zone = 9
	verify(not m.restore(d),"reject invalid zone")
	if not failed:
		print("PASS depth suite")
	quit(int(failed))
