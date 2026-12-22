extends RefCounted

const Mine = preload("res://core/mine.gd")
var path: String
var generation := 0

func _init(slot: String = "mine") -> void:
	path = ProjectSettings.globalize_path("user://" + slot)

func read_file(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var f := FileAccess.open(file,FileAccess.READ)
	if f == null or f.get_length() > 65536 or f.get_length() < 36:
		return {}
	var digest := f.get_buffer(32)
	var data := f.get_buffer(f.get_length()-32)
	if digest != checksum(data):
		return {}
	var record: Variant = bytes_to_var(data)
	if typeof(record) != TYPE_DICTIONARY or typeof(record.get("seq")) != TYPE_INT:
		return {}
	return record

func checksum(data: PackedByteArray) -> PackedByteArray:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(data)
	return ctx.finish()

func recover(m: Mine) -> bool:
	for i in 2:
		var d := read_file(path + str(i))
		if not d.is_empty() and d.seq > generation and m.restore(d):
			generation = d.seq
	return generation > 0

func write(m: Mine, now: int) -> bool:
	var d := m.snapshot()
	d.stamp = maxi(now,m.stamp)
	d.seq = generation+1
	var data := var_to_bytes(d)
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp,FileAccess.WRITE)
	if not f:
		return false
	f.store_buffer(checksum(data))
	f.store_buffer(data)
	f.flush()
	f.close()
	if read_file(tmp) != d:
		return false
	var dest := path + str(d.seq % 2)
	if FileAccess.file_exists(dest) and DirAccess.remove_absolute(dest) != OK:
		return false
	if DirAccess.rename_absolute(tmp,dest) != OK:
		return false
	generation = d.seq
	m.stamp = d.stamp
	return true
