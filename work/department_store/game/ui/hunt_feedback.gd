extends Control

const Art := preload("res://ui/store_theme.gd")
const BEARINGS := {"前方":-PI/2,"右方":0.0,"后方":PI/2,"左方":PI}
var direction := ""
var sense_left := 0.0
var hit_left := 0.0
var finale_left := 0.0
var target_name := ""
var typeface := Art.font(["Microsoft YaHei UI","Noto Sans CJK SC"],700)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	reset()


func reset() -> void:
	sense_left = 0
	hit_left = 0
	finale_left = 0
	hide()
	set_process(false)


func appear() -> void:
	show()
	set_process(true)
	queue_redraw()


func sense(side: String) -> void:
	direction = side
	sense_left = 1.9
	appear()


func confirm(message: String) -> void:
	target_name = message
	hit_left = 1.4
	appear()


func finale() -> void:
	finale_left = 2.7
	appear()


func _process(delta: float) -> void:
	sense_left = maxf(0,sense_left-delta)
	hit_left = maxf(0,hit_left-delta)
	finale_left = maxf(0,finale_left-delta)
	if maxf(sense_left,maxf(hit_left,finale_left))<=0: reset()
	else: queue_redraw()


func caption(words: String, offset_y: float, px: int, colour: Color) -> void:
	var origin := Vector2(0,size.y*.5+offset_y)
	draw_string_outline(typeface,origin,words,HORIZONTAL_ALIGNMENT_CENTER,size.x,px,5,Color(0.09,.08,.07,colour.a*.88))
	draw_string(typeface,origin,words,HORIZONTAL_ALIGNMENT_CENTER,size.x,px,colour)


func _draw() -> void:
	var center := size*.5
	if sense_left>0:
		var red := Color("#ff5449")
		red.a = minf(1,sense_left*3)
		var radius := clampf(size.y*.16,52,125)
		if BEARINGS.has(direction):
			var angle: float = BEARINGS[direction]
			var tapered := PackedVector2Array()
			for i in 33:
				var t := i/32.0
				tapered.append(center+Vector2.from_angle(angle-.51+t*1.02)*(radius+10*sin(PI*t)))
			tapered.append(center+Vector2.from_angle(angle)*radius*.91)
			draw_colored_polygon(tapered,red)
		else:
			draw_arc(center,radius,0,TAU,64,red,3,true)
		caption("杀意感知　·　"+direction,65,19,red.lightened(.16))
	if hit_left>0:
		var gold := Color(1,.88,.53,minf(1,hit_left*4))
		for i in 4:
			var ray := Vector2.from_angle(PI/4+i*PI/2)
			draw_line(center+ray*8,center+ray*19,Color(.12,.10,.08,gold.a),5,true)
			draw_line(center+ray*8,center+ray*19,gold,3,true)
		caption(target_name,37,21,gold)
	if finale_left>0:
		caption("火 力 全 开",-65,30,Color(1,.76,.41,minf(1,finale_left*2)))
