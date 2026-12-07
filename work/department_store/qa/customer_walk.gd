extends SceneTree

var out: String
var store
var camera: Camera3D

func _initialize() -> void:
	call_deferred("run")

func shot(name_: String,at: Vector3,target: Vector3) -> void:
	camera.position=at
	camera.look_at(target)
	for i in 6: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(name_+".jpg"),.93)

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	store=current_scene
	store.layout.start_round(2540399280)
	store.get_node("HUD").hide()
	var walker=store.get_node("Walker")
	var eye: Camera3D=walker.eye
	walker.position=Vector3(18.8,8.41,3.03)
	walker.rotation.y=PI/2
	for i in 60: await RenderingServer.frame_post_draw
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	var before=store.layout.placements.duplicate(true)
	Input.action_press("walk_forward")
	for i in 7: await physics_frame
	var samples=[]
	var last_pos=eye.global_position
	var last_time=Time.get_ticks_usec()
	while samples.size()<140 and last_pos.x>10.1:
		await RenderingServer.frame_post_draw
		var now=Time.get_ticks_usec()
		var pos=eye.global_position
		samples.append([(now-last_time)*.001,last_pos.x-pos.x,RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())])
		last_pos=pos
		last_time=now
	Input.action_release("walk_forward")
	var f=FileAccess.open(out.path_join("walk_frames.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"seed":store.layout.round_seed,"unchanged_layout":before==store.layout.placements,"resolution":str(root.size),"physics_hz":Engine.physics_ticks_per_second,"rows_ms_metres_gpu_ms":samples}))
	f.close()
	camera=Camera3D.new()
	store.add_child(camera)
	camera.fov=72
	camera.current=true
	if OS.get_cmdline_user_args().has("--motion-only"):
		quit()
		return
	await shot("bench",Vector3(27.63,5.69,-9.65),Vector3(27.29,4.73,-10.77))
	await shot("lockers",Vector3(-28.08,1.48,.76),Vector3(-28.22,1.29,4.22))
	await shot("cakes",Vector3(18.24,5.57,-4.85),Vector3(17.99,5.30,-3.14))
	await shot("notice",Vector3(28.41,5.79,-6.50),Vector3(28.35,5.65,-8.92))
	await shot("ledger",Vector3(29.69,5.94,-2.27),Vector3(29.32,5.07,-3.01))
	await shot("parts",Vector3(-25.49,10.06,5.62),Vector3(-25.55,10.04,9.09))
	await shot("travel",Vector3(21.72,10.03,1.37),Vector3(16.65,8.94,7.26))
	# Follow points fixed to the walking surface through a lateral camera move.
	var pixels=[]
	for frame in 25:
		camera.position=Vector3(21.50+.042*frame,10.03,1.02+.021*frame)
		camera.look_at(Vector3(18.13,8.54,5.21))
		for tick in 3: await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		var row=[]
		for station in 48:
			for world in [Vector3(20.04,8.401,3.28+station*.060),Vector3(16.80+station*.062,8.401,3.79),
					Vector3(19.49,8.401,3.28+station*.060),Vector3(16.80+station*.062,8.401,3.54)]:
				var xy=Vector2i(camera.unproject_position(world))
				assert(Rect2i(Vector2i.ZERO,img.get_size()).has_point(xy))
				var col=img.get_pixelv(xy)
				row.append(roundi(col.get_luminance()*255))
		pixels.append(row)
		if frame in [0,12,24] or OS.get_cmdline_user_args().has("--floor-film"):
			img.save_jpg(out.path_join("floor_%02d.jpg"%frame),.95)
	f=FileAccess.open(out.path_join("floor_motion.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(pixels))
	f.close()
	quit()
