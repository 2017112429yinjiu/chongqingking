extends Control

const Art = preload("res://ui/store_theme.gd")
var frenzy:=false
var fist:=false
var time:=0.0

func _ready() -> void:
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hide()

func update_sight(aiming: bool,full: bool,melee: bool) -> void:
	visible=aiming
	set_process(aiming and full)
	if frenzy!=full or fist!=melee:
		frenzy=full
		fist=melee
		queue_redraw()

func _process(delta: float) -> void:
	time=fmod(time+delta,120)
	queue_redraw()

func _draw() -> void:
	var mid:=size*.5
	draw_circle(mid,2.1,Art.PAPER)
	if not fist:
		for i in 4:
			var a:=i*PI/2
			draw_arc(mid,12,a-.30,a+.30,8,Color("#1b2925"),3.6,true)
			draw_arc(mid,12,a-.30,a+.30,8,Art.PAPER,1.6,true)
	if not frenzy: return
	for i in 48:
		var ray:=Vector2.from_angle(TAU*i/48+.017*sin(i*2.3))
		var edge:=ray*minf(mid.x/maxf(.001,absf(ray.x)),mid.y/maxf(.001,absf(ray.y)))
		var pulse:=fposmod(time*1.35+i*.618,1)
		var outer:=mid+edge*(1.04-pulse*.055)
		var inner:=mid+edge*(.94-pulse*(.065+.047*sin(i*1.7)))
		var width:=ray.orthogonal()*(1.3 if i%3 else 2.8)
		var c:=Art.GOLD if i%3 else Art.RED
		c.a=.12+.24*sin(PI*pulse)
		draw_colored_polygon(PackedVector2Array([outer-width,outer+width,inner]),c)
