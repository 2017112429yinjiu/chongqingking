extends Control

signal picked(hue: float,saturation: float)
var hsv:=Vector3(0,0,1)
var disc:=ColorRect.new()

func _ready() -> void:
	custom_minimum_size=Vector2(132,132)
	mouse_default_cursor_shape=Control.CURSOR_CROSS
	disc.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	disc.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var shader:=Shader.new()
	shader.code="""shader_type canvas_item;
	uniform float value = 1.0;
	void fragment(){
		vec2 p=2.0*UV-1.0;
		float h=atan(p.y,p.x)/6.2831853;
		float s=length(p);
		vec3 rgb=clamp(abs(fract(h+vec3(0.0,0.666667,0.333333))*6.0-3.0)-1.0,0.0,1.0);
		COLOR=vec4(value*mix(vec3(1.0),rgb,min(1.0,s)),1.0-smoothstep(0.98,1.0,s));
	}"""
	var ink:=ShaderMaterial.new()
	ink.shader=shader
	disc.material=ink
	add_child(disc)
	disc.show_behind_parent=true
	refresh(hsv)

func refresh(color: Vector3) -> void:
	hsv=color
	if disc.material: disc.material.set_shader_parameter("value",color.z)
	queue_redraw()

func _draw() -> void:
	var pt:=size*.5+Vector2.from_angle(hsv.x*TAU)*size*.5*hsv.y
	draw_arc(pt,5.5,0,TAU,28,Color("#172c28"),3,true)
	draw_arc(pt,5.5,0,TAU,28,Color.WHITE,1.5,true)

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed or event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		var p: Vector2=event.position/(size*.5)-Vector2.ONE
		picked.emit(fposmod(p.angle()/TAU,1.0),minf(1,p.length()))
		accept_event()
