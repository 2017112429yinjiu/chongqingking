extends Control

const Art = preload("res://ui/store_theme.gd")
var occupation := ""
var uses := -1
var cooldown_ratio:=0.0
var active := true

func _ready() -> void:
	custom_minimum_size=Vector2(58,58)
	mouse_filter=Control.MOUSE_FILTER_IGNORE

func display(job: String,charges: int,available: bool) -> void:
	if occupation==job and uses==charges and active==available: return
	occupation=job
	uses=charges
	active=available
	queue_redraw()

func line(points: Array,c: Color) -> void:
	draw_polyline(PackedVector2Array(points),c,2.6,true)

func _draw() -> void:
	var c:=Art.GOLD if active else Art.MUTED.darkened(.28)
	var mid:=size*.5
	draw_set_transform(mid)
	draw_circle(Vector2.ZERO,26,Art.INK)
	draw_arc(Vector2.ZERO,24,-PI*.82,PI*.82,50,c,1.6,true)
	match occupation:
		"躲猫猫专家":
			draw_circle(Vector2(0,3),6,c)
			for v in [Vector2(-9,0),Vector2(-5,-7),Vector2(2,-8),Vector2(8,-4)]: draw_circle(v,2.8,c)
		"复制专家":
			draw_rect(Rect2(-10,-10,13,14),c,false,2)
			draw_rect(Rect2(-3,-4,13,14),c,false,2)
		"模型专家":
			line([Vector2(-10,-5),Vector2(0,-11),Vector2(10,-5),Vector2(0,1),Vector2(-10,-5),Vector2(-10,5),Vector2(0,11),Vector2(10,5),Vector2(10,-5)],c)
			draw_line(Vector2(0,1),Vector2(0,11),c,2,true)
		"伪装师":
			line([Vector2(-8,5),Vector2(6,-10),Vector2(10,-7),Vector2(-4,8)],c)
			draw_circle(Vector2(-8,8),4,c)
		"逃生专家":
			for x in [-6,3]: line([Vector2(x-4,-9),Vector2(x+4,0),Vector2(x-4,9)],c)
		"火力大师":
			draw_colored_polygon(PackedVector2Array([Vector2(2,-13),Vector2(-9,2),Vector2(-1,2),Vector2(-4,13),Vector2(10,-3),Vector2(2,-3)]),c)
		"验货员":
			draw_arc(Vector2(-2,-3),8,0,TAU,25,c,2.6,true)
			draw_line(Vector2(4,3),Vector2(12,11),c,3,true)
		"杀意感知":
			line([Vector2(-13,0),Vector2(-6,-6),Vector2(0,-8),Vector2(6,-6),Vector2(13,0),Vector2(6,6),Vector2(0,8),Vector2(-6,6),Vector2(-13,0)],c)
			draw_circle(Vector2.ZERO,3.7,c)
	if cooldown_ratio>0:
		draw_arc(Vector2.ZERO,26,-PI/2,-PI/2+TAU*cooldown_ratio,48,Art.GOLD,3,true)
	if uses>=0:
		for i in (2 if occupation=="复制专家" else 1):
			draw_circle(Vector2((i-.5)*8 if occupation=="复制专家" else 0,20),2.5,Art.GOLD if i<uses else Art.GREEN)
