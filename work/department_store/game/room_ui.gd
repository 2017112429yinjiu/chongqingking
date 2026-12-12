extends CanvasLayer

signal host_pressed
signal join_pressed
signal public_join_pressed
signal start_pressed
signal leave_pressed
signal solo_pressed
signal practice_pressed
signal add_bot_pressed
signal remove_bot_pressed
signal pick_requested(slot: int, redraw: bool)

const Art := preload("res://ui/store_theme.gd")
const Jobs=preload("res://occupations.gd")
const Rules=preload("res://round_rules.gd")
const TeaRoomPhoto := preload("res://ui/tea_counter.jpg")

var menu := PanelContainer.new()
var backdrop := Control.new()
var main_title := Label.new()
var menu_title := Label.new()
var column := VBoxContainer.new()
var name_field := LineEdit.new()
var address := LineEdit.new()
var home := VBoxContainer.new()
var join_form := VBoxContainer.new()
var lobby := VBoxContainer.new()
var host_button: Button
var join_button: Button
var join_page_button: Button
var public_join_button: Button
var back_button: Button
var practice_button: Button
var solo_button: Button
var start_button: Button
var leave_button: Button
var bot_row := HBoxContainer.new()
var add_bot_button: Button
var remove_bot_button: Button
var practice_role := OptionButton.new()
var status := Label.new()
var roster := GridContainer.new()
var roster_box := ScrollContainer.new()
var attendance := Label.new()
var veil := ColorRect.new()
var wait_card := PanelContainer.new()
var wait_title := Label.new()
var wait_message := Label.new()
var modal_shade := ColorRect.new()
var hud := PanelContainer.new()
var identity := PanelContainer.new()
var controls_panel := PanelContainer.new()
var vitality := ProgressBar.new()
var situation := Label.new()
var picker := preload("res://article_picker.gd").new()
var clock_label := Label.new()
var phase_label := Label.new()
var timeline := Control.new()
var edge_shade := preload("res://ui/hud_shade.gd").new()
var round_label := Label.new()
var role_label := Label.new()
var health_label := Label.new()
var occupation := Label.new()
var action_keys := HBoxContainer.new()
var action_label := Label.new()
var hint := Label.new()
var reticle := preload("res://ui/scatter_sight.gd").new()
var badge := preload("res://ui/occupation_badge.gd").new()
var shells := preload("res://ui/shell_strip.gd").new()
var equipment := Label.new()
var health_fill := Art.box(Art.GOLD,Color.TRANSPARENT,0,0,0)
var score := PanelContainer.new()
var score_title := Label.new()
var score_reason := Label.new()
var next_round := Label.new()
var ledger := preload("res://ui/result_ledger.gd").new()
var score_exit: Button
var reveals := HBoxContainer.new()
var design: Theme
var display_font := Art.font(["STZhongsong","SimSun","Noto Serif CJK SC"],750)
var digits := Art.font(["Bahnschrift","Arial","Microsoft YaHei UI"],650)
var last_keys: Array = []
var current_page := "home"
var in_lobby := false

func panel_style() -> StyleBox:
	return Art.sheet(Art.INK,24,16,true)

func button(parent: Container, title: String, handler: Callable) -> Button:
	var b := Button.new()
	b.text = title
	b.custom_minimum_size.y = 38
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.pressed.connect(handler)
	parent.add_child(b)
	return b

func style_label(l: Label, px: int, color: Color, face: Font = null) -> void:
	l.add_theme_font_size_override("font_size",px)
	l.add_theme_color_override("font_color",color)
	if face: l.add_theme_font_override("font",face)

func panel(p: PanelContainer, style: StyleBox) -> void:
	p.theme = design
	p.add_theme_stylebox_override("panel",style)
	add_child(p)
	p.hide()

func _ready() -> void:
	design = Art.make_theme()
	add_child(backdrop)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var image := TextureRect.new()
	image.texture = TeaRoomPhoto
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	backdrop.add_child(image)
	image.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fade := GradientTexture2D.new()
	fade.gradient = Gradient.new()
	fade.gradient.offsets = PackedFloat32Array([0,.26,.43,.61,1])
	fade.gradient.colors = PackedColorArray([Color("#0c2421fc"),Color("#0c2421f1"),Color("#0c24217e"),Color("#0c242100"),Color("#0c242100")])
	var tint := TextureRect.new()
	tint.texture = fade
	tint.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	backdrop.add_child(tint)
	tint.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(veil)
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil.color = Art.INK
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	make_menu()
	make_hud()
	add_child(modal_shade)
	modal_shade.color = Color("#102722b8")
	modal_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	modal_shade.mouse_filter = Control.MOUSE_FILTER_STOP
	panel(picker,Art.sheet(Art.PAPER,26,18))
	picker.requested.connect(func(slot,redraw): pick_requested.emit(slot,redraw))
	make_score()
	show_lobby(false,false,0,"")

func make_menu() -> void:
	panel(menu,Art.box(Color.TRANSPARENT,Color.TRANSPARENT,0,0,0))
	menu.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	menu.grow_vertical = Control.GROW_DIRECTION_BOTH
	menu.offset_left = 78
	menu.offset_right = 492
	menu.add_child(column)
	column.add_theme_constant_override("separation",11)
	column.add_child(menu_title)
	var title_line := HBoxContainer.new()
	title_line.add_theme_constant_override("separation",10)
	column.add_child(title_line)
	title_line.add_child(preload("res://ui/store_mark.gd").new())
	title_line.add_child(main_title)
	main_title.text = "山城百货"
	style_label(main_title,68,Art.PAPER,display_font)
	style_label(menu_title,19,Art.GOLD,display_font)
	Art.rule(column,Color("#b29a73"))
	name_field.placeholder_text = "玩家昵称（选填）"
	name_field.max_length = 16
	name_field.accessibility_name = "玩家昵称"
	column.add_child(name_field)
	column.add_child(home)
	home.add_theme_constant_override("separation",9)
	public_join_button = button(home,"进入上海服",func(): public_join_pressed.emit())
	Art.primary(public_join_button)
	public_join_button.custom_minimum_size.y = 50
	var links := VBoxContainer.new()
	links.add_theme_constant_override("separation",1)
	home.add_child(links)
	practice_button = button(links,"单人练习　·　与 AI 对局",func(): practice_pressed.emit())
	host_button = button(links,"创建局域网房间",func(): host_pressed.emit())
	join_page_button = button(links,"加入局域网房间",func(): set_page("join"))
	for b in [host_button,join_page_button]: b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	solo_button = button(links,"自由漫游",func(): solo_pressed.emit())
	for link in [practice_button,host_button,join_page_button,solo_button]: link.alignment=HORIZONTAL_ALIGNMENT_LEFT
	column.add_child(join_form)
	join_form.add_theme_constant_override("separation",9)
	Art.label(join_form,"房主的局域网 IPv4 地址",15,Art.MUTED)
	address.placeholder_text = "例如 192.168.1.20"
	address.text = "127.0.0.1"
	address.accessibility_name = "房主地址"
	join_form.add_child(address)
	address.text_submitted.connect(func(_s): join_pressed.emit())
	join_button = button(join_form,"连接房间",func(): join_pressed.emit())
	Art.primary(join_button)
	back_button = button(join_form,"返回主菜单",func(): set_page("home"))
	column.add_child(lobby)
	lobby.add_theme_constant_override("separation",8)
	lobby.add_child(attendance)
	style_label(attendance,19,Art.PAPER)
	lobby.add_child(roster_box)
	roster_box.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	roster.columns = 2
	roster.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	roster.add_theme_constant_override("h_separation",10)
	roster_box.add_child(roster)
	lobby.add_child(bot_row)
	add_bot_button = button(bot_row,"用 AI 补到 3 人",func(): add_bot_pressed.emit())
	remove_bot_button = button(bot_row,"移除 AI",func(): remove_bot_pressed.emit())
	for b in [add_bot_button,remove_bot_button]: b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	lobby.add_child(practice_role)
	for s in ["首轮身份 · 随机","首轮身份 · 我来抓","首轮身份 · 我来躲"]: practice_role.add_item(s)
	for role: String in Jobs.definitions:
		practice_role.add_item("首轮职业 · "+Jobs.display_name(role))
		practice_role.set_item_metadata(practice_role.item_count-1,role)
	start_button = button(lobby,"开始对局",func(): start_pressed.emit())
	Art.primary(start_button)
	leave_button = button(lobby,"离开房间",func(): leave_pressed.emit())
	column.add_child(status)
	style_label(status,15,Art.MUTED)
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

func set_page(page: String) -> void:
	current_page = page
	home.visible = page=="home"
	join_form.visible = page=="join"
	lobby.visible = page=="lobby"
	name_field.visible = page!="lobby"
	menu_title.text = {"home":"打 烊 时 分　 /　多人躲猫猫","join":"加入局域网房间","lobby":"房间候场"}[page]
	if page=="join": address.grab_focus(); address.select_all()
	if page=="home": public_join_button.grab_focus()

func update_roster(names: Dictionary, local_id: int) -> void:
	for child in roster.get_children():
		roster.remove_child(child)
		child.queue_free()
	for id in names:
		var who := str(names[id])
		var tag := "房主" if id==1 else ("AI" if id<0 else "玩家")
		if id==local_id: tag+=" · 你"
		var entry := who if id<0 else tag+"　"+who
		var l := Art.label(roster,entry,15,Art.GOLD if id==local_id else Art.PAPER)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		l.tooltip_text=who
	roster_box.custom_minimum_size.y=clampf(ceilf(names.size()/2.0)*28,30,116)

func make_hud() -> void:
	add_child(edge_shade)
	panel(wait_card,Art.open_space(36,24))
	Art.center(wait_card,Control.PRESET_CENTER)
	var wait := VBoxContainer.new()
	wait_card.add_child(wait)
	for l in [wait_title,wait_message]:
		wait.add_child(l)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	style_label(wait_title,36,Art.PAPER,display_font)
	style_label(wait_message,17,Art.MUTED)
	panel(hud,Art.open_space(8,2))
	hud.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	hud.offset_top = 16
	hud.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var clock_stack := VBoxContainer.new()
	hud.add_child(clock_stack)
	var clock_row := HBoxContainer.new()
	clock_row.alignment = BoxContainer.ALIGNMENT_CENTER
	clock_row.add_theme_constant_override("separation",18)
	clock_stack.add_child(clock_row)
	for l in [round_label,clock_label,phase_label]: clock_row.add_child(l)
	style_label(round_label,15,Art.MUTED)
	style_label(phase_label,19,Art.GOLD)
	style_label(clock_label,41,Art.PAPER,digits)
	clock_stack.add_child(situation)
	situation.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	style_label(situation,14,Art.MUTED)
	timeline.custom_minimum_size=Vector2(264,14)
	timeline.mouse_filter=Control.MOUSE_FILTER_IGNORE
	clock_stack.add_child(timeline)
	panel(identity,Art.open_space(4,4))
	identity.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	identity.offset_left = 24
	identity.offset_bottom = -20
	identity.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var stats := VBoxContainer.new()
	var strip:=HBoxContainer.new()
	identity.add_child(strip)
	strip.add_theme_constant_override("separation",12)
	strip.add_child(badge)
	strip.add_child(stats)
	var role_row := HBoxContainer.new()
	stats.add_child(role_row)
	role_row.add_theme_constant_override("separation",14)
	role_row.add_child(role_label)
	role_row.add_child(health_label)
	style_label(role_label,23,Art.PAPER,display_font)
	style_label(health_label,16,Art.GOLD)
	stats.add_child(occupation)
	style_label(occupation,15,Art.MUTED)
	stats.add_child(vitality)
	vitality.show_percentage = false
	vitality.custom_minimum_size = Vector2(174,10)
	vitality.add_theme_stylebox_override("background",Art.box(Color("#3e5248"),Color.TRANSPARENT,0,0,0))
	vitality.add_theme_stylebox_override("fill",health_fill)
	var loadout:=HBoxContainer.new()
	stats.add_child(loadout)
	loadout.add_child(shells)
	loadout.add_child(equipment)
	style_label(equipment,14,Art.PAPER)
	panel(controls_panel,Art.open_space(6,4))
	controls_panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	controls_panel.offset_right = -24
	controls_panel.offset_bottom = -20
	controls_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	controls_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var actions := VBoxContainer.new()
	controls_panel.add_child(actions)
	actions.add_child(hint)
	actions.add_child(action_keys)
	actions.add_child(action_label)
	style_label(hint,17,Art.GOLD)
	style_label(action_label,15,Art.MUTED)
	for label in [round_label,clock_label,phase_label,situation,role_label,health_label,occupation,equipment,action_label,hint]: Art.hud_text(label)
	hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	action_keys.alignment=BoxContainer.ALIGNMENT_END
	action_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	add_child(reticle)

func actions(keys: Array, note: String) -> void:
	action_label.text = note
	action_label.visible = not note.is_empty()
	if keys==last_keys: return
	last_keys=keys.duplicate()
	for child in action_keys.get_children():
		action_keys.remove_child(child)
		child.queue_free()
	for i in range(0,keys.size(),2):
		var key_label:=Art.label(action_keys,keys[i],16,Art.GOLD)
		var verb:=Art.label(action_keys,keys[i+1]+"  ",15,Art.PAPER)
		Art.hud_text(key_label)
		Art.hud_text(verb)
	action_keys.visible = not keys.is_empty()

func make_score() -> void:
	panel(score,Art.sheet(Art.PAPER,30,20))
	Art.center(score,Control.PRESET_CENTER)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation",10)
	score.add_child(col)
	var heading := HBoxContainer.new()
	col.add_child(heading)
	var stamp := preload("res://ui/store_mark.gd").new()
	stamp.seal=true
	heading.add_child(stamp)
	heading.add_child(score_title)
	style_label(score_title,42,Art.PRINT,display_font)
	col.add_child(score_reason)
	style_label(score_reason,17,Art.RUST)
	Art.rule(col,Art.GREEN)
	col.add_child(ledger)
	reveals.add_theme_constant_override("separation",16)
	col.add_child(reveals)
	Art.rule(col,Art.GREEN)
	var foot := HBoxContainer.new()
	col.add_child(foot)
	next_round.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	foot.add_child(next_round)
	style_label(next_round,16,Art.SOFT_PRINT)
	score_exit = button(foot,"离开房间",func(): leave_pressed.emit())
	Art.ink_button(score_exit)

func show_lobby(in_room: bool, hosting: bool, count: int, message: String, bots := 0) -> void:
	picker.hide()
	for p in [edge_shade,hud,identity,controls_panel,score,reticle,veil,wait_card,modal_shade]: p.hide()
	backdrop.show()
	menu.show()
	if in_room: set_page("lobby")
	elif in_lobby or current_page!="join": set_page("home")
	in_lobby = in_room
	attendance.text="在场 %d / 16 人　·　%s" % [count,"可开局" if count>=3 else "满 3 人开局"]
	start_button.visible=hosting
	start_button.disabled=count<3
	bot_row.visible=hosting
	add_bot_button.text="用 AI 补到 3 人" if count<3 else "添加 1 名 AI"
	add_bot_button.disabled=count>=16
	remove_bot_button.disabled=bots==0
	practice_role.visible=hosting and bots>0 and count-bots==1
	if not practice_role.visible: practice_role.select(0)
	status.text=message

func show_game(blind: bool, aiming: bool, paused := false) -> void:
	menu.hide()
	backdrop.visible=blind
	score.hide()
	hud.show()
	edge_shade.visible=not blind
	veil.visible=blind
	veil.color=Color("#0e2722cc")
	wait_card.visible=blind and not paused
	modal_shade.visible=picker.visible or paused
	identity.visible=not picker.visible and not paused
	controls_panel.visible=not picker.visible and not paused and not blind
	reticle.visible=aiming and not blind and not paused

func show_result(data: Dictionary, local_id: int) -> void:
	for p in [edge_shade,picker,controls_panel,identity,menu,hud,veil,reticle,wait_card]: p.hide()
	backdrop.show()
	modal_shade.show()
	score.show()
	score_title.text = "抓捕方胜利" if data.hunter_win else "躲藏方胜利"
	score_reason.text="第 %d / %d 轮　·　%s" % [data.round,Rules.ROUNDS,data.reason]
	ledger.display(data.lines,local_id,digits)
