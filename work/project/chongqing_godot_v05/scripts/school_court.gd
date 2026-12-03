extends Node3D
## One registered street, gate, courtyard and player. Crossing is measured at the masonry sill.
const MODEL := preload("res://assets/school_court/school-court.glb")
const STREET_SIDE := preload("res://assets/school_court/street-side-campus.glb")
const SITE := "res://assets/district_500/dec03-school-site.json"
const GATE_HALF_WIDTH := 1.52
var actor
var yard: Node3D
var gate_pose: Transform3D
var court_pose: Transform3D
var link: Array = []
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
	var centre: Array = site.court_origin_enu
	court_pose = Transform3D(Basis.IDENTITY,Vector3(centre[0],centre[2],-centre[1]))
	for point: Array in site.link_enu:
		link.append(Vector3(point[0],point[2],-point[1]))
	yard = MODEL.instantiate()
	yard.name = "OriginalGameCourtyard"
	add_child(yard)
	yard.get_node("Gateway").transform = gate_pose
	yard.get_node("Campus").transform = court_pose
	for part: MeshInstance3D in yard.find_children("*","MeshInstance3D",true,false):
		var body := StaticBody3D.new()
		body.name = "CourtyardCollision"
		body.collision_mask = 0
		part.add_child(body)
		if part.name == "BasketballHoopsAndNets":
			for side in [-1,1]:
				var pole := CylinderShape3D.new()
				pole.radius = .17
				pole.height = 2.8
				var shape := CollisionShape3D.new()
				shape.shape = pole
				shape.position = Vector3(side*10.60,1.4,-13.1)
				body.add_child(shape)
		else:
			var surface := part.mesh.create_trimesh_shape()
			surface.backface_collision = true
			var shape := CollisionShape3D.new()
			shape.shape = surface
			body.add_child(shape)
	install_street_side()
	process_physics_priority=10

func install_street_side() -> void:
	var frontage := STREET_SIDE.instantiate() as Node3D
	frontage.name = "StreetSideCampus"
	add_child(frontage)
	for mesh: MeshInstance3D in frontage.find_children("*", "MeshInstance3D", true, false):
		if str(mesh.name).begins_with("COL_") or mesh.name == "LowerYardBaskets":
			var body := StaticBody3D.new()
			body.name = "CampusSupport"
			body.collision_mask = 0
			var shape := CollisionShape3D.new()
			var surface := mesh.mesh.create_trimesh_shape()
			surface.backface_collision = true
			shape.shape = surface
			body.add_child(shape)
			mesh.add_child(body)

func to_gate(world: Vector3) -> Vector3:
	return gate_pose.affine_inverse()*world

func local_goal(across: float, depth: float, height: float=0.0) -> Vector3:
	return gate_pose*Vector3(across,height,-depth)

func court_goal(across: float, depth: float, height: float=0.0) -> Vector3:
	return court_pose*Vector3(across,height,-depth)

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
