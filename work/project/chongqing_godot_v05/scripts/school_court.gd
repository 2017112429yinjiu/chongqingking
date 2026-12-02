extends Node3D
## The game yard has its own local setting. Both sides of the door share one
## player, a level sill and a view through the opening in the normal scene.
const MODEL := "res://assets/school_court/school-court.glb"
const STAGE_HEIGHT := 8192.0
const PORTAL_LAYER := 1 << 18
const YARD_LAYER := 1 << 19
const GATE_HALF_WIDTH := 1.52
const PORTAL_SHADER := preload("res://scripts/school_court_view.gdshader")
var actor
var street: Node3D
var yard: Node3D
var gate_pose: Transform3D
var outside_view: MeshInstance3D
var inside_view: MeshInstance3D
var view: SubViewport
var eye: Camera3D
var crossings: Array[Dictionary] = []
var inside := false
var last_depth := 0.0
var tracking := false

func setup(explorer) -> void:
	actor = explorer
	var along := Vector2(2.12,1.70).normalized()
	var inward := Vector2(-along.y,along.x)
	var en := Vector2(89.55,188.28) - 4.72*along + 2.92*inward
	var forward := Vector3(-along.x,0,along.y)
	gate_pose = Transform3D(Basis.looking_at(forward,Vector3.UP),Vector3(en.x,43.011869+.445,-en.y))
	process_priority = 10
	process_physics_priority = 10

func _physics_process(_delta: float) -> void:
	if not actor or not actor.walking or not is_instance_valid(actor.body):
		tracking = false
		return
	var pos: Vector3 = actor.body.global_position
	inside = pos.y > STAGE_HEIGHT/2.0
	var local := to_gate(pos)
	if Vector2(local.x,local.z).length() > 37.0 or absf(local.y)>4.0:
		tracking = false
		return
	if not street:
		_install()
	var depth := -local.z
	if tracking and absf(local.x)<GATE_HALF_WIDTH-.09 and local.y>-.30 and local.y<2.17:
		var enter := not inside and last_depth<=0.0 and depth>0.0
		var leave := inside and last_depth>=0.0 and depth<0.0
		if enter or leave:
			var shift := Vector3.UP * (STAGE_HEIGHT if enter else -STAGE_HEIGHT)
			actor.body.global_position += shift
			actor.camera.global_position += shift
			actor.body.reset_physics_interpolation()
			actor.camera.reset_physics_interpolation()
			inside = enter
			crossings.append({"direction":"in" if enter else "out","tick":Engine.get_physics_frames(),
					"body":actor.body.get_instance_id(),"threshold_local":[local.x,local.y,depth]})
			if crossings.size()>16:crossings.pop_front()
	last_depth = depth
	tracking = true

func to_gate(position_world: Vector3) -> Vector3:
	if position_world.y>STAGE_HEIGHT/2.0:
		position_world.y -= STAGE_HEIGHT
	return gate_pose.affine_inverse()*position_world

func local_goal(across: float, depth: float, height: float=0.0) -> Vector3:
	return gate_pose*Vector3(across,height,-depth) + Vector3.UP*(STAGE_HEIGHT if inside else 0.0)

func _install() -> void:
	var model := load(MODEL) as PackedScene
	street = model.instantiate()
	street.name = "StreetGate"
	var street_campus := street.get_node("Campus")
	street.remove_child(street_campus)
	street_campus.free()
	street.transform = gate_pose
	add_child(street)
	yard = model.instantiate()
	yard.name = "OriginalGameCourtyard"
	yard.transform = gate_pose
	yard.position.y += STAGE_HEIGHT
	add_child(yard)
	for stage: Node3D in [street,yard]:
		for part: MeshInstance3D in stage.find_children("*","MeshInstance3D",true,false):
			if stage==yard:
				part.layers = YARD_LAYER
			if part.name=="BasketballHoopsAndNets":
				# The upright is collidable; fine mesh nets and painted court lines are decorative.
				for side in [-1,1]:
					var pole := CollisionShape3D.new()
					var shape := CylinderShape3D.new()
					shape.radius = .17
					shape.height = 2.8
					pole.shape = shape
					pole.position = Vector3(side*10.60,1.4,-13.1)
					_add_shape(part,pole)
			else:
				var collider := CollisionShape3D.new()
				var surface := part.mesh.create_trimesh_shape()
				surface.backface_collision = true
				collider.shape = surface
				_add_shape(part,collider)
	if DisplayServer.get_name()!="headless":
		_create_views()

func _add_shape(parent: Node3D, shape: CollisionShape3D) -> void:
	var body := StaticBody3D.new()
	body.collision_mask = 0
	parent.add_child(body)
	body.add_child(shape)

func _create_views() -> void:
	view = SubViewport.new()
	view.name = "ThroughTheOpening"
	view.world_3d = get_world_3d()
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	view.handle_input_locally = false
	view.transparent_bg = false
	view.positional_shadow_atlas_size = 0
	add_child(view)
	eye = Camera3D.new()
	eye.cull_mask = actor.camera.cull_mask & ~PORTAL_LAYER & ~actor.FIRST_PERSON_BODY_LAYER
	eye.far = 135.0
	view.add_child(eye)
	eye.current = true
	var screen := ShaderMaterial.new()
	screen.shader = PORTAL_SHADER
	screen.set_shader_parameter("gate_view",view.get_texture())
	outside_view = _make_plane(street,screen)
	inside_view = _make_plane(yard,screen)

func _make_plane(stage: Node3D, material: ShaderMaterial) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.size = Vector2(GATE_HALF_WIDTH*2.0,3.00)
	mesh.material = material
	var pane := MeshInstance3D.new()
	pane.mesh = mesh
	pane.position = Vector3(0,1.495,0)
	pane.layers = PORTAL_LAYER
	pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pane.ignore_occlusion_culling = true
	pane.hide()
	stage.add_child(pane)
	return pane

func _process(_delta: float) -> void:
	update_window()

func update_window() -> void:
	if not view:return
	var camera := get_viewport().get_camera_3d()
	if not camera:return
	var courtyard_view := camera.global_position.y>STAGE_HEIGHT/2.0
	var at := to_gate(camera.global_position)
	var toward_gate := gate_pose.basis.inverse()*(-camera.global_basis.z)
	var relevant: bool = actor.walking and absf(at.y)<5.0 and Vector2(at.x,at.z).length()<30.0
	var looking := toward_gate.z>.04 if courtyard_view else toward_gate.z<-.04
	var visible_side: bool = relevant and looking
	outside_view.visible = visible_side and not courtyard_view
	inside_view.visible = visible_side and courtyard_view
	if not visible_side:
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	var window_size := get_viewport().get_visible_rect().size
	var w := mini(600,int(window_size.x))
	var resolution := Vector2i(w,maxi(1,roundi(w*window_size.y/maxf(1.0,window_size.x))))
	if resolution!=view.size:view.size=resolution
	eye.cull_mask = (camera.cull_mask & ~PORTAL_LAYER & ~YARD_LAYER & ~actor.FIRST_PERSON_BODY_LAYER) if courtyard_view else YARD_LAYER
	eye.fov = camera.fov
	eye.keep_aspect = camera.keep_aspect
	eye.global_transform = camera.global_transform
	eye.global_position.y += -STAGE_HEIGHT if courtyard_view else STAGE_HEIGHT
	eye.near = camera.near
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
