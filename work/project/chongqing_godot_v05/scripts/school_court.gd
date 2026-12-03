extends Node3D
## One registered street, gate, courtyard and player. Crossing is measured at the masonry sill.
const MODEL := preload("res://assets/school_court/school-court.glb")
const CAMPUS := preload("res://assets/school_court/one-campus.glb")
const SITE := "res://assets/school_court/one-campus.json"
const GATE_HALF_WIDTH := 1.52
var actor
var yard: Node3D
var gate_pose: Transform3D
var court_pose: Transform3D
var pitch_tip: Vector2
var transverse: Vector2
var link: Array = []
var field_approach: Array = []
var gallery_walk: Array = []
var gallery_focus: Vector3
var field_centre: Vector2
var field_across: Vector2
var field_long: Vector2
var field_length: float
var crossings: Array[Dictionary] = []
var inside := false
var last_position := Vector3.ZERO
var tracking := false

func setup(explorer) -> void:
	actor = explorer
	var site: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SITE))
	var along := Vector2(2.12,1.70).normalized()
	var inward := Vector2(-along.y,along.x)
	var en := Vector2(89.55,188.28) - 4.72*along + 2.92*inward
	gate_pose = Transform3D(Basis.looking_at(Vector3(-along.x,0,along.y),Vector3.UP),Vector3(en.x,43.456869,-en.y))
	var centre: Array = site.goal_frame_enu
	court_pose = Transform3D(Basis.IDENTITY,Vector3(centre[0],centre[2],-centre[1]))
	pitch_tip=Vector2(site.pitch_tip_en[0],site.pitch_tip_en[1])
	transverse=Vector2(site.transverse_axis_en[0],site.transverse_axis_en[1])
	field_centre = Vector2(site.field_centre_en[0],site.field_centre_en[1])
	field_across = Vector2(site.field_across_en[0],site.field_across_en[1])
	field_long = Vector2(site.field_long_en[0],site.field_long_en[1])
	field_length = site.field_length_m
	gallery_focus = Vector3(site.gallery_look_enu[0],site.gallery_look_enu[2],-site.gallery_look_enu[1])
	for q: Array in site.route_to_field_en:
		field_approach.append(Vector3(q[0],site.playing_floor_m,-q[1]))
	for q: Array in site.route_to_gallery_en:
		gallery_walk.append(Vector3(q[0],site.playing_floor_m,-q[1]))
	for point: Array in site.link_enu:
		link.append(Vector3(point[0],point[2],-point[1]))
	yard = Node3D.new()
	yard.name = "OriginalGameCourtyard"
	add_child(yard)
	var source := MODEL.instantiate() as Node3D
	var gate := source.get_node("Gateway") as Node3D
	source.remove_child(gate)
	source.free()
	yard.add_child(gate)
	gate.transform = gate_pose
	var campus := CAMPUS.instantiate() as Node3D
	campus.name = "Campus"
	yard.add_child(campus)
	for part: MeshInstance3D in yard.find_children("*","MeshInstance3D",true,false):
		if part.name in ["CourtGardenAndBenches","AcademicRoofAndRainwater"]:
			continue
		var body := StaticBody3D.new()
		body.name = "CourtyardCollision"
		body.collision_mask = 0
		var surface := part.mesh.create_trimesh_shape()
		surface.backface_collision = true
		var shape := CollisionShape3D.new()
		shape.shape = surface
		body.add_child(shape)
		part.add_child(body)
	process_physics_priority=10

func to_gate(world: Vector3) -> Vector3:
	return gate_pose.affine_inverse()*world

func local_goal(across: float, depth: float, height: float=0.0) -> Vector3:
	return gate_pose*Vector3(across,height,-depth)

func court_goal(across: float, depth: float, height: float=0.0) -> Vector3:
	# Metres across the field and along its centre line from its streetward baseline.
	var en := field_centre + across*field_across + (depth-field_length/2.)*field_long
	return Vector3(en.x,court_pose.origin.y+height,-en.y)

func _physics_process(_delta: float) -> void:
	if not actor.walking or not is_instance_valid(actor.body):
		tracking=false
		return
	var here := to_gate(actor.body.global_position)
	if tracking and absf(here.z-last_position.z)<.48 and absf(here.x)<GATE_HALF_WIDTH-.09 and here.y>-.35 and here.y<2.25:
		var entered := last_position.z>=0.0 and here.z<0.0
		var left := last_position.z<=0.0 and here.z>0.0
		if entered or left:
			inside = entered
			crossings.append({"direction":"in" if entered else "out","tick":Engine.get_physics_frames(),
					"body":actor.body.get_instance_id(),"threshold_local":[here.x,here.y,-here.z]})
			if crossings.size()>16:crossings.pop_front()
	last_position=here
	tracking=true
