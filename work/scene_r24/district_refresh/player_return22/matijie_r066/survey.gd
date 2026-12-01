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
	var area := AABB(Vector3(-90,-30,-204),Vector3(56,170,77))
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

func ridge_present(start: Vector3, finish: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(start,finish,1)
	ray.hit_back_faces = true
	var skip: Array[RID] = []
	for i in 16:
		ray.exclude = skip
		var hit := scene.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():return false
		if hit.collider.get_parent().name == &"COL_Outer500_Retaining_and_boundaries":return true
		skip.append(hit.rid)
	return false

func ridge_section(path: String) -> Dictionary:
	var spec: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
	var ends: Array=spec.endpoints_en
	var lo:=Vector2(ends[0][0],ends[0][1])
	var hi:=Vector2(ends[1][0],ends[1][1])
	var along:=(hi-lo).normalized()
	var normal:=Vector3(-along.y,0,-along.x)
	var rows: Array=[]
	var valid:=true
	for i in range(-1,18):
		var fraction:=float(i)/16.0
		var en:=lo.lerp(hi,fraction)
		var layers:=column([en.x,en.y])
		var support:=layers.filter(func(row):return str(row[0]).begins_with("COL_Outer500_Surface_"))
		if support.is_empty():
			valid=false
			continue
		var eye:=Vector3(en.x,float(support[0][1])+.27,-en.y)
		var found:=ridge_present(eye-normal*.24,eye+normal*.24)
		var reverse:=ridge_present(eye+normal*.24,eye-normal*.24)
		if i>0 and i<16:valid=valid and not found and not reverse
		if i<0 or i>16:valid=valid and found and reverse
		rows.append({"en":[en.x,en.y],"fraction":fraction,"base":support[0],"ridge_out":found,"ridge_back":reverse})
	return {"passed":valid,"opening_m":lo.distance_to(hi),"shots":rows}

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
	var opening := {}
	var cut_path: String=plan_path.get_base_dir().path_join("evidence/retaining-cut.json")
	if FileAccess.file_exists(cut_path):
		opening=ridge_section(cut_path)
		complete=complete and bool(opening.passed)
	var record := {"engine":Engine.get_version_info().string,"normal_scene":scene.scene_file_path,"entry":OS.get_cmdline_user_args(),
		"sample_interval_m":CROSS_STEP,"positive_offset":"right of 192 degrees, downhill west side","first_hit_limit_m":HALF_WIDTH,
		"sections":sections,"retaining_opening":opening,"all_original_feet_and_ground_measured":complete}
	FileAccess.open(output.path_join("sections.json"),FileAccess.WRITE).store_string(JSON.stringify(record))
	FileAccess.open(output.path_join("ground-faces.json"),FileAccess.WRITE).store_string(JSON.stringify(faces))
	print("R066_SECTIONS ",sections.size()," rows per station ",sections[0].cross.size()," supported ",complete)
	quit(0 if complete else 2)
