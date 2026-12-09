extends Node3D

const MODEL=preload("res://shop_staff.glb")
const MINI_SCALE:=.2
const IVORY:=Color("#ede9dc")
var weapon: Node3D
var skin:=StandardMaterial3D.new()
var limbs: Array[MeshInstance3D]=[]
var swing:=0.0
var phase:=0.0
var previous:=Vector3.ZERO


func build(mini: bool) -> void:
	var model:=MODEL.instantiate()
	add_child(model)
	scale=Vector3.ONE*(MINI_SCALE if mini else 1.0)
	skin.roughness=.49
	skin.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	for part: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		var uniform:=str(part.name).begins_with("Inspector") or str(part.name).begins_with("Shoe")
		part.visible=not mini or not uniform
		if not uniform and mini: part.material_override=skin
		if str(part.name).begins_with("Arm") or str(part.name).begins_with("Leg") or str(part.name).begins_with("Shoe"):
			limbs.append(part)
		if not mini and part.name==&"ArmRight":
			weapon = preload("res://scattergun.glb").instantiate() as Node3D
			part.add_child(weapon)
			weapon.position = Vector3(.067,-.397,-.145)
	previous=global_position


func _process(delta: float) -> void:
	var dx:=global_position-previous
	previous=global_position
	var distance:=Vector2(dx.x,dx.z).length()
	var walking:=distance>.0003 and distance<.7
	swing=move_toward(swing,1 if walking else 0,delta*10)
	if walking: phase=fmod(phase+distance*5.4,TAU)
	for part in limbs:
		var sign_x:=1 if str(part.name).ends_with("Left") else -1
		if str(part.name).begins_with("Arm"): sign_x=-sign_x
		part.rotation.x=sin(phase)*swing*.37*sign_x
		if part.name==&"ArmRight" and part.get_child_count()>0:
			part.rotation.x = .70+sin(phase)*swing*.12


func paint(colour: Color, strokes: Array) -> void:
	skin.albedo_color=colour if strokes.is_empty() else Color.WHITE
	if strokes.is_empty():
		skin.albedo_texture=null
		return
	var im:=Image.create(256,256,false,Image.FORMAT_RGB8)
	im.fill(colour)
	for stroke: Array in strokes:
		var points: PackedVector2Array=stroke[1]
		var last:=points[0]*255
		for point in points:
			var at:=point*255
			var steps:=maxi(1,ceili(last.distance_to(at)))
			for k in steps+1:
				var px:=Vector2i(last.lerp(at,float(k)/steps).round())
				for row in range(-3,4):
					var half:=floori(sqrt(9-row*row))
					for column in range(-half,half+1):
						im.set_pixel(posmod(px.x+column,256),clampi(px.y+row,0,255),stroke[0])
			last=at
	im.generate_mipmaps()
	skin.albedo_texture=ImageTexture.create_from_image(im)
