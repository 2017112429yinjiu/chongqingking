extends VBoxContainer

const Nearby = preload("res://nearby_score.gd")
const Art = preload("res://ui/store_theme.gd")
# Key, printed heading, minimum column width at the reference viewport.
const COLUMNS := [
	["name","玩家",132], ["job","职业",91], ["performance","表现",48], ["nearby","近身",48],
	["whistle","口哨",48], ["bonus","胜方奖励",64], ["points","本轮",48], ["total","累计",48]
]
var headers := GridContainer.new()
var rows := GridContainer.new()
var scroll := ScrollContainer.new()

func _ready() -> void:
	var margin := MarginContainer.new()
	add_child(margin)
	margin.add_child(headers)
	add_child(scroll)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(rows)
	rows.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	for grid in [headers,rows]:
		grid.columns=COLUMNS.size()
		grid.add_theme_constant_override("h_separation",9)
		grid.add_theme_constant_override("v_separation",6)
	for column: Array in COLUMNS:
		var heading:=cell(headers,column,column[1],15,Art.SOFT_PRINT)
		if column[0]=="nearby":
			heading.mouse_filter=Control.MOUSE_FILTER_PASS
			heading.tooltip_text="敌方 %s 米内、无遮挡且高差不超过 %s 米时，每移动 %s 米得 1 分。" % [Nearby.radius,Nearby.height_limit,Nearby.meters_per_point]
	var bar := scroll.get_v_scroll_bar()
	var align_header := func():
		margin.add_theme_constant_override("margin_right",ceili(bar.size.x) if bar.visible else 0)
	bar.visibility_changed.connect(align_header)
	bar.resized.connect(align_header)

func cell(grid: GridContainer, column: Array, words: String, px: int, tint: Color) -> Label:
	var label:=Art.label(grid,words,px,tint)
	label.custom_minimum_size.x=column[2]
	if column[0]=="name":
		label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	elif column[0]!="job":
		label.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	return label

func display(lines: Array, local_id: int, digits: Font) -> void:
	for child in rows.get_children():
		rows.remove_child(child)
		child.queue_free()
	for player: Dictionary in lines:
		var mine: bool=player.id==local_id
		var tint:=Art.RUST if mine else Art.PRINT
		for column: Array in COLUMNS:
			var key: String=column[0]
			var words: String
			match key:
				"name": words=("你 · " if mine else "")+str(player.name)
				"job": words=player.job
				"whistle","bonus": words="+%d" % int(player.get(key,0))
				_: words=str(int(player.get(key,0)))
			var label:=cell(rows,column,words,16,tint)
			if key=="name": label.tooltip_text=player.name
			elif key!="job": label.add_theme_font_override("font",digits)
	scroll.custom_minimum_size=Vector2(600,clampf(lines.size()*30,45,166))
	scroll.scroll_vertical=0
