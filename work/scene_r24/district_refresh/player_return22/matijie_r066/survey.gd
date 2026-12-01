extends "../../continuous_site_walk.gd"
## Metered transverse cuts through the original three road stations in normal first_shift.
const PLAN := "stations.json"
const CROSS_STEP := .25
const HALF_WIDTH := 18.0

func section_hit(origin: Vector3, end: Vector3) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(origin, end, 1)
	query.hit_back_faces = true
	var hit := scene.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return {}
	return {"owner":str(hit.collider.get_parent().name),"enu":enu(hit.position),"distance_m":origin.distance_to(hit.position)}

func ground_faces() -> Dictionary:
	var result := {}
	var area := AABB(Vector3(-90,-30,-204),Vector3(56,170,70))
	for shape: CollisionShape3D in scene.find_children("*","CollisionShape3D",true,false):
		if not shape.shape is ConcavePolygonShape3D:
			continue
		var owner := shape.get_parent().get_parent() as MeshInstance3D
		if owner == null or not (String(owner.name).begins_with("COL_Outer500_Surface_") or "59146654" in String(owner.name)):
			continue
		if owner.mesh != null and not (owner.global_transform * owner.get_aabb()).intersects(area):
			continue
		var points: PackedVector3Array = shape.shape.get_faces()
		var kept := []
		for i in range(0,points.size(),3):
			var a := shape.global_transform * points[i]
			var b := shape.global_transform * points[i+1]
			var c := shape.global_transform * points[i+2]
			var bounds := AABB(a,Vector3.ZERO).expand(b).expand(c).grow(.001)
			if bounds.intersects(area):
				kept.append([enu(a),enu(b),enu(c)])
		if not kept.is_empty():
			result[str(owner.name)] = kept
	return result

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(output)
	RenderingServer.render_loop_enabled = false
	var plan_path: String = get_script().resource_path.get_base_dir().path_join(PLAN)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(plan_path))
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	var sections := []
	var complete := true
	for station: Dictionary in plan.views:
		var p: Array = station.foot_enu
		var centre := Vector2(p[0],p[1])
		var heading := deg_to_rad(float(plan.heading_deg))
		var right := Vector2(cos(heading),-sin(heading))
		var samples := []
		for i in range(-roundi(HALF_WIDTH/CROSS_STEP),roundi(HALF_WIDTH/CROSS_STEP)+1):
			var dist := i*CROSS_STEP
			var en := centre+right*dist
			samples.append({"offset_m":dist,"en":[en.x,en.y],"layers":column([en.x,en.y])})
		var source := Vector3(p[0],p[2],-float(p[1]))
		var feet := section_hit(source+Vector3.UP*.18,source-Vector3.UP*.35)
		var sides := []
		for height: float in [.18,1.65,2.32,3.8]:
			var start := source+Vector3.UP*height
			for signum: float in [-1.,1.]:
				var toward := Vector3(right.x,0,-right.y)*signum
				sides.append({"offset_above_foot":height,"side":signum,"first":section_hit(start,start+toward*HALF_WIDTH)})
		var ruler := []
		var forward := Vector3(sin(heading),0,-cos(heading))
		for distance: float in plan.distance_marks_m:
			var mark := source+forward*distance
			ruler.append({"horizontal_m":distance,"en":[mark.x,-mark.z],"layers":column([mark.x,-mark.z])})
		sections.append({"id":station.id,"foot":p,"foot_support":feet,"cross":samples,"side_contacts":sides,"distance_ruler":ruler})
		complete = complete and not feet.is_empty() and absf(float(feet.enu[2])-float(p[2])) < .15
	var faces := ground_faces()
	complete = complete and not faces.is_empty()
	var record := {"engine":Engine.get_version_info().string,"normal_scene":scene.scene_file_path,"entry":OS.get_cmdline_user_args(),
		"sample_interval_m":CROSS_STEP,"positive_offset":"right of 192 degrees, downhill west side","first_hit_limit_m":HALF_WIDTH,
		"sections":sections,"all_original_feet_and_ground_measured":complete}
	FileAccess.open(output.path_join("sections.json"),FileAccess.WRITE).store_string(JSON.stringify(record))
	FileAccess.open(output.path_join("ground-faces.json"),FileAccess.WRITE).store_string(JSON.stringify(faces))
	print("R066_SECTIONS ",sections.size()," rows per station ",sections[0].cross.size()," supported ",complete)
	quit(0 if complete else 2)
