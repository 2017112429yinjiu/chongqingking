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
		t.set_stylebox("normal",control,box(GREEN,Color("#718376"),14,8))
		t.set_stylebox("hover",control,box(Color("#426354"),GOLD,14,8))
		t.set_stylebox("pressed",control,box(INK,GOLD,14,8))
		t.set_stylebox("disabled",control,box(Color("#283935"),Color("#405048"),14,8))
		var focus := box(Color.TRANSPARENT,GOLD,0,0,2)
		focus.draw_center = false
		t.set_stylebox("focus",control,focus)
		t.set_color("font_color",control,PAPER)
		t.set_color("font_hover_color",control,Color.WHITE)
		t.set_color("font_disabled_color",control,Color("#a5b0a4"))
	t.set_stylebox("normal","LineEdit",box(Color("#112c29"),Color("#6f8274"),13,7))
	t.set_color("font_placeholder_color","LineEdit",MUTED)
	t.set_color("font_color","PopupMenu",PAPER)
	t.set_stylebox("panel","PopupMenu",box(INK,GREEN))
	t.set_stylebox("hover","PopupMenu",box(GREEN,GOLD))
	return t

static func primary(b: Button) -> void:
	for state in ["normal","hover","pressed"]:
		var bg := GOLD
		if state=="hover": bg = PAPER
		if state=="pressed": bg = Color("#dfa459")
		b.add_theme_stylebox_override(state,box(bg,bg,15,9))
		b.add_theme_color_override("font_color" if state=="normal" else "font_"+state+"_color",INK)
	b.add_theme_color_override("font_focus_color", INK)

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
