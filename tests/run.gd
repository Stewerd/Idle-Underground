extends SceneTree

const Mine = preload("res://core/mine.gd")
const Save = preload("res://core/save.gd")
var failed := false

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true

func _initialize() -> void:
	var m := Mine.new()
	check(not m.buy(0) and m.coins == 0,"free hire")
	for i in 10:
		m.strike()
	m.advance(2)
	check(m.stock[3] == 0,"premature refining")
	m.advance(10)
	check(m.sell() == 20 and m.sell() == 0,"sale")
	check(m.buy(0),"hire")
	m.advance(18)
	check(m.coins == 30 and m.buy(1) and m.strike() == 2,"automation and pick")
	var key := "qa_" + str(Time.get_ticks_usec())
	var store := Save.new(key)
	check(store.write(m,100),"save")
	var copy := Mine.new()
	check(Save.new(key).recover(copy) and copy.snapshot() == m.snapshot(),"round trip")
	check(copy.resume(90) == 0 and copy.stamp == 100,"clock rollback")
	m.advance(28800)
	copy.resume(1000000)
	check(m.coins == copy.coins and m.stock == copy.stock,"offline cap")
	check(store.write(copy,1000000),"second save")
	var bad := FileAccess.open(store.path+"0",FileAccess.WRITE)
	bad.store_string("broken")
	bad.close()
	var restored := Mine.new()
	check(Save.new(key).recover(restored) and restored.stamp == 100,"fallback")
	for i in 2:
		DirAccess.remove_absolute(store.path+str(i))
	if not failed:
		print("PASS mine suite")
	quit(int(failed))
