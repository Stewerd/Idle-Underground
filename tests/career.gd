extends SceneTree

const Career = preload("res://core/career.gd")

func _initialize() -> void:
	var c := Career.new()
	assert(c.research_rows().size() == 3 and c.museum_rows().size() == 6)
	assert(c.bonus(0) == 0 and c.research(2, 500) == 0)
	assert(c.research(0, 49) == 0 and c.research(0, 50) == 50)
	assert(c.research(0, 100) == 0 and c.bonus(1) == 1)
	assert(c.research(2, 150) == 150 and c.bonus(4) == 2)
	c.record(25, 99)
	assert(c.bonus(0) == 0 and "Brass tally" in c.museum_rows()[0])
	c.record(0, 1)
	assert(c.bonus(0) == 1 and "Uncommon" in c.worker_text())
	assert(c.claim(86400) == 5 and c.claim(86401) == 0 and c.claim(0) == 0)
	assert(c.claim(172800) == 10 and c.claim(345600) == 5)
	var copy := Career.new()
	assert(copy.restore(c.snapshot()) and copy.snapshot() == c.snapshot())
	assert(copy.claim(345601) == 0)
	var invalid := c.snapshot()
	invalid.studies = 4
	assert(not copy.restore(invalid) and copy.snapshot() == c.snapshot())
	print("PASS career suite")
	quit()
