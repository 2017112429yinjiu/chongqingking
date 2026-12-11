extends PanelContainer

signal requested(slot: int, redraw: bool)
const Catalog = preload("res://disguise_catalog.gd")
const Art = preload("res://ui/store_theme.gd")
var assignment := Label.new()
var deadline := Label.new()
var cards := HBoxContainer.new()
var models: Array[MeshInstance3D]=[]
var cameras: Array[Camera3D]=[]
var titles: Array[Button]=[]
var locations: Array[Label]=[]
var redraws: Array[Button]=[]
var kinds := ["","",""]


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	grow_horizontal=Control.GROW_DIRECTION_BOTH
	grow_vertical=Control.GROW_DIRECTION_BOTH
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation",12)
	add_child(content)
	var header := HBoxContainer.new()
	content.add_child(assignment)
	assignment.add_theme_color_override("font_color",Art.RUST)
	content.add_child(header)
	var title := Label.new()
	title.text="选一件货品藏起来"
	title.add_theme_color_override("font_color",Art.PRINT)
	title.add_theme_font_override("font",Art.font(["STZhongsong","SimSun","Noto Serif CJK SC"],700))
	title.add_theme_font_size_override("font_size",29)
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	header.add_child(title)
	header.add_child(deadline)
	deadline.add_theme_color_override("font_color",Art.RUST)
	Art.rule(content,Art.SOFT_PRINT)
	content.add_child(cards)
	cards.add_theme_constant_override("separation",12)
	for i in 3: make_card(i)
	hide()


func make_card(slot: int) -> void:
	if slot>0:
		var divider:=VSeparator.new()
		divider.modulate=Color("#657668")
		cards.add_child(divider)
	var col := VBoxContainer.new()
	col.custom_minimum_size.x=210
	cards.add_child(col)
	var number:=Art.label(col,"0%d    /    按 %d 选用" % [slot+1,slot+1],16,Art.RUST)
	number.add_theme_font_override("font",Art.font(["Bahnschrift","Microsoft YaHei UI"],600))
	var surface := SubViewportContainer.new()
	surface.mouse_filter=Control.MOUSE_FILTER_STOP
	surface.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	surface.gui_input.connect(func(event):
		if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and not event.pressed:
			requested.emit(slot,false))
	surface.custom_minimum_size=Vector2(210,125)
	col.add_child(surface)
	var vp := SubViewport.new()
	vp.size=Vector2i(210,125)
	vp.own_world_3d=true
	vp.transparent_bg=true
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	surface.add_child(vp)
	var cam := Camera3D.new()
	cam.environment=Environment.new()
	cam.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	cam.environment.ambient_light_color=Color.WHITE
	cam.environment.ambient_light_energy=.85
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.near=.01
	vp.add_child(cam)
	cameras.append(cam)
	var light := DirectionalLight3D.new()
	light.rotation_degrees=Vector3(-49,-32,0)
	light.light_energy=1.6
	vp.add_child(light)
	var mesh := MeshInstance3D.new()
	vp.add_child(mesh)
	models.append(mesh)
	var choose := Button.new()
	choose.custom_minimum_size.y=43
	choose.add_theme_font_size_override("font_size",19)
	Art.ink_button(choose)
	choose.alignment=HORIZONTAL_ALIGNMENT_LEFT
	choose.pressed.connect(func(): requested.emit(slot,false))
	col.add_child(choose)
	titles.append(choose)
	var hint := Label.new()
	hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hint.custom_minimum_size.y=59
	hint.add_theme_font_size_override("font_size",16)
	hint.add_theme_color_override("font_color",Color("#303f39"))
	col.add_child(hint)
	locations.append(hint)
	var redraw := Button.new()
	redraw.custom_minimum_size.y=36
	redraw.alignment=HORIZONTAL_ALIGNMENT_LEFT
	Art.ink_button(redraw)
	redraw.pressed.connect(func(): requested.emit(slot,true))
	col.add_child(redraw)
	redraws.append(redraw)


func display(offer: Dictionary,library: Dictionary,seconds: float) -> void:
	var opening := not visible
	show()
	deadline.text="%d 秒后选第一件" % maxi(0,ceili(seconds))
	for i in 3:
		var kind: String=offer.cards[i]
		redraws[i].disabled=offer.spent[i]
		redraws[i].text="本格已重抽" if offer.spent[i] else "↻   重抽本格　1 次"
		if not opening and kind==kinds[i]: continue
		kinds[i]=kind
		var entry: Dictionary=Catalog.ITEMS[kind]
		titles[i].text="›   "+str(entry.title)
		locations[i].text=entry.hint
		var sample: MeshInstance3D=library[kind]
		var model := models[i]
		model.mesh=sample.mesh
		model.transform=Transform3D(sample.basis.orthonormalized(),Vector3.ZERO)
		var bounds := model.transform*model.mesh.get_aabb()
		model.position-=bounds.get_center()
		var cam := cameras[i]
		cam.size=maxf(.18,bounds.size.length()*.98)
		cam.position=Vector3(1,.69,1.3).normalized()*maxf(1.5,cam.size*2)
		cam.look_at(Vector3.ZERO)
		model.get_viewport().render_target_update_mode=SubViewport.UPDATE_ONCE
