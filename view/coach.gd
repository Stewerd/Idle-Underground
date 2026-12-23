extends RefCounted

const Mine = preload("res://core/mine.gd")
const LINES := [
	"Welcome to the Shallow Mines. Tap the rock to fill your cart.",
	"Keep mining. Sell enough stone to hire your first miner.",
	"The lift takes ore to the refinery. Wait for this batch to finish.",
	"Sell the refined ore to collect your coins.",
	"Hire a miner to keep digging and selling while you're away.",
	"Your crew is working. Open Shafts to see your next goal.",
	"Meet the refining target and save for a permit to dig deeper."
]
const TIPS := [
	"Tap the rock to mine stone",
	"Mine enough stone for a miner",
	"Wait for the refinery",
	"Sell your refined ore",
	"Hire your first miner",
	"Open Shafts to see your next goal",
	"Refine ore and save for a permit"
]
var active := false
var step := -1
var voice := ""
var speaking := false
var requested := -1
var delay := 0.0

func begin() -> void:
	stop()
	active = true
	step = -1

func silence() -> void:
	requested = -1
	if speaking:
		DisplayServer.tts_stop()
		speaking = false

func stop() -> void:
	active = false
	silence()

func next(m: Mine, shafts: bool) -> int:
	if m.levels[0] > 0:
		return 6 if shafts else 5
	if m.coins >= m.cost(0):
		return 4
	if m.ready_value()+m.coins >= m.cost(0):
		return 3
	var potential := m.coins
	for i in m.deepest+1:
		for count in m.bins[i]:
			potential += count*m.CFG.values[i]
	if potential >= m.cost(0):
		return 2
	return 0 if m.career.manual == 0 else 1

func update(m: Mine, current_tab: int) -> void:
	if not active:
		return
	if current_tab != 0 and (current_tab != 6 or m.levels[0] == 0):
		silence()
		step = -1
		return
	var index := next(m,current_tab==6)
	if step == index:
		return
	step = index
	silence()
	if m.narration and m.sound:
		requested = step
		delay = 0.28

func tick(delta: float) -> void:
	if requested < 0:
		return
	delay -= delta
	if delay > 0:
		return
	var index := requested
	requested = -1
	if DisplayServer.get_name() == "headless" or not DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		return
	if voice.is_empty():
		var voices := DisplayServer.tts_get_voices_for_language("en")
		if voices.is_empty():
			return
		voice = voices[0]
	DisplayServer.tts_speak(LINES[index],voice,78,1.0,1.02,100+index,true)
	speaking = true

func caption() -> String:
	if step < 0:
		return ""
	return tr(TIPS[step])
