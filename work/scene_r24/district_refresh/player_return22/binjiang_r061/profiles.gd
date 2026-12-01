extends "../grid_review/probe.gd"
## Survey the original registered footprint with all levels active in the streamed first-shift scene.

const ROAD_WAYS := ["59146737", "1256859184", "1324001436", "1375242613"]

func measure_column(en: Vector2) -> Array:
	var ceiling := Vector3(en.x, 100.0, -en.y)
	var bottom := Vector3(en.x, -38.0, -en.y)
	var contacts := []
	for index in 40:
		var query := PhysicsRayQueryParameters3D.create(ceiling, bottom, 1)
		query.hit_back_faces = true
		var hit := scene.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty():
			break
		var at: Vector3 = hit.position
		contacts.append({"u":snappedf(at.y, .001),"owner":str(scene.get_path_to(hit.collider.get_parent())),
			"normal_up":snappedf(float(hit.normal.y), .001)})
		ceiling.y = at.y - .012
		if ceiling.y <= bottom.y:
			break
	return contacts

func axes_at(east: float, ways: Dictionary) -> Array:
	var result := []
	for way: String in ROAD_WAYS:
		var points: Array = ways[way].east_north
		for i in range(1, points.size()):
			var a := Vector2(points[i-1][0], points[i-1][1])
			var b := Vector2(points[i][0], points[i][1])
			if is_equal_approx(a.x,b.x) or east < minf(a.x,b.x) or east > maxf(a.x,b.x):
				continue
			var point_en := a.lerp(b,(east-a.x)/(b.x-a.x))
			result.append({"way":way,"en":[point_en.x,point_en.y],"contacts":measure_column(point_en)})
			break
	return result

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	var here: String = get_script().resource_path.get_base_dir()
	var path: String = here.path_join("stations.json")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--grid-guide="):
			path = arg.trim_prefix("--grid-guide=")
	var guide: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var registry: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(
		here.path_join("../../street_groups/run/plot-registration.json").simplify_path()))
	var dims := Vector2i(guide.viewport_pixels[0], guide.viewport_pixels[1])
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	root.size = dims
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	var cam := Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.cull_mask = scene.explorer.camera.cull_mask
	camera_mask = cam.cull_mask
	scene.add_child(cam)
	cam.make_current()
	var report := {"road":"R061","engine":Engine.get_version_info().string,"scene":scene.scene_file_path,
		"native_scene_options":OS.get_cmdline_user_args(),"viewport":[dims.x,dims.y],"views":{},"longitudinal":[]}
	var cell_cache = scene.get_node("DistrictCells")
	for view: Dictionary in guide.views:
		var eye := point(view.eye_enu)
		cam.fov = view.fov_deg
		cam.global_position = eye
		cam.look_at(point(view.target_enu))
		cam.force_update_transform()
		cam.reset_physics_interpolation()
		await frames(5)
		var settled := false
		var state: Dictionary
		for tick in 2400:
			await process_frame
			state = cell_cache.snapshot()
			if state.high.size() == 5 and state.wanted.size() == 5 and state.pending.is_empty() and state.get("errors",[]).is_empty() and state.wanted.all(func(id):return id in state.high):
				settled = true
				break
		if not settled:
			push_error("R061 view did not load its five detail cells: " + str(view.id))
			quit(2)
			return
		instances.clear()
		for part: MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
			if part.is_visible_in_tree() and part.mesh:
				instances.append(part)
		var en := Vector2(eye.x,-eye.z)
		var lateral: Array = []
		for offset: int in range(-24,39,2):
			var at_en := en + Vector2(0, offset)
			lateral.append({"en":[at_en.x,at_en.y],"north_offset":offset,"contacts":measure_column(at_en)})
		var rays: Array = []
		for pixel: Array in view.pixels:
			var screen := Vector2(float(pixel[0])*dims.x, float(pixel[1])*dims.y)
			var dir := cam.project_ray_normal(screen)
			var far := eye + dir * float(guide.ray_distance_m)
			rays.append({"screen_fraction":pixel,"screen_pixels":[screen.x,screen.y],"visible":render_hits(eye,far),
				"physics":physical_line(eye,far),"direction_enu":enu(dir)})
		report.views[view.id] = {"foot_enu":view.foot_enu,"eye_enu":view.eye_enu,"target_enu":view.target_enu,
			"detail_cells":state.high,"foot_column":measure_column(en),"below_eye":physical_line(eye,eye+Vector3.DOWN*45.0),
			"above_eye":physical_line(eye,eye+Vector3.UP*80.0),"vertical_visible_from_above":render_hits(Vector3(eye.x,85,eye.z),Vector3(eye.x,-35,eye.z)),
			"cross_section":lateral,"osm_axes":axes_at(en.x,registry.ways),"sightlines":rays}
		FileAccess.open(output.path_join("profiles.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
	for east in range(-16,212,2):
		report.longitudinal.append({"east":east,"axes":axes_at(east,registry.ways)})
	FileAccess.open(output.path_join("profiles.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
	print("CQ_R061_SECTIONS ", report.views.size(), " stationary views and ",report.longitudinal.size()," road stations")
	quit()
