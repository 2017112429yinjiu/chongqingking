extends SceneTree

var output: String
var camera: Camera3D
var failed := false


func _initialize() -> void:
	call_deferred("run")


func save_view(filename: String) -> Image:
	for frame in range(12):
		await RenderingServer.frame_post_draw
	var view := root.get_texture().get_image()
	if view.save_png(output.path_join(filename + ".png")) != OK:
		failed = true
	return view


func channel_level(rgb: Color) -> float:
	return .2126 * rgb.r + .7152 * rgb.g + .0722 * rgb.b


func displaced_shadows(first: Image, second: Image, empty: Image) -> Dictionary:
	var at_old := 0
	var at_new := 0
	var sum_old := Vector2.ZERO
	var sum_new := Vector2.ZERO
	for y in range(0, empty.get_height(), 2):
		for x in range(0, empty.get_width(), 2):
			var background := channel_level(empty.get_pixel(x,y))
			var a := channel_level(first.get_pixel(x,y))
			var b := channel_level(second.get_pixel(x,y))
			# A point on the floor must darken with the caster and recover
			# to the empty reference within two 8-bit levels after it moves.
			if background-a > .02 and absf(background-b) < .008:
				at_old += 1
				sum_old += Vector2(x,y)
			if background-b > .02 and absf(background-a) < .008:
				at_new += 1
				sum_new += Vector2(x,y)
	var center_a := sum_old / maxi(1, at_old)
	var center_b := sum_new / maxi(1, at_new)
	return {"stride_px":2, "old_only_samples":at_old, "new_only_samples":at_new,
		"old_center_px":[center_a.x,center_a.y], "new_center_px":[center_b.x,center_b.y],
		"pass":at_old > 100 and at_new > 100 and center_a.distance_to(center_b) > 40}


func summary(values: Array[float]) -> Dictionary:
	values.sort()
	return {"p50":values[values.size() / 2], "p95":values[ceili(values.size() * .95) - 1]}


func time_view(eye: Vector3, target: Vector3) -> Dictionary:
	camera.position = eye
	camera.look_at(target)
	for frame in range(50):
		await RenderingServer.frame_post_draw
	var elapsed: Array[float] = []
	var gpu: Array[float] = []
	var previous := Time.get_ticks_usec()
	for frame in range(120):
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		elapsed.append((now-previous) / 1000.0)
		previous = now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
	return {"frames":gpu.size(), "gpu_ms":summary(gpu), "frame_interval_ms":summary(elapsed)}


func run() -> void:
	output = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(output)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	current_scene.get_node("HUD").hide()
	camera = Camera3D.new()
	current_scene.add_child(camera)
	camera.current = true
	camera.fov = 66
	var anchor := Vector3(2.16,4.425,-9)
	var stool: MeshInstance3D
	for candidate in current_scene.find_children("Tea stool *","MeshInstance3D",true,false):
		if not stool or candidate.global_position.distance_to(anchor) < stool.global_position.distance_to(anchor):
			stool = candidate
	if not stool:
		push_error("Tea stools are missing")
		quit(1)
		return
	var original := stool.global_position
	camera.position = Vector3(4.9,6.75,-5.75) + original - anchor
	camera.look_at(Vector3(2.25,4.45,-8.50) + original - anchor)
	var offset := Vector3(.9,0,1.4)
	await save_view("stool_A")
	stool.global_position = original + offset
	await save_view("stool_B")
	stool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var second := await save_view("shadow_B")
	stool.global_position = original
	var first := await save_view("shadow_A")
	stool.hide()
	var empty := await save_view("floor_without_stool")
	var shadows := displaced_shadows(first, second, empty)
	stool.show()
	stool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
	var views := {}
	views["goods"] = await time_view(Vector3(-19.1,1.63,10.1),Vector3(-1,2.4,2.8))
	views["tea"] = await time_view(Vector3(4.6,5.83,-4),Vector3(-3.6,5.26,-8.25))
	views["gallery"] = await time_view(Vector3(6.65,5.83,1.22),Vector3(-3.6,2.99,7.7))
	for result: Dictionary in views.values():
		if result.gpu_ms.p50 <= 0:
			failed = true
	var record := {"device":RenderingServer.get_video_adapter_name(),
		"viewport_px":str(root.get_visible_rect().size), "renderer":RenderingServer.get_current_rendering_method(),
		"vsync":DisplayServer.window_get_vsync_mode(), "timings":views, "stool_offset_m":[offset.x,offset.y,offset.z],
		"shadow_displacement":shadows}
	var file := FileAccess.open(output.path_join("review.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(record,"  "))
	file.close()
	print(JSON.stringify(record))
	quit(1 if failed or not shadows["pass"] else 0)
