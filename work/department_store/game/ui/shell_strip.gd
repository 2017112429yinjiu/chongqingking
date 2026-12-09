extends Control

const Art = preload("res://ui/store_theme.gd")
var count:=-1
var infinite:=false

func _ready() -> void:
	custom_minimum_size=Vector2(142,16)
	mouse_filter=Control.MOUSE_FILTER_IGNORE

func display(shells: int,full: bool) -> void:
	if count!=shells or infinite!=full:
		count=shells
		infinite=full
		queue_redraw()

func _draw() -> void:
	for i in 12:
		var c:=Art.GOLD if infinite or i<count else Art.GREEN
		var x:=i*11+2
		draw_rect(Rect2(x,4,6,7),c)
		draw_arc(Vector2(x+3,4),3,PI,TAU,8,c,1.4,true)
		draw_rect(Rect2(x-1,12,8,2),c)
