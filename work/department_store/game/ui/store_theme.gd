extends RefCounted

const INK := Color("#132e2a")
const PANEL := Color("#122e2bf5")
const GREEN := Color("#284a40")
const PAPER := Color("#f5e8c9")
const GOLD := Color("#f2bd70")
const MUTED := Color("#c4cec0")
const RED := Color("#eb8465")

static func box(bg: Color, edge: Color, margin_x := 14, margin_y := 8, border := 1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = edge
	s.set_border_width_all(border)
	s.set_corner_radius_all(3)
	for side in [SIDE_LEFT, SIDE_RIGHT]: s.set_content_margin(side, margin_x)
	for side in [SIDE_TOP, SIDE_BOTTOM]: s.set_content_margin(side, margin_y)
	return s

const RUST := Color("#974132")
const PRINT := Color("#263d38")
const SOFT_PRINT := Color("#4d635a")
const SHEET := preload("res://ui/paper_stock.gd")

static func sheet(color: Color, x: int, y: int, ribbon := false) -> StyleBox:
	var paper := SHEET.new()
	paper.stock_color = color
	paper.ribbon = ribbon
	for side in [SIDE_LEFT,SIDE_RIGHT]: paper.set_content_margin(side,x)
	for side in [SIDE_TOP,SIDE_BOTTOM]: paper.set_content_margin(side,y)
	return paper

static func open_space(x := 0, y := 0) -> StyleBoxFlat:
	return box(Color.TRANSPARENT,Color.TRANSPARENT,x,y,0)

static func ink_button(b: Button) -> void:
	for state in ["normal","hover","pressed","focus","disabled"]:
		b.add_theme_color_override("font_color" if state=="normal" else "font_"+state+"_color",
			RUST if state in ["hover","pressed","focus"] else (SOFT_PRINT if state=="disabled" else PRINT))

static func hud_text(l: Label) -> void:
	l.add_theme_color_override("font_shadow_color",Color("#112821f2"))
	l.add_theme_constant_override("shadow_offset_x",1)
	l.add_theme_constant_override("shadow_offset_y",2)
	l.add_theme_constant_override("shadow_outline_size",3)

static func font(families: PackedStringArray, weight := 400) -> SystemFont:
	var f := SystemFont.new()
	f.font_names = families
	f.font_weight = weight
	return f

static func make_theme() -> Theme:
	var t := Theme.new()
	t.default_font = font(["Microsoft YaHei UI", "Noto Sans CJK SC"])
	t.default_font_size = 16
	t.set_color("font_color","Label",PAPER)
	for control in ["Button","OptionButton","LineEdit"]:
		for state in ["normal","disabled","hover","pressed","focus"]:
			var style := open_space(10,5)
			if state in ["hover","pressed","focus"]:
				style.border_color=GOLD if state=="focus" else RED
				style.set_corner_radius_all(0)
				style.border_width_left=3
			t.set_stylebox(state,control,style)
		t.set_color("font_color",control,PAPER)
		t.set_color("font_hover_color",control,GOLD)
		t.set_color("font_focus_color",control,GOLD)
		t.set_color("font_disabled_color",control,Color("#a3a69b"))
	var field := open_space(6,6)
	field.border_color=MUTED
	field.border_width_bottom=1
	t.set_stylebox("normal","LineEdit",field)
	t.set_color("font_placeholder_color","LineEdit",MUTED)
	t.set_color("font_color","PopupMenu",PAPER)
	t.set_stylebox("panel","PopupMenu",box(INK,GREEN))
	t.set_stylebox("hover","PopupMenu",box(GREEN,GOLD))
	return t

static func primary(b: Button) -> void:
	b.alignment=HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_size_override("font_size",24)
	b.add_theme_color_override("font_color",GOLD)
	b.add_theme_color_override("font_focus_color",GOLD)
	b.add_theme_color_override("font_hover_color",Color.WHITE)

static func label(parent: Container, words: String, px: int, tint: Color) -> Label:
	var l := Label.new()
	l.text = words
	l.add_theme_font_size_override("font_size",px)
	l.add_theme_color_override("font_color",tint)
	parent.add_child(l)
	return l

static func rule(parent: Container, tint: Color) -> void:
	var bar := ColorRect.new()
	bar.color = tint
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.custom_minimum_size.y = 1
	parent.add_child(bar)

static func center(panel: Control, preset: Control.LayoutPreset) -> void:
	panel.set_anchors_and_offsets_preset(preset)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
