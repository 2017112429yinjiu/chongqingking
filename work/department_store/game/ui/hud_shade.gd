extends Control

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _draw() -> void:
	fade(0, size.y * .19)
	fade(size.y, size.y * .76)

func fade(edge: float, inner: float) -> void:
	var dark := Color("#0b211ec7")
	var clear := Color(dark,0.0)
	draw_polygon(PackedVector2Array([Vector2(0,edge),Vector2(size.x,edge),Vector2(size.x,inner),Vector2(0,inner)]),PackedColorArray([dark,dark,clear,clear]))
