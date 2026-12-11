extends Control
## Marks drawn at the current canvas resolution for the title and result.
var seal := false

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(68,66)

func _draw() -> void:
	var ink := Color("#f1dec1") if not seal else Color("#9e4438")
	draw_set_transform(size * 0.5, -0.10 if seal else 0.0)
	if seal:
		draw_arc(Vector2.ZERO,26,0,TAU,64,ink,2,true)
		draw_arc(Vector2.ZERO,22,0,TAU,56,ink,1,true)
		draw_polyline(PackedVector2Array([Vector2(-11,1),Vector2(-4,8),Vector2(12,-9)]),ink,4,true)
		return
	draw_polyline(PackedVector2Array([Vector2(-24,19),Vector2(-18,19),Vector2(-18,-1),Vector2(18,-1),Vector2(18,19),Vector2(24,19)]),ink,2,true)
	draw_polyline(PackedVector2Array([Vector2(-25,-4),Vector2(-17,-16),Vector2(17,-16),Vector2(25,-4),Vector2(-25,-4)]),ink,2,true)
	for x in [-10,0,10]: draw_line(Vector2(x,-15),Vector2(x*1.35,-5),ink,1.5,true)
	draw_line(Vector2(-6,18),Vector2(-6,4),ink,2,true)
	draw_line(Vector2(-6,4),Vector2(11,4),ink,2,true)
	draw_line(Vector2(-25,23),Vector2(25,23),ink,2,true)
