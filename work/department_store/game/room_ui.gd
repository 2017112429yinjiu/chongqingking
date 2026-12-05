extends CanvasLayer

signal host_pressed
signal join_pressed
signal start_pressed
signal leave_pressed
signal solo_pressed

var menu := PanelContainer.new()
var column := VBoxContainer.new()
var name_field := LineEdit.new()
var address := LineEdit.new()
var host_button: Button
var join_button: Button
var solo_button: Button
var start_button: Button
var leave_button: Button
var status := Label.new()
var roster := Label.new()
var veil := ColorRect.new()
var hud := PanelContainer.new()
var clock_label := Label.new()
var role_label := Label.new()
var action_label := Label.new()
var hint := Label.new()
var reticle := Label.new()
var score := PanelContainer.new()
var score_text := Label.new()
var score_exit: Button
var reveals := HBoxContainer.new()


func panel_style() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(.055,.105,.095,.94)
	style.border_color = Color("#b59d68")
	style.border_width_left = 3
	style.content_margin_left = 24
	style.content_margin_right = 24
	style.content_margin_top = 17
	style.content_margin_bottom = 17
	return style


func label_style(label: Label, size: int, color: Color) -> void:
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",color)


func button(parent: Container, title: String, handler: Callable) -> Button:
	var control := Button.new()
	control.text = title
	control.custom_minimum_size.y = 39
	control.pressed.connect(handler)
	parent.add_child(control)
	return control


func _ready() -> void:
	var theme := Theme.new()
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Microsoft YaHei UI","Noto Sans CJK SC"])
	theme.default_font = font
	theme.default_font_size = 17
	add_child(veil)
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	veil.color = Color("#101d1a")
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.hide()
	for panel: PanelContainer in [menu,hud,score]:
		add_child(panel)
		panel.theme = theme
		panel.add_theme_stylebox_override("panel",panel_style())
	menu.position = Vector2(45,55)
	menu.custom_minimum_size.x = 390
	menu.add_child(column)
	column.add_theme_constant_override("separation",9)
	var title := Label.new()
	title.text = "山城百货 · 打烊以后"
	label_style(title,30,Color("#f5e8cd"))
	column.add_child(title)
	name_field.placeholder_text = "玩家昵称"
	name_field.max_length = 16
	address.placeholder_text = "房主的局域网 IPv4 地址"
	address.text = "127.0.0.1"
	column.add_child(name_field)
	column.add_child(address)
	var row := HBoxContainer.new()
	column.add_child(row)
	host_button = button(row,"创建房间",func(): host_pressed.emit())
	join_button = button(row,"加入房间",func(): join_pressed.emit())
	column.add_child(roster)
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(status)
	start_button = button(column,"开始对局",func(): start_pressed.emit())
	solo_button = button(column,"单人漫游",func(): solo_pressed.emit())
	leave_button = button(column,"离开房间",func(): leave_pressed.emit())
	hud.position = Vector2(20,16)
	var stats := VBoxContainer.new()
	hud.add_child(stats)
	for line: Label in [clock_label,role_label,action_label,hint]:
		stats.add_child(line)
	label_style(clock_label,24,Color("#f5e8cd"))
	label_style(action_label,15,Color("#d0d9d0"))
	label_style(hint,19,Color("#f2c579"))
	hud.hide()
	add_child(reticle)
	reticle.text = "+"
	reticle.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	reticle.offset_left = -7
	reticle.offset_top = -16
	label_style(reticle,23,Color.WHITE)
	reticle.add_theme_constant_override("outline_size",3)
	reticle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	reticle.hide()
	score.position = Vector2(45,70)
	score.custom_minimum_size.x = 460
	var end_column := VBoxContainer.new()
	score.add_child(end_column)
	end_column.add_child(score_text)
	label_style(score_text,21,Color("#f5e8cd"))
	end_column.add_child(reveals)
	score_exit = button(end_column,"离开房间",func(): leave_pressed.emit())
	score.hide()
	show_lobby(false,false,0,"")


func show_lobby(in_room: bool, hosting: bool, count: int, message: String) -> void:
	menu.show()
	hud.hide()
	score.hide()
	reticle.hide()
	veil.hide()
	name_field.visible = not in_room
	address.visible = not in_room
	host_button.visible = not in_room
	join_button.visible = not in_room
	solo_button.visible = not in_room
	start_button.visible = in_room and hosting
	start_button.disabled = count < 3
	leave_button.visible = in_room
	roster.visible = in_room
	status.text = message


func show_game(blind: bool, aiming: bool) -> void:
	menu.hide()
	score.hide()
	hud.show()
	veil.visible = blind
	reticle.visible = aiming and not blind


func show_result(details: String) -> void:
	menu.hide()
	hud.hide()
	veil.hide()
	reticle.hide()
	score.show()
	score_text.text = details
