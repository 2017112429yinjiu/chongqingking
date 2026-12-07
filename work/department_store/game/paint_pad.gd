extends Control

signal completed(points: PackedVector2Array)
const PALETTE := [Color("#f3e6ca"),Color("#ad4439"),Color("#385c49"),Color("#355c88"),Color("#b9883f"),Color("#343632")]
var pen := Color("#f3e6ca")
var base := Color("#ede9dc")
var path := PackedVector2Array()
var strokes := []
var dragging := false


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		dragging=event.pressed
		if dragging:
			path=PackedVector2Array([(event.position/size).clamp(Vector2.ZERO,Vector2.ONE)])
		elif not path.is_empty():
			completed.emit(path)
			path=PackedVector2Array()
		accept_event()
	elif event is InputEventMouseMotion and dragging and path.size()<96:
		var point: Vector2=(event.position/size).clamp(Vector2.ZERO,Vector2.ONE)
		if point.distance_to(path[-1])>.009: path.append(point)
		accept_event()
	queue_redraw()


func line(points: PackedVector2Array, color: Color) -> void:
	if points.is_empty(): return
	draw_circle(points[0]*size,2.5,color)
	for i in range(1,points.size()):
		draw_line(points[i-1]*size,points[i]*size,color,4.5,true)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),base)
	for fraction: float in [.25,.5,.75]:
		draw_dashed_line(Vector2(size.x*fraction,0),Vector2(size.x*fraction,size.y),Color(0,0,0,.18),1,4)
	for stroke in strokes: line(stroke[1],stroke[0])
	line(path,pen)
