extends Node
## Short mono cues are synthesized once. A fixed pool avoids per-tap allocations.

const RATE := 22050
const VOICES := 5
const PULSE_MS := {"tap": 8, "mine": 14, "sell": 18, "buy": 23, "denied": 29, "discovery": 38}
const PICK_PITCH := [1.0, 1.045, 0.97, 1.022, 0.99]

var _bank: Dictionary[String, AudioStreamWAV] = {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _strike := 0
var _last_pulse := -100

func _ready() -> void:
	for i in VOICES:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	# Each note specifies onset in seconds, pitch, duration and gain.
	_bank["tap"] = _render([Vector4(0, 730, 0.055, 0.38)])
	_bank["mine"] = _render([
		Vector4(0, 154, 0.11, 0.5), Vector4(0, 1283, 0.14, 0.29),
		Vector4(0.023, 1862, 0.08, 0.12)], true)
	_bank["sell"] = _render([Vector4(0, 988, 0.14, 0.42), Vector4(0.053, 1480, 0.19, 0.4)])
	_bank["buy"] = _render([Vector4(0, 392, 0.18, 0.47), Vector4(0.055, 587, 0.19, 0.46),
		Vector4(0.11, 784, 0.23, 0.43)])
	_bank["denied"] = _render([Vector4(0, 233, 0.1, 0.43), Vector4(0.08, 175, 0.14, 0.4)])
	_bank["discovery"] = _render([Vector4(0, 523, 0.32, 0.41), Vector4(0.08, 659, 0.34, 0.39),
		Vector4(0.16, 784, 0.38, 0.38), Vector4(0.24, 1175, 0.5, 0.35)])

func play(event: String, sound: bool, haptic: bool) -> void:
	if not _bank.has(event):
		return
	var now := Time.get_ticks_msec()
	if haptic and OS.has_feature("mobile") and now - _last_pulse >= 75:
		Input.vibrate_handheld(PULSE_MS[event])
		_last_pulse = now
	if not sound:
		for active in _voices:
			active.stop()
		return
	var voice := _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stop()
	voice.stream = _bank[event]
	voice.pitch_scale = 1.0
	if event == "mine":
		voice.pitch_scale = PICK_PITCH[_strike]
		_strike = (_strike + 1) % PICK_PITCH.size()
	voice.play()

func _render(notes: Array[Vector4], impact := false) -> AudioStreamWAV:
	var mix := PackedFloat32Array()
	for note in notes:
		var start := int(note.x * RATE)
		var length := int(note.z * RATE)
		mix.resize(maxi(mix.size(), start + length))
		for i in length:
			var t := float(i) / RATE
			var phase := TAU * note.y * t
			var envelope := minf(t * 900, 1.0) * pow(1.0 - t / note.z, 3)
			mix[start + i] += note.w * envelope * (sin(phase) + 0.21 * sin(phase * 2.013))
	if impact:
		var noise := RandomNumberGenerator.new()
		noise.seed = 753
		for i in 600:
			mix[i] += noise.randf_range(-0.25, 0.25) * pow(1.0 - i / 600.0, 2)
	var pcm := PackedByteArray()
	pcm.resize(mix.size() * 2)
	for i in mix.size():
		pcm.encode_s16(i * 2, int(clampf(mix[i], -1.0, 1.0) * 13000))
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = RATE
	clip.data = pcm
	return clip
