extends SceneTree
## Render registered eyes without changing any scene geometry, plant visibility, or sun settings.
func _initialize() -> void:
	call_deferred("capture")


func world_point(enu: Array) -> Vector3:
	return Vector3(enu[0], enu[2], -float(enu[1]))


func columns(value: Projection) -> Array:
	var result := []
	for v: Vector4 in [value.x, value.y, value.z, value.w]:
		result.append([v.x, v.y, v.z, v.w])
	return result


func capture() -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Registered images require a native viewport")
		quit(2)
		return
	var output := OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(output)
	var path: String = get_script().resource_path.get_base_dir().path_join("guide.json")
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--grid-guide="):
			path = argument.trim_prefix("--grid-guide=")
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	RenderingServer.render_loop_enabled = false
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	var pixels: Array = spec.get("viewport_pixels", [1280, 720])
	root.size = Vector2i(int(pixels[0]), int(pixels[1]))
	var scene := load("res://first_shift.tscn").instantiate() as Node3D
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	scene.hud.hide()
	for node_name in ["HUD","Hud","UI"]:
		var overlay := scene.get_node_or_null(node_name)
		if overlay is CanvasItem:
			overlay.hide()
	var player_cam: Camera3D = scene.explorer.camera
	var camera := Camera3D.new()
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	camera.cull_mask = player_cam.cull_mask
	camera.near = player_cam.near
	camera.far = player_cam.far
	scene.add_child(camera)
	camera.make_current()
	var cells = scene.get_node_or_null("DistrictCells")
	var sun := scene.get_node("Sun") as DirectionalLight3D
	var frames := []
	var report := {"engine":Engine.get_version_info().string, "renderer":RenderingServer.get_current_rendering_method(),
		"device":RenderingServer.get_video_adapter_name(), "scene":scene.scene_file_path,
		"window_pixels":[DisplayServer.window_get_size().x, DisplayServer.window_get_size().y],
		"root_3d_scale":root.scaling_3d_scale, "content_scale_mode":root.content_scale_mode,
		"sun_shadows":sun.shadow_enabled, "sun_rotation_rad":[sun.rotation.x,sun.rotation.y,sun.rotation.z],
		"sun_energy":sun.light_energy, "normal_paging":cells!=null, "frames":frames}
	var register_body: bool = spec.get("actor_from_reported_eye", false)
	for pose: Dictionary in spec.views:
		if spec.get("per_view_resolution",false):
			var dims: Array=pose.get("resolution",pixels)
			root.size=Vector2i(int(dims[0]),int(dims[1]))
		var requested := world_point(pose.eye_enu) - Vector3.UP * 1.65
		var settled_foot := Vector3.ZERO
		var grounded := false
		var foot_surface := {}
		if register_body:
			player_cam.make_current()
			scene.explorer.set_walk_origin(requested, world_point(pose.target_enu))
			for frame in 12:
				await physics_frame
			settled_foot = scene.explorer.body.global_position
			grounded = scene.explorer.body.is_on_floor()
			var contact := preload("res://scripts/build_collisions.gd").raycast_ground(scene, settled_foot+Vector3.UP*.15, .65)
			if not contact.is_empty():
				var location: Vector3 = contact.position
				foot_surface = {"collider":str(scene.get_path_to(contact.collider)),
					"owner":str(contact.collider.get_parent().name), "hit_enu":[location.x,-location.z,location.y]}
			camera.make_current()
		camera.fov = pose.fov_deg
		camera.global_position = world_point(pose.eye_enu)
		camera.look_at(world_point(pose.target_enu))
		camera.reset_physics_interpolation()
		camera.force_update_transform()
		for i in 5:
			await process_frame
		var state := {}
		if cells:
			var ready := false
			for i in 2400:
				await process_frame
				state = cells.snapshot()
				if state.wanted.size()==5 and state.high.size()==5 and state.pending.is_empty() and state.get("errors", []).is_empty() and state.wanted.all(func(id):return id in state.high):
					ready = true
					break
			if not ready:
				push_error("Unsettled cells at " + str(pose.id))
				quit(2)
				return
		RenderingServer.force_draw(false, 1.0/60.0)
		var picture := root.get_texture().get_image()
		var error := picture.save_png(output.path_join(pose.id + ".png"))
		if error != OK:
			push_error("Cannot save native pixels at " + str(pose.id))
			quit(2)
			return
		var row := {"id":pose.id, "pixels":[picture.get_width(),picture.get_height()],
			"eye_enu":pose.eye_enu, "target_enu":pose.target_enu, "fov_deg":camera.fov,
			"view_columns":columns(Projection(camera.get_camera_transform().affine_inverse())),
			"projection_columns":columns(camera.get_camera_projection()),
			"resident_high":state.get("high",[]), "pending":state.get("pending",[])}
		row["write_code"] = error
		row["camera_near_far"] = [camera.near, camera.far]
		row["cull_mask"] = camera.cull_mask
		row["wanted"] = state.get("wanted", [])
		if register_body:
			row["settled_player_foot_enu"] = [settled_foot.x, -settled_foot.z, settled_foot.y]
			row["grounded_after_12_ticks"] = grounded
			row["settled_foot_support"] = foot_surface
			row["requested_foot_distance_m"] = settled_foot.distance_to(requested)
		frames.append(row)
		FileAccess.open(output.path_join("matrices.json"),FileAccess.WRITE).store_string(JSON.stringify(frames," "))
		FileAccess.open(output.path_join("native-settings.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
	quit()
