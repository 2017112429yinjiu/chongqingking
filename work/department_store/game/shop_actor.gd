extends CharacterBody3D

const Catalog = preload("res://disguise_catalog.gd")
var peer_id: int
var form := ""
var job := ""
var hunter := false
const SHELLS := 36
const MAGAZINE := 6
const RELOAD_TIME := 2.0
const CAT_SIZE := .70
var ammo := MAGAZINE
var reserve := SHELLS-MAGAZINE
var reload_left := 0.0
var skill_left := 0.0
var close_distance := 0.0
var close_points := 0
var pose := 0
var whistle_points := 0
var whistle_score_at_remaining := INF
var air_jump := false
var gun_out := true
var hp := 60
var points := 0.0
var survival := 0.0
var captures := 0
var used := false
var copy_count := 0
var audit_left := 0.0
var audit_keys := PackedStringArray()
var locked := false
var facing := 0.0
var yaw := 0.0
var pitch := 0.0
var move_input := Vector2.ZERO
var jump := false
var held := false
var sprinting := false
var stride_distance := 0.0
var left_foot := false
var last_input := 0.0
var cooldown := 0.0
var base_finish:=preload("res://body_ink.gd").DEFAULT_FINISH
var tint := Color("#547866")
var extent := Vector3.ONE
var visual := Node3D.new()
var collider := CollisionShape3D.new()
var samples: Dictionary
var target_position := Vector3.ZERO
var step_end := Vector3.ZERO
var step_motion := Vector3.ZERO
var strokes: Array = []
const Figure=preload("res://staff_figure.gd")
var figure: Figure
const ShopCat=preload("res://shop_cat.gd")
var cat: ShopCat
var audit_lamp: OmniLight3D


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
	if form==kind:
		if kind=="mini" and tint!=color:
			tint=color
			figure.paint(tint,strokes,base_finish)
		return
	form = kind
	pose=0
	tint = color
	figure=null
	cat=null
	strokes=[]
	for child in visual.get_children():
		visual.remove_child(child)
		child.queue_free()
	if kind=="hunter" or kind=="mini":
		figure=Figure.new()
		visual.add_child(figure)
		figure.build(kind=="mini")
		if kind=="hunter":
			audit_lamp=OmniLight3D.new()
			visual.add_child(audit_lamp)
			audit_lamp.position=Vector3(.23,1.32,-.38)
			audit_lamp.light_color=Color("#ffd987")
			audit_lamp.omni_range=2.8
			audit_lamp.light_energy=1.7
			audit_lamp.hide()
		var factor := Figure.MINI_SCALE if kind=="mini" else 1.0
		var capsule := CapsuleShape3D.new()
		capsule.radius = .32*factor
		capsule.height = 1.72*factor
		collider.shape = capsule
		extent = Vector3(.64,1.72,.64)*factor
	elif kind=="cat":
		cat=ShopCat.new()
		cat.scale=Vector3.ONE*CAT_SIZE
		visual.add_child(cat)
		extent=Vector3(.35,.62,.68)*CAT_SIZE
		var shape:=BoxShape3D.new()
		shape.size=extent
		collider.shape=shape
	else:
		var original: MeshInstance3D = samples[kind]
		var prop := MeshInstance3D.new()
		prop.mesh = original.mesh
		prop.basis = original.basis.orthonormalized()
		var bounds: AABB = prop.transform*prop.mesh.get_aabb()
		prop.position = -Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
		visual.add_child(prop)
		extent = bounds.size
		var shape := BoxShape3D.new()
		shape.size = extent
		collider.shape = shape
	collider.position.y = extent.y/2
	set_strokes(strokes)


func is_mini_painter(role: String) -> bool:
	return role=="伪装师" and form=="mini" and not hunter and hp>0

func may_paint(role: String) -> bool:
	return locked and is_mini_painter(role)


func set_strokes(lines: Array) -> void:
	if form!="mini": return
	strokes=lines
	figure.paint(tint,lines,base_finish)


func simulate(delta: float, allowed: bool) -> void:
	cooldown = maxf(0,cooldown-delta)
	if allowed: skill_left=maxf(0,skill_left-delta)
	last_input += delta
	if not allowed or hp<=0:
		move_input = Vector2.ZERO
		jump = false
		held = false
	if last_input>.65:
		move_input = Vector2.ZERO
		held = false
	if not allowed or last_input>.65: sprinting = false
	var axis := Vector3(move_input.x,0,move_input.y).rotated(Vector3.UP,yaw)
	var speed := 5.0 if hunter else 3.55
	if form=="cat": speed *= 1.56
	if sprinting: speed *= 1.5
	if locked:
		velocity=Vector3.ZERO
		jump=false
		step_motion=Vector3.ZERO
		step_end=position
		if cat: cat.set_motion(0,0,true)
		return
	velocity.x=axis.x*speed
	velocity.z=axis.z*speed
	if is_on_floor(): air_jump=true
	if jump and (is_on_floor() or air_jump) and not locked and allowed:
		if not is_on_floor(): air_jump=false
		velocity.y = 5.4*sqrt(1.5) if form=="cat" else 5.4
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
	if form=="cat" and axis.length_squared()>.01 and not locked:
		facing=lerp_angle(facing,atan2(-axis.x,-axis.z),minf(1,delta*16))
	rotation.y = yaw if hunter else facing
	step_end=position
	step_motion=position-previous
	if cat:
		cat.set_motion(Vector2(step_motion.x,step_motion.z).length()/delta,velocity.y,is_on_floor())


func smooth_host_pose(fraction: float) -> void:
	var offset:=Vector3.ZERO
	if position.is_equal_approx(step_end):
		offset=step_motion*(fraction-1.0)
	visual.position=basis.inverse()*offset


# Both directions of the wire format use this order. A format change must also
# change the LAN version checked when a client joins.
enum Field {
	ID, POSITION, ROTATION_Y, YAW, PITCH, FORM, TINT, HP, LOCKED, AUDIT_LEFT,
	AMMO, AIR_JUMP, CLOSE_POINTS, WHISTLE_POINTS, GUN_OUT, CAT_MOTION,
	RESERVE, RELOAD_LEFT, SKILL_LEFT, POSE, BASE_FINISH, COUNT
}

func snapshot() -> Array:
	var frame: Array=[]
	frame.resize(Field.COUNT)
	frame[Field.ID] = peer_id
	frame[Field.POSITION] = position
	frame[Field.ROTATION_Y] = rotation.y
	frame[Field.YAW] = yaw
	frame[Field.PITCH] = pitch
	frame[Field.FORM] = form
	frame[Field.TINT] = tint
	frame[Field.HP] = hp
	frame[Field.LOCKED] = locked
	frame[Field.AUDIT_LEFT] = audit_left
	frame[Field.AMMO] = ammo
	frame[Field.AIR_JUMP] = air_jump
	frame[Field.CLOSE_POINTS] = close_points
	frame[Field.WHISTLE_POINTS] = whistle_points
	frame[Field.GUN_OUT] = gun_out
	frame[Field.CAT_MOTION] = cat.motion if cat else Vector3.ZERO
	frame[Field.RESERVE] = reserve
	frame[Field.RELOAD_LEFT] = reload_left
	frame[Field.SKILL_LEFT] = skill_left
	frame[Field.POSE] = pose
	frame[Field.BASE_FINISH] = base_finish
	return frame

func apply_snapshot(frame: Array, fresh: bool, cat_time: float, interval: float) -> void:
	var finish_changed: bool=base_finish!=frame[Field.BASE_FINISH]
	base_finish=frame[Field.BASE_FINISH]
	dress(frame[Field.FORM],frame[Field.TINT])
	if finish_changed and form=="mini": figure.paint(tint,strokes,base_finish)
	target_position=frame[Field.POSITION]
	if fresh or position.distance_to(target_position)>3: position=target_position
	rotation.y = frame[Field.ROTATION_Y]
	yaw = frame[Field.YAW]
	pitch = frame[Field.PITCH]
	hp = frame[Field.HP]
	locked = frame[Field.LOCKED]
	audit_left = frame[Field.AUDIT_LEFT]
	ammo = frame[Field.AMMO]
	air_jump = frame[Field.AIR_JUMP]
	close_points = frame[Field.CLOSE_POINTS]
	whistle_points = frame[Field.WHISTLE_POINTS]
	gun_out = frame[Field.GUN_OUT]
	reserve = frame[Field.RESERVE]
	reload_left = frame[Field.RELOAD_LEFT]
	skill_left = frame[Field.SKILL_LEFT]
	hunter = form=="hunter"
	collision_layer = 2 if hp>0 else 0
	visible = hp>0
	if pose!=frame[Field.POSE]: set_pose(frame[Field.POSE])
	if cat:
		var motion: Vector3=frame[Field.CAT_MOTION]
		cat.set_motion(motion.x,motion.y,motion.z>0)
		cat.set_attention(cat_time,peer_id,rotation.y,yaw,pitch,interval)

func reload_magazine() -> void:
	var count:=mini(MAGAZINE-ammo,reserve)
	ammo+=count
	reserve-=count
	reload_left=0

func set_pose(index: int) -> void:
	if form!="mini": return
	pose=index
	figure.pose=index
	var bounds: Array[Vector3]=[Vector3(.64,1.72,.64),Vector3(.75,1.08,.72),Vector3(.70,.52,1.72)]
	extent=bounds[pose]*Figure.MINI_SCALE
	var box:=BoxShape3D.new()
	box.size=extent
	collider.shape=box
	collider.position=Vector3.UP*extent.y*.5
