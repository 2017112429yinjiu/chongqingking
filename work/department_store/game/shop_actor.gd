extends CharacterBody3D

const Catalog = preload("res://disguise_catalog.gd")
var peer_id: int
var form := ""
var job := ""
var hunter := false
var hp := 60
var points := 0.0
var survival := 0.0
var hit_by := {}
var captures := 0
var used := false
var locked := false
var facing := 0.0
var yaw := 0.0
var pitch := 0.0
var move_input := Vector2.ZERO
var jump := false
var held := false
var last_input := 0.0
var cooldown := 0.0
var tint := Color("#547866")
var extent := Vector3.ONE
var visual := Node3D.new()
var collider := CollisionShape3D.new()
var samples: Dictionary
var target_position := Vector3.ZERO
var strokes: Array = []
var paint_face: MeshInstance3D
var model_offset := Vector3.ZERO


func setup(id: int, library: Dictionary) -> void:
	peer_id = id
	samples = library
	add_child(visual)
	add_child(collider)
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = .25
	floor_constant_speed = true
	safe_margin = .001


static func block(parent: Node3D, location: Vector3, size_m: Vector3, color: Color) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	var geo := BoxMesh.new()
	geo.size = size_m
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	geo.material = mat
	part.mesh = geo
	part.position = location
	parent.add_child(part)
	return part


func dress(kind: String, color: Color) -> void:
	if form==kind and tint==color:
		return
	form = kind
	tint = color
	paint_face = null
	for child in visual.get_children():
		visual.remove_child(child)
		child.queue_free()
	if kind=="hunter" or kind=="mini":
		var figure := Node3D.new()
		visual.add_child(figure)
		block(figure,Vector3(0,1.02,0),Vector3(.46,.65,.28),color)
		block(figure,Vector3(0,1.52,0),Vector3(.29,.32,.27),Color("#ba9074"))
		block(figure,Vector3(0,1.665,-.035),Vector3(.32,.07,.35),color.darkened(.3))
		for sign_x in [-1,1]:
			block(figure,Vector3(sign_x*.13,.36,0),Vector3(.19,.72,.21),Color("#343c40"))
			block(figure,Vector3(sign_x*.295,1.04,-.02),Vector3(.125,.52,.18),color.darkened(.1))
		var factor := .1 if kind=="mini" else 1.0
		figure.scale = Vector3.ONE*factor
		var capsule := CapsuleShape3D.new()
		capsule.radius = .32*factor
		capsule.height = 1.72*factor
		collider.shape = capsule
		extent = Vector3(.64,1.72,.64)*factor
	else:
		var original: MeshInstance3D = samples[kind]
		var prop := MeshInstance3D.new()
		prop.mesh = original.mesh
		prop.basis = original.basis.orthonormalized()
		var bounds: AABB = prop.transform*prop.mesh.get_aabb()
		prop.position = -Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
		model_offset = prop.position-original.position
		visual.add_child(prop)
		extent = bounds.size
		var shape := BoxShape3D.new()
		shape.size = extent
		collider.shape = shape
	collider.position.y = extent.y/2
	set_strokes(strokes)


func set_strokes(lines: Array) -> void:
	strokes = lines
	if not is_instance_valid(paint_face) and (lines.is_empty() or form=="hunter"): return
	if not is_instance_valid(paint_face):
		paint_face = MeshInstance3D.new()
		var surface := QuadMesh.new()
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		paint_face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		surface.material = mat
		paint_face.mesh = surface
		visual.add_child(paint_face)
		if form=="mini":
			surface.size=Vector2(.041,.053)
			paint_face.position=Vector3(0,.103,.0142)
		else:
			var article: Dictionary = Catalog.ITEMS[form]
			surface.size=article.size
			paint_face.position=model_offset+article.face
			var normal: Vector3=article.get("normal",Vector3.BACK)
			if normal==Vector3.UP: paint_face.rotation.x=-PI/2
			elif normal==Vector3.RIGHT: paint_face.rotation.y=PI/2
	var im := Image.create(128,128,false,Image.FORMAT_RGBA8)
	im.fill(Color.TRANSPARENT)
	for stroke: Array in lines:
		var points: PackedVector2Array=stroke[1]
		var prev := points[0]*127
		for point in points:
			var at := point*127
			var steps := maxi(1,ceili(prev.distance_to(at)))
			for k in steps+1:
				var px := Vector2i(prev.lerp(at,float(k)/steps).round())
				im.fill_rect(Rect2i(px-Vector2i.ONE,Vector2i(3,3)).intersection(Rect2i(0,0,128,128)),stroke[0])
			prev=at
	paint_face.mesh.material.albedo_texture = ImageTexture.create_from_image(im)


func simulate(delta: float, allowed: bool) -> void:
	cooldown = maxf(0,cooldown-delta)
	last_input += delta
	if not allowed or hp<=0:
		move_input = Vector2.ZERO
		jump = false
		held = false
	if last_input>.65:
		move_input = Vector2.ZERO
		held = false
	var axis := Vector3(move_input.x,0,move_input.y).rotated(Vector3.UP,yaw)
	var speed := 4.1 if hunter else 3.55
	if locked:
		speed = 0
	velocity.x = axis.x*speed
	velocity.z = axis.z*speed
	if jump and is_on_floor() and not locked and allowed:
		velocity.y = 5.4
	else:
		velocity.y = minf(velocity.y,0) if is_on_floor() else velocity.y-16*delta
	jump = false
	var previous := position
	move_and_slide()
	# A flat-bottomed article can catch the millimetre seam between the stair
	# ramp and the landing. Clear only a low lip with headroom and a free step.
	var stride := axis*speed*delta
	if is_on_floor() and is_on_wall() and stride.length_squared()>.0001:
		var travelled := Vector2(position.x-previous.x,position.z-previous.z).length()
		if travelled<stride.length()*.2:
			var lift := Vector3.UP*.018
			var raised := global_transform.translated(lift)
			if not test_move(global_transform,lift) and not test_move(raised,stride):
				move_and_collide(lift)
				move_and_collide(stride)
				move_and_collide(-lift)
	rotation.y = yaw if hunter else facing


func snapshot() -> Array:
	return [peer_id,position,rotation.y,yaw,pitch,form,tint,hp,locked]
