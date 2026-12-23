extends RefCounted
const Mine = preload("res://core/mine.gd")
const Tile = preload("res://view/tile.gd")
var ui: Control
var m: Mine
var selected := 0
var rows: Array[Tile] = []
var cells: Array[Tile] = []

func setup(parent: Control) -> void:
	ui = parent
	m = parent.m

func reset() -> void:
	rows.clear()
	cells.clear()

func roster() -> void:
	for i in m.levels[0]+m.floors.level(m.zone,0):
		var b: Tile = ui.tile("entry","crew",watch.bind(i),ui.body)
		b.custom_minimum_size.y = 58 if ui.wide else 48
		b.compact = not ui.wide
		rows.append(b)

func watch(index: int) -> void:
	selected = index
	refresh_roster()

func refresh_roster() -> void:
	var count := m.levels[0]+m.floors.level(m.zone,0)
	if count != rows.size():
		for b in rows:
			ui.body.remove_child(b)
			b.queue_free()
		rows.clear()
		roster()
	selected = clampi(selected,0,maxi(0,count-1))
	for i in count:
		var local := i >= m.levels[0]
		var id: int = 100+10*m.zone+i-m.levels[0] if local else i
		var job: int = ui.world.workshop.role(id)
		if i==selected:
			ui.world.watching = id
		var note := tr(ui.world.workshop.TASKS[job])+("  •  %d m"%m.CFG.depths[m.zone] if local else tr("  •  Mobile"))
		rows[i].info("%d. %s"%[i+1,tr(ui.world.workshop.ROLES[job])],note,tr("Watching") if i==selected else tr("Watch"),i==selected)

func build(tab: int) -> void:
	if tab==7:
		ui.item("rock",ui.show_tab.bind(8))
		for j in 6:
			ui.item(["crew","pick","cart","lift","mill","research"][j],improve.bind(j))
		return
	ui.item("gift",collect_order)
	ui.goal = ui.item("",Callable(),"progress")
	var grid := GridContainer.new()
	grid.columns = 3
	ui.body.add_child(grid)
	for j in 9:
		var cell: Tile = ui.tile("survey","rock",probe.bind(j),grid)
		cell.custom_minimum_size.y = 58 if ui.wide else 48
		cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cells.append(cell)
	ui.item("",Callable(),"hint").info(tr("Numbers count steps to treasure. No diagonals."))

func upgrades() -> void:
	var z := m.zone
	var f := m.floors
	var cfg := m.CFG
	var ready := f.contract_ready(z) or f.survey_ready(z)
	ui.actions[0].info(tr("Fieldwork"),tr("Contracts & treasure survey"),tr("Ready") if ready else tr("Open"),true)
	var names := ["Floor crew","Hand tool","Ore cart","Hoist","Processing",cfg.specialties[z]]
	for i in 6:
		var line: Tile = ui.actions[i+1]
		var rank := f.level(z,i)
		var cap := rank>=cfg.track_caps[i]
		var track: int = cfg.specialty_stat[z] if i==5 else i
		var amount := m.local_rate(z,track)
		var price := f.price(z,i)
		var note := "%d → %d %s"%[amount,amount+cfg.track_steps[i],tr(["ore/s","per hit","cart/s","lift/s","milled/s"][track])]
		if i==0:
			note = tr("Stays here  •  +%d ore/s")%cfg.track_steps[0]
		if i==1 and not cap:
			note = tr(["Iron pick","Steel pick","Power drill","Industrial drill"][rank])+"  •  +%d/hit"%cfg.track_steps[i]
		line.paid = not cap and m.levels[0]>0
		line.disabled = not line.paid
		line.info(tr(names[i])+"  %d/%d"%[rank,cfg.track_caps[i]],tr("Hire a miner first") if not m.levels[0] else (tr("Fully upgraded") if cap else note),str(price) if line.paid else tr("Max" if cap else "Locked"),line.paid and m.coins>=price)

func improve(i: int) -> void:
	if not m.upgrade_floor(i):
		ui.flash(tr("Need %d more coins")%(m.floors.price(m.zone,i)-m.coins),"denied")
		return
	if i==0:
		selected = m.levels[0]+m.floors.level(m.zone,0)-1
	ui.world.focus(2 if i==1 else -1)
	if i == 0:
		var job: int = ui.world.workshop.role(100+10*m.zone+m.floors.level(m.zone,0)-1)
		ui.flash(tr("Hired %s") % tr(ui.world.workshop.ROLES[job]),"buy")
	else:
		ui.flash(tr("Upgraded at %d m")%m.CFG.depths[m.zone],"buy")

func fieldwork() -> void:
	var f := m.floors
	var z := m.zone
	var cfg := m.CFG
	var j := f.claimed[z]
	ui.actions[0].disabled = not f.contract_ready(z)
	if j<cfg.orders.size():
		ui.actions[0].info(tr("Order %d  •  +%d coins")%[j+1,cfg.payouts[j]*cfg.values[z]],tr("Refined %d / %d")%[f.delivered[z],cfg.orders[j]],tr("Claim") if f.contract_ready(z) else tr("Filling"),f.contract_ready(z))
	else:
		ui.actions[0].info(tr("Orders complete"),tr("All deliveries made"),tr("Done"))
	var ready := f.survey_ready(z)
	var found := f.collected[z] == 1
	var label := tr(cfg.finds[z]) if found else (tr("Survey  •  %d digs left")%(cfg.survey_tries-f.attempts(z)) if ready else tr("Refine ore to survey"))
	ui.goal.info(label,"",tr("Found") if found else "%d / %d"%[f.charge[z],cfg.survey_cost],ready,1.0 if found else float(f.charge[z])/cfg.survey_cost)
	for i in 9:
		var cell := cells[i]
		var dug := (f.dug[z] & (1<<i))!=0
		cell.disabled = not ready or dug
		cell.badge = ("gift" if i==4 else "medal") if found else ("rock" if ready else "lock")
		cell.info(str(f.distance(z,i)) if dug else "","","",ready or found)

func collect_order() -> void:
	var reward := m.claim_order()
	if reward:
		ui.flash(tr("Delivery  +%d coins")%reward,"sell")

func probe(i: int) -> void:
	var result := m.probe(i)
	if result == 0:
		ui.flash(tr("%s  +%d coins")%[tr(m.CFG.finds[m.zone]),m.CFG.survey_reward*m.CFG.values[m.zone]],"discovery")
	elif result == -2:
		ui.flash(tr("Refine more ore to try again"),"denied")
	elif result>0:
		ui.flash(tr("%d steps away. No diagonals.")%result,"mine")
