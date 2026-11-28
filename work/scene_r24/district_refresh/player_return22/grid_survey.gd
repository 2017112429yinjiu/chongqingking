extends SceneTree

const Inventory := preload("../../map_review/inventory.gd")

func _initialize() -> void:
	call_deferred("survey")

func write_record(dir: String, file: String, value: Variant) -> void:
	var output := FileAccess.open(dir.path_join(file), FileAccess.WRITE)
	assert(output != null)
	output.store_string(JSON.stringify(value))

func survey() -> void:
	var dir := OS.get_environment("CQ_QA_DIR")
	assert(not dir.is_empty())
	DirAccess.make_dir_recursive_absolute(dir)
	var scene := load("res://first_shift.tscn").instantiate() as Node3D
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	for i in 12:
		await physics_frame
	var inventory := Inventory.new()
	var geometry := inventory.collect(scene)
	write_record(dir, "geometry.json", geometry)
	var space := scene.get_world_3d().direct_space_state
	var cells := []
	for north in range(-250, 250, 100):
		for east in range(-250, 250, 100):
			var samples := []
			for n in range(north+5, north+100, 10):
				for e in range(east+5, east+100, 10):
					var layers := []
					var top := Vector3(e, 360, -n)
					for step in 16:
						var cast := PhysicsRayQueryParameters3D.create(top, Vector3(e,-65,-n), 1)
						cast.hit_back_faces = true
						var hit := space.intersect_ray(cast)
						if hit.is_empty():
							break
						var point: Vector3 = hit.position
						layers.append([snappedf(point.y, .001), str(scene.get_path_to(hit.collider)), inventory.xyz(hit.normal)])
						top = point - Vector3.UP*.075
						if top.y < -64.9:
							break
					samples.append([e,n,layers])
			cells.append({"southwest_en":[east,north],"samples":samples})
	write_record(dir, "layers.json", {"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,
		"grid_m":100,"sample_spacing_m":10,"columns":2500,"cells":cells})
	print("GRID_SURVEY ", geometry.nodes.size(), " instances ",cells.size()," cells")
	quit()
