extends Control

const Actor = preload("res://shop_actor.gd")
const SHELL_SPACING := 11
const Art = preload("res://ui/store_theme.gd")
var count:=-1
var infinite:=false
var reload:=0.0

func _ready() -> void:
	custom_minimum_size=Vector2(Actor.MAGAZINE*SHELL_SPACING+9,16)
	mouse_filter=Control.MOUSE_FILTER_IGNORE

func display(shells: int,full: bool,remaining:=0.0) -> void:
	if count!=shells or infinite!=full or reload!=remaining:
		reload=remaining
		count=shells
		infinite=full
		queue_redraw()

func _draw() -> void:
	if reload>0:
		draw_rect(Rect2(2,7,Actor.MAGAZINE*SHELL_SPACING-1,5),Art.GREEN)
		draw_rect(Rect2(2,7,(Actor.MAGAZINE*SHELL_SPACING-1)*(1-reload),5),Art.GOLD)
		return
	for i in Actor.MAGAZINE:
		var c:=Art.GOLD if infinite or i<count else Art.GREEN
		var x:=i*SHELL_SPACING+2
		draw_rect(Rect2(x,4,6,7),c)
		draw_arc(Vector2(x+3,4),3,PI,TAU,8,c,1.4,true)
		draw_rect(Rect2(x-1,12,8,2),c)
