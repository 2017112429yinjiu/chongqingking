extends "survey.gd"
## Compare original buildings and trees in the normal composed city within 32 m of the road.
func mesh_fingerprint(mesh: Mesh) -> String:
	var digest:=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	for k in mesh.get_surface_count():
		var arrays:=mesh.surface_get_arrays(k)
		for channel in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
			if arrays[channel]!=null:digest.update(arrays[channel].to_byte_array())
	return digest.finish().hex_encode()

func distance_to_box(point: Vector2, box: AABB) -> float:
	var nearest:=Vector2(clampf(point.x,box.position.x,box.end.x),clampf(-point.y,box.position.z,box.end.z))
	return nearest.distance_to(Vector2(point.x,-point.y))

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	var c:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(CONTROLS))
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var nodes:={};var hashes:={}
	for part: MeshInstance3D in scene.get_node("City").find_children("*","MeshInstance3D",true,false):
		if not part.mesh:continue
		var label:=str(part.name).to_lower()
		var kind:=""
		for token: String in ["tree","plant_","trunk","canop","shrub","b_","building","house","tower","facade","roof","yard20_corner","room_shell"]:
			if token in label:kind=token;break
		if kind.is_empty():continue
		var box:AABB=part.global_transform*part.get_aabb()
		var best:=INF
		for point:Array in c.wheel_course_en:best=minf(best,distance_to_box(xy(point),box))
		if best>32.:continue
		var mesh_id:=part.mesh.get_instance_id()
		if not hashes.has(mesh_id):hashes[mesh_id]=mesh_fingerprint(part.mesh)
		var transform:=part.global_transform
		nodes[str(scene.get_path_to(part))]={"kind":kind,"near_box_m":best,"vertices_normals_uv_indices_sha256":hashes[mesh_id],
			"transform":[str(transform.basis),str(transform.origin)],"box":[str(box.position),str(box.size)],"visible":part.visible}
	var result:={"scene":scene.scene_file_path,"radius_m":32.,"meshes":nodes,"distinct_geometries":hashes.size(),"controls":c.wheel_course_en}
	FileAccess.open(output.path_join("roadside.json"),FileAccess.WRITE).store_string(JSON.stringify(result," "))
	print("RESIDENTIAL_ROADSIDE_INVENTORY ",nodes.size()," meshes / ",hashes.size()," distinct")
	quit(0)
