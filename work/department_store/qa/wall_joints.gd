extends SceneTree

# The walkthrough has simple solid boxes behind the facade. Probe the imported
# render triangles separately so a collider cannot conceal a visible slit.
const BOOTH := 2
const RECEIVING := 4
const WASH := 8
const COLUMNS := 16
const FACADE := 32
var space: PhysicsDirectSpaceState3D
var result := {}
var failed := false


func _initialize() -> void:
	call_deferred("run")


func install_mesh_probe(instance: MeshInstance3D, layer: int) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	var collider := CollisionShape3D.new()
	var faces := instance.mesh.create_trimesh_shape()
	faces.backface_collision = true
	collider.shape = faces
	body.add_child(collider)
	instance.add_child(body)


func hit(a: Vector3, b: Vector3, layer: int) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(a, b, layer)
	# A probe at a T-junction can start inside the solid cross wall.
	query.hit_from_inside = true
	return space.intersect_ray(query)


func section(label: String, p: Vector3, normal: Vector3, layer: int, solid := true) -> void:
	if not result.has(label):
		result[label] = {"rays": 0, "misses": 0}
	for mask in [layer, 1]:
		for direction in [-1.0, 1.0]:
			var offset := normal * float(direction) * .22
			var found := not hit(p - offset, p + offset, mask).is_empty()
			result[label].rays += 1
			if found != solid:
				result[label].misses += 1
				failed = true
				if not result[label].has("first_mismatch"):
					result[label].first_mismatch = [str(p), mask]


func run() -> void:
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	space = current_scene.get_world_3d().direct_space_state
	for node in current_scene.get_node("Whitebox").find_children("*", "MeshInstance3D", true, false):
		var name_text := str(node.name)
		var layer := 0
		if name_text.begins_with("Duty booth walls"):
			layer = BOOTH
		elif name_text.begins_with("Receiving partitions"):
			layer = RECEIVING
		elif name_text.begins_with("Tea room and wash room partitions"):
			layer = WASH
		elif name_text.begins_with("Column grid"):
			layer = COLUMNS
		elif name_text in ["Low street ground", "Low street upper", "High street ground", "High street upper"] or name_text.begins_with("West end ") or name_text.begins_with("East end "):
			layer = FACADE
		if layer:
			install_mesh_probe(node, layer)
	await physics_frame
	await physics_frame
	var gaps := {}
	for height in [.5, 1.63]:
		var face := hit(Vector3(-24.8,height,11.45), Vector3(-24.8,height,12.3), FACADE)
		var end := hit(Vector3(-24.8,height,12.3), Vector3(-24.8,height,10.8), BOOTH)
		if face.is_empty() or end.is_empty():
			push_error("Measurement surfaces missing at " + str(height))
			quit(2)
			return
		gaps[str(height)] = snappedf(maxf(0, face.position.z - end.position.z), .001)
		if gaps[str(height)] > .001:
			failed = true
	# Sample both window runs up to the facade, the junction at the back,
	# the strip above the window frame, and the clear central doorway.
	for i in range(186):
		var z := lerpf(5.12, 11.97, i/185.0)
		for h in [.015, .50, .975, 1.63, 2.695, 2.735, 2.76, 3.67, 3.93]:
			var doorway: bool = z > 7.825 and z < 8.725 and h < 2.7
			section("booth front and doorway", Vector3(-24.8,h,z), Vector3.RIGHT, BOOTH, not doorway)
	for x in [-31.97, -31.76, -31.55, -29.4, -25.1]:
		for h in [.015, 1.63, 3.79, 3.93]:
			section("booth return", Vector3(x,h,5.1), Vector3.BACK, BOOTH)
	for x in [13.0, 22.0]:
		for z in [11.88, 11.94, 11.97]:
			for h in [.3, 1.63, 3.92]:
				section("receiving wall ends", Vector3(x,h,z), Vector3.RIGHT, RECEIVING)
	for h in [.3, 1.63, 3.92]:
		section("receiving wall ends", Vector3(13,h,-11.97), Vector3.RIGHT, RECEIVING)
	for x in [13.0, 22.4]:
		for z in [5.0, 10.0, 11.95, 11.97]:
			for h in [4.23, 5.83, 8.17, 8.38]:
				section("washroom walls", Vector3(x,h,z), Vector3.RIGHT, WASH)
	for x in [13.15, 17.7, 22.22]:
		section("washroom walls", Vector3(x,8.38,3.8), Vector3.BACK, WASH)
	for x in [-16, -8, 0, 8]:
		for z in [1.78, -9.7]:
			section("column heads", Vector3(x,8.36,z), Vector3.RIGHT * 2, COLUMNS)
	# Check both sides of each facade bay at its sill, piers, head,
	# and slab line. Include glass in the render mesh layer.
	for floor_height in [0.0, 4.2]:
		for local_height in [.012, .675, .685, .915, .925, 1.63, 3.545, 3.555, 4.19]:
			var h: float = floor_height + local_height
			for side in [-1.0, 1.0]:
				for offset in [-1.99, -1.79, -1.77, 0.0, 1.77, 1.79, 1.99]:
					for x in range(-30,32,4):
						section("exterior wall bays", Vector3(x+offset,h,side*12), Vector3.BACK, FACADE)
					for z in range(-10,12,4):
						section("exterior wall bays", Vector3(side*32,h,z+offset), Vector3.RIGHT, FACADE)
	var output := OS.get_cmdline_user_args()[0]
	var file := FileAccess.open(output.path_join("wall_joints.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify({"gap_metres_by_height":gaps, "sections":result}, "  "))
	file.close()
	print("Wall joints: ", gaps, ", failed=", failed)
	quit(1 if failed else 0)
