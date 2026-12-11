extends PanelContainer

signal ink_changed(color: Color,finish: Vector3)
const Themes=preload("res://paint_themes.gd")
const Art=preload("res://ui/store_theme.gd")
var library:=Themes.new()
var wheel:=preload("res://ui/pigment_wheel.gd").new()
var wells: Array[Button]=[]
var tabs: Array[Button]=[]
var sliders: Array[HSlider]=[]
var captions: Array[Label]=[]
var readouts: Array[Label]=[]
var name_field:=LineEdit.new()
var hex:=LineEdit.new()
var sample:=ColorRect.new()
var result:=Label.new()
var rgb:=false
var syncing:=false

func _ready() -> void:
	add_theme_stylebox_override("panel",Art.sheet(Art.PAPER,16,11))
	var stack:=VBoxContainer.new()
	stack.add_theme_constant_override("separation",4)
	add_child(stack)
	var title:=HBoxContainer.new()
	stack.add_child(title)
	Art.label(title,"调色簿",23,Art.PRINT).size_flags_horizontal=SIZE_EXPAND_FILL
	for i in Themes.THEME_COUNT:
		var b:=paper_button(title,str(i+1),func(): select_book(i))
		b.tooltip_text="切换到第 %d 组配色" % (i+1)
		tabs.append(b)
	var naming:=HBoxContainer.new()
	stack.add_child(naming)
	name_field.max_length=16
	name_field.placeholder_text="藏点名称"
	configure_field(naming,name_field)
	name_field.text_changed.connect(func(s: String): library.books[library.current].name=s)
	paper_button(naming,"保存",save_theme)
	Art.rule(stack,Color("#b9ab89"))
	var strip:=HBoxContainer.new()
	stack.add_child(strip)
	for i in Themes.SLOT_COUNT:
		var b:=Button.new()
		b.tooltip_text="色格 %d · 调色或采色会写入当前格" % (i+1)
		b.custom_minimum_size=Vector2(33,32)
		b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		b.pressed.connect(func(): select_slot(i))
		strip.add_child(b)
		wells.append(b)
	var mixing:=HBoxContainer.new()
	mixing.add_theme_constant_override("separation",9)
	stack.add_child(mixing)
	mixing.add_child(wheel)
	wheel.picked.connect(wheel_edit)
	var side:=VBoxContainer.new()
	side.size_flags_horizontal=SIZE_EXPAND_FILL
	mixing.add_child(side)
	Art.label(side,"当前颜料",13,Art.SOFT_PRINT)
	sample.custom_minimum_size.y=22
	sample.mouse_filter=MOUSE_FILTER_IGNORE
	side.add_child(sample)
	hex.max_length=9
	hex.custom_minimum_size.x=80
	configure_field(side,hex)
	hex.tooltip_text="十六进制 RGB 或 RGBA，回车确认"
	hex.text_submitted.connect(apply_hex)
	var mode:=paper_button(side,"HSV ⇄ RGB",func(): rgb=not rgb; refresh())
	mode.add_theme_font_size_override("font_size",13)
	for i in 7:
		var row:=HBoxContainer.new()
		stack.add_child(row)
		var caption:=Art.label(row,"",14,Art.PRINT)
		caption.custom_minimum_size.x=47
		captions.append(caption)
		var slider:=HSlider.new()
		slider.step=1
		slider.size_flags_horizontal=SIZE_EXPAND_FILL
		slider.size_flags_vertical=SIZE_SHRINK_CENTER
		slider.add_theme_stylebox_override("slider",Art.box(Color("#a1a38d"),Color.TRANSPARENT,0,3,0))
		slider.add_theme_stylebox_override("grabber_area",Art.box(Art.GREEN,Color.TRANSPARENT,0,3,0))
		row.add_child(slider)
		slider.value_changed.connect(func(amount: float): slider_edit(i,amount))
		sliders.append(slider)
		var number:=Art.label(row,"",13,Art.SOFT_PRINT)
		number.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		number.custom_minimum_size.x=30
		readouts.append(number)
	stack.add_child(result)
	result.add_theme_font_size_override("font_size",13)
	result.add_theme_color_override("font_color",Art.SOFT_PRINT)
	refresh()

func configure_field(parent: Container,field: LineEdit) -> void:
	field.size_flags_horizontal=SIZE_EXPAND_FILL
	field.add_theme_color_override("font_color",Art.PRINT)
	field.add_theme_color_override("caret_color",Art.RUST)
	field.add_theme_font_size_override("font_size",14)
	field.add_theme_stylebox_override("normal",Art.box(Color("#e7dab8"),Color.TRANSPARENT,4,2,0))
	field.add_theme_stylebox_override("focus",Art.box(Color("#fff5db"),Art.RUST,4,2,1))
	field.text_submitted.connect(func(_s: String): field.release_focus())
	parent.add_child(field)

func paper_button(parent: Container,title: String,callback: Callable) -> Button:
	var b:=Button.new()
	b.text=title
	b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	Art.ink_button(b)
	b.add_theme_font_size_override("font_size",15)
	b.add_theme_stylebox_override("normal",Art.open_space(5,2))
	b.pressed.connect(callback)
	parent.add_child(b)
	return b

func select_book(index: int) -> void:
	library.current=index
	result.text=""
	refresh()

func select_slot(index: int) -> void:
	library.books[library.current].active=index
	result.text=""
	refresh()

func save_theme() -> void:
	name_field.release_focus()
	if str(library.books[library.current].name).strip_edges().is_empty():
		library.books[library.current].name=Themes.DEFAULT_NAMES[library.current]
	refresh()
	result.text="已保存，下次进店可用" if library.save_book()==OK else "保存失败，请检查可用空间"

func apply_hex(value: String) -> void:
	var code:=value.trim_prefix("#")
	if code.length() not in [6,8] or not Color.html_is_valid(code):
		result.text="请输入 6 或 8 位色值"
		return
	var c:=Color.html(code)
	if code.length()==6: c.a=library.equipped()[3]
	hex.release_focus()
	set_color(c)

func set_color(c: Color) -> void:
	var v:=library.equipped()
	if c.v>.0001:
		if c.s>.0001: v[0]=c.h
		v[1]=c.s
	v[2]=c.v
	v[3]=c.a
	commit(v)

func sample_world(c: Color) -> void:
	c.a=library.equipped()[3]
	set_color(c)

func wheel_edit(h: float,s: float) -> void:
	var v:=library.equipped()
	v[0]=h
	v[1]=s
	commit(v)

func slider_edit(index: int,amount: float) -> void:
	if syncing: return
	var v:=library.equipped()
	if rgb and index<3:
		var c:=Themes.pigment(v)
		c[index]=amount/255.0
		set_color(c)
	else:
		v[index]=amount/sliders[index].max_value
		commit(v)

func commit(values: PackedFloat32Array) -> void:
	library.set_swatch(values)
	result.text=""
	refresh()

func refresh() -> void:
	if sliders.is_empty(): return
	syncing=true
	var b:=library.books[library.current]
	var v:=library.equipped()
	var c:=Themes.pigment(v)
	name_field.text=b.name
	for i in tabs.size(): tabs[i].text=("● %d" if library.current==i else "%d") % (i+1)
	for i in wells.size():
		var tint:=Themes.pigment(b.slots[i])
		tint.a=1
		var well:=Art.box(tint,Art.RUST if b.active==i else Art.SOFT_PRINT,1,1,3 if b.active==i else 1)
		well.set_corner_radius_all(13)
		for state in ["normal","pressed","hover","focus"]: wells[i].add_theme_stylebox_override(state,well)
		wells[i].text="•" if b.active==i else ""
		wells[i].add_theme_color_override("font_color",Color.WHITE if tint.get_luminance()<.4 else Art.INK)
	wheel.refresh(Vector3(v[0],v[1],v[2]))
	sample.color=Art.PAPER.blend(c)
	if not hex.has_focus(): hex.text="#"+c.to_html(c.a<.999).to_upper()
	var labels:=["红","绿","蓝"] if rgb else ["色相","饱和","明度"]
	labels.append_array(["覆盖率","金属","粗糙","自发光"])
	for i in sliders.size():
		captions[i].text=labels[i]
		var limit:=255 if rgb and i<3 else (360 if i==0 else 100)
		sliders[i].max_value=limit
		var value:=roundi(c[i]*255) if rgb and i<3 else roundi(v[i]*limit)
		sliders[i].set_value_no_signal(value)
		readouts[i].text=str(value)
	if result.text.is_empty(): result.text="色格 %d   ·   Ctrl + 1–6 换色" % (int(b.active)+1)
	syncing=false
	ink_changed.emit(c,Vector3(v[4],v[5],v[6]))
