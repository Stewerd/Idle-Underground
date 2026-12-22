extends SceneTree

const Wallet = preload("res://core/wallet.gd")
const MAX_INT := 9223372036854775807

func _initialize() -> void:
	var wallet := Wallet.new()
	assert(wallet.snapshot() == "0" and wallet.spend(0))
	assert(not wallet.spend(1) and not wallet.spend(-1))
	wallet.add(-1)
	assert(wallet.balance() == 0)
	wallet.add(MAX_INT)
	wallet.add(MAX_INT)
	assert(wallet.snapshot() == "18446744073709551614")
	assert(wallet.display() == "18.4Qi" and wallet.balance() == Wallet.CAP)
	assert(wallet.spend(MAX_INT))
	assert(wallet.spend(1) and not wallet.spend(MAX_INT))
	assert(wallet.spend(MAX_INT - 1) and wallet.snapshot() == "0")
	assert(wallet.restore("7999999999999999999"))
	assert(wallet.balance() == Wallet.CAP - 1)
	wallet.add(1)
	assert(wallet.balance() == Wallet.CAP and wallet.spend(Wallet.CAP))
	assert(wallet.restore("9".repeat(99)))
	wallet.add(1)
	assert(wallet.snapshot() == "1" + "0".repeat(99) and wallet.display() == "1e99")
	assert(wallet.spend(1) and wallet.snapshot() == "9".repeat(99))
	for bad in ["", "00", "-1", "+1", " 1", "1e99", "0.1", "9a"]:
		assert(not wallet.restore(bad) and wallet.snapshot() == "9".repeat(99))
	assert(wallet.restore("1234567") and wallet.display() == "1.23M")
	assert(wallet.restore("123456") and wallet.display() == "123K")
	assert(wallet.restore("10000") and wallet.display() == "10K")
	print("PASS wallet suite")
	quit()
