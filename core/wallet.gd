extends RefCounted

# Unsigned, little-endian base 10^9 limbs. Only individual transaction
# amounts must fit int64. Display and persistence never convert to float.
const BASE := 1000000000
const CAP := 8000000000000000000
const UNITS := ["", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc"]
var _digits := PackedInt32Array([0])

func add(amount: int) -> void:
	var i := 0
	while amount > 0:
		if i == _digits.size():
			_digits.append(0)
		var total := _digits[i] + amount % BASE
		_digits[i] = total % BASE
		amount = amount / BASE + total / BASE
		i += 1

func spend(amount: int) -> bool:
	if amount < 0:
		return false
	# Any four-limb number exceeds the largest signed int64. For three
	# or fewer limbs, compare by canonical decimal length and lexical order.
	if amount > CAP:
		var cost := str(amount)
		var available := snapshot()
		if available.length() < cost.length() or (available.length() == cost.length() and available < cost):
			return false
	elif amount > balance():
		return false
	var i := 0
	while amount > 0:
		var diff := _digits[i] - amount % BASE
		amount /= BASE
		if diff < 0:
			diff += BASE
			amount += 1
		_digits[i] = diff
		i += 1
	while _digits.size() > 1 and _digits[-1] == 0:
		_digits.resize(_digits.size() - 1)
	return true

func balance() -> int:
	if _digits.size() > 3 or (_digits.size() == 3 and _digits[2] >= 8):
		return CAP
	var result := 0
	for i in range(_digits.size()-1, -1, -1):
		result = result * BASE + _digits[i]
	return result

func display() -> String:
	var raw := snapshot()
	var group := (raw.length() - 1) / 3
	if group == 0:
		return raw
	var offset := raw.length() - group * 3
	var suffix := "e%d" % (group * 3)
	if group < UNITS.size():
		suffix = UNITS[group]
	var fraction := raw.substr(offset, 3 - offset).rstrip("0")
	return raw.left(offset) + ("" if fraction.is_empty() else "." + fraction) + suffix

func snapshot() -> String:
	var result := str(_digits[-1])
	for i in range(_digits.size()-2, -1, -1):
		result += "%09d" % _digits[i]
	return result

func restore(s: String) -> bool:
	if s.is_empty() or (s.length() > 1 and s.begins_with("0")):
		return false
	for i in s.length():
		var code := s.unicode_at(i)
		if code < 48 or code > 57:
			return false
	var parsed := PackedInt32Array()
	for end in range(s.length(), 0, -9):
		var start := maxi(0, end - 9)
		parsed.append(s.substr(start, end - start).to_int())
	_digits = parsed
	return true
