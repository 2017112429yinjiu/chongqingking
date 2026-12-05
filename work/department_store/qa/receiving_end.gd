extends SceneTree


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var out := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	current_scene.get_node("HUD").hide()
	var eye := Camera3D.new()
	current_scene.add_child(eye)
	eye.current = true
	eye.fov = 72
	var seen_tile := {}
	var seen_plaster := {}
	var counts := []
	for frame in range(21):
		var dx := (frame-10)*.029
		eye.position = Vector3(21.38+dx,1.63,-1.86)
		eye.look_at(Vector3(22,.86,.65))
		for draw in range(4):
			await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		if frame in [0,10,20]:
			picture.save_jpg(out.path_join("wall_%02d.jpg" % frame),.96)
		var tiles := 0
		for iy in range(23):
			for ix in range(9):
				var p := eye.unproject_position(Vector3(21.915+ix*.021,.12+iy*.039,.649))
				var col := picture.get_pixel(roundi(p.x),roundi(p.y))
				var sample_id := iy*9+ix
				if col.g > col.r + .011:
					seen_tile[sample_id] = true
					tiles += 1
				elif col.r > col.g+.001:
					seen_plaster[sample_id] = true
		counts.append(tiles)
	var switched := 0
	for k in seen_tile:
		if seen_plaster.has(k):
			switched += 1
	var record := {"frames":21, "registered_wall_points":207, "points_switching_finish":switched,
		"green_samples_per_frame":counts, "min_green":counts.min(), "pass":switched==0 and counts.min()>190}
	var file := FileAccess.open(out.path_join("wall_motion.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(record,"  "))
	file.close()
	print(JSON.stringify(record))
	quit(0 if record["pass"] else 1)
