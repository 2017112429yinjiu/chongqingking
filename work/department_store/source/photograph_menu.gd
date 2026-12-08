extends SceneTree

# Build the title still inside the shop. All pose and light changes belong to
# this capture scene; the published UI only loads the resulting photograph.
const Figure := preload("res://staff_figure.gd")
const TABLE := Vector3(-7.0,4.97,-4.8)
var camera: Camera3D
var shop: Node3D
var inspector: Figure
var miniature: Figure

func _initialize() -> void:
	call_deferred("capture")

func actor(mini: bool, at: Vector3, yaw: float) -> Figure:
	var person := Figure.new()
	shop.add_child(person)
	person.position=at
	person.rotation.y=deg_to_rad(yaw)
	person.build(mini)
	person.set_process(false)
	return person

func enamel() -> void:
	var ink := []
	for y in [.12,.15,.71,.74]:
		ink.append([Color("#d0ab60"),PackedVector2Array([Vector2(0,y),Vector2(1,y)])])
	# Five white dabs repeat the plum-blossom enamel on the actual tea flask.
	for centre: Vector2 in [Vector2(.46,.43),Vector2(.56,.52),Vector2(.49,.6)]:
		for j in 5:
			var tip := Vector2.from_angle(j*TAU/5)*.031
			ink.append([Color("#f2ddba"),PackedVector2Array([centre+tip*.45,centre+tip])])
	miniature.paint(Color("#923c31"),ink)

func lamp(at: Vector3, target: Vector3, tint: Color, energy: float, radius: float) -> void:
	var light := SpotLight3D.new()
	shop.add_child(light)
	light.position=at
	light.look_at(target)
	light.light_color=tint
	light.light_energy=energy
	light.light_specular=.38
	light.spot_range=radius
	light.spot_angle=49
	light.spot_angle_attenuation=.7
	light.light_size=.32
	light.shadow_enabled=true
	light.shadow_bias=.014

# Join the highlights across the facets of the spun enamel and metal. Keep
# the rolled lip and the print edges crisp when they meet at a hard angle.
func finish_tableware(prop: MeshInstance3D) -> void:
	var original:=prop.mesh
	var polished:=ArrayMesh.new()
	for s in original.get_surface_count():
		var arrays:=original.surface_get_arrays(s)
		var points: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var adjusted:=normals.duplicate()
		var shared: Dictionary={}
		for j in points.size():
			var key:=Vector3i((points[j]*10000).round())
			if not shared.has(key): shared[key]=[]
			if not shared[key].has(normals[j]): shared[key].append(normals[j])
		for j in points.size():
			var key:=Vector3i((points[j]*10000).round())
			var average:=Vector3.ZERO
			for normal: Vector3 in shared[key]:
				if normal.dot(normals[j])>.92: average+=normal
			if average.length_squared()>.01: adjusted[j]=average.normalized()
		arrays[Mesh.ARRAY_NORMAL]=adjusted
		polished.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		polished.surface_set_material(s,original.surface_get_material(s))
	prop.mesh=polished

func take(file: String, at: Vector3, target: Vector3, fov: float) -> Error:
	camera.position=TABLE+at
	camera.look_at(TABLE+target)
	camera.fov=fov
	var optics := CameraAttributesPractical.new()
	optics.dof_blur_far_enabled=true
	optics.dof_blur_far_distance=at.distance_to(Vector3(0,.23,0))+.28
	optics.dof_blur_far_transition=2.1
	optics.dof_blur_amount=.045
	camera.attributes=optics
	for i in 14: await RenderingServer.frame_post_draw
	var photo:=root.get_texture().get_image()
	return photo.save_jpg(file,.97)

func capture() -> void:
	var dest:=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(dest)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	shop=current_scene
	shop.get_node("HUD").hide()
	shop.layout.start_round(1205)
	var ware: MeshInstance3D
	for entry: Dictionary in shop.layout.placements:
		if entry.pool=="tea_tableware" and shop.layout.point(entry.position_m).distance_to(TABLE)<.01:
			ware=shop.find_child(entry.object,true,false) as MeshInstance3D
			break
	if not ware:
		push_error("The tea tableware was not found")
		quit(1)
		return
	finish_tableware(ware)
	camera=Camera3D.new()
	shop.add_child(camera)
	camera.current=true
	camera.near=.035
	root.msaa_3d=Viewport.MSAA_4X
	var env: Environment=shop.get_node("Environment").environment
	env.background_energy_multiplier=.38
	env.ambient_light_color=Color("#b6cbd2")
	env.ambient_light_energy=.18
	var sun: DirectionalLight3D=shop.get_node("Daylight")
	sun.light_energy=.33
	sun.light_color=Color("#f6d2a2")
	for child in shop.get_children():
		if child is SpotLight3D: child.light_energy*=.36
	lamp(TABLE+Vector3(1.8,2.2,-.9),TABLE,Color("#ffdcaa"),2.6,5.8)
	lamp(TABLE+Vector3(-1.1,1.1,.9),TABLE+Vector3(0,.19,0),Color("#d3e1dc"),.8,3.3)
	miniature=actor(true,TABLE+Vector3(.215,0,-.026),139)
	miniature.rotate_object_local(Vector3.BACK,deg_to_rad(7))
	for limb in miniature.limbs:
		if str(limb.name)=="ArmRight": limb.rotation.x=-.98
	inspector=actor(false,TABLE+Vector3(.20,-.77,-2.32),76)
	for limb in inspector.limbs:
		var side:=1.0 if str(limb.name).ends_with("Left") else -1.0
		limb.rotation.x=side*(.21 if str(limb.name).begins_with("Arm") else -.20)
	enamel()
	var result:=await take(dest.path_join("tea_counter.jpg"),Vector3(-.72,.55,1.52),Vector3(-.38,.215,-.17),38)
	if "--scout" in OS.get_cmdline_user_args():
		if result==OK: result=await take(dest.path_join("table_edge.jpg"),Vector3(-.7,.39,1.08),Vector3(-.32,.18,-.13),38)
		if result==OK: result=await take(dest.path_join("tea_room.jpg"),Vector3(-.78,.60,1.7),Vector3(-.51,.24,-.26),40)
	if result!=OK: push_error("Could not save the menu photograph in "+dest)
	quit(result)
