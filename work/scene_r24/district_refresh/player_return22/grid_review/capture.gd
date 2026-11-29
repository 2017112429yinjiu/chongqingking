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
	root.size = Vector2i(1280,720)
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
		"sun_shadows":sun.shadow_enabled, "sun_rotation_rad":[sun.rotation.x,sun.rotation.y,sun.rotation.z],
		"sun_energy":sun.light_energy, "normal_paging":cells!=null, "frames":frames}
	for pose: Dictionary in spec.views:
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
				if state.high.size()==5 and state.pending.is_empty() and state.wanted.all(func(id):return id in state.high):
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
		frames.append(row)
		FileAccess.open(output.path_join("matrices.json"),FileAccess.WRITE).store_string(JSON.stringify(frames," "))
		FileAccess.open(output.path_join("native-settings.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
	quit()
