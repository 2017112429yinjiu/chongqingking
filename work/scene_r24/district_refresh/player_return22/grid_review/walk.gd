extends "../../continuous_site_walk.gd"
## The initial position is on the named exterior road. All later goals and the return use the same body.
var frame_routes := PackedStringArray()
var player_frames: Array = []

func player_frame(route_id: String, stage: String) -> void:
	if route_id not in frame_routes:
		return
	var camera: Camera3D = scene.explorer.camera
	camera.make_current()
	var cache = scene.get_node_or_null("DistrictCells")
	if cache:
		var settled := false
		for i in 1800:
			await process_frame
			var state: Dictionary = cache.snapshot()
			if state.high.size()==5 and state.pending.is_empty() and state.wanted.all(func(id):return id in state.high):
				settled = true
				break
		if not settled:
			push_error("Unsettled player camera at " + route_id + " " + stage)
			return
	RenderingServer.force_draw(false,1.0/60.0)
	var picture := root.get_texture().get_image()
	var file := route_id + "-" + stage + ".png"
	var err := picture.save_png(output.path_join(file))
	var actor := foot_record()
	actor["forward_enu"] = enu(-camera.global_basis.z)
	actor["route"] = route_id
	actor["stage"] = stage
	actor["file"] = file
	actor["pixels"] = [picture.get_width(),picture.get_height()]
	actor["write_code"] = err
	player_frames.append(actor)
	FileAccess.open(output.path_join("player-camera-frames.json"), FileAccess.WRITE).store_string(JSON.stringify(player_frames," "))

func foot_record() -> Dictionary:
	var body: CharacterBody3D=scene.explorer.body
	var p:=body.global_position
	var query:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.18,p+Vector3.DOWN*1.2,1)
	var h:=scene.get_world_3d().direct_space_state.intersect_ray(query)
	return {"foot_enu":enu(p),"eye_enu":enu(scene.explorer.camera.global_position),"on_floor":body.is_on_floor(),
		"underfoot":str(scene.get_path_to(h.collider)) if not h.is_empty() else ""}

func run_route(spec:Dictionary)->Dictionary:
	var path: Array=spec.points
	var col:=column(path[0])
	var start:Vector3=Vector3.INF
	for row:Array in col:
		if str(row[0]).begins_with(str(spec.first)) and (not start.is_finite() or absf(row[1]-spec.up)<absf(start.y-spec.up)):
			start=Vector3(path[0][0],row[1]+.045,-path[0][1])
	var result:Dictionary={"id":spec.id,"start_layers":col,"start_owner_prefix":spec.first,"plan_en":path,"outward":[],"return":[]}
	if not start.is_finite():
		result["start_unavailable"]=true
		return result
	var actor=scene.explorer
	actor.begin_route_test(start,Vector3(path[1][0],start.y,-path[1][1]))
	await frames(15)
	result["start"]=foot_record()
	await player_frame(spec.id,"street")
	var reached: Array[Vector3]=[actor.body.global_position]
	var samples: Array=[]
	var sample:=func()->void:
		if Engine.get_physics_frames()%12==0:samples.append(foot_record())
	physics_frame.connect(sample)
	for i in range(1,path.size()):
		var goal:=Vector3(path[i][0],start.y,-path[i][1])
		var step:=await WalkTest._walk(scene,[goal],str(spec.id)+"_out_"+str(i))
		result.outward.append({"target_en":path[i],"movement":step,"after":foot_record()})
		if not step["pass"]:break
		reached.append(actor.body.global_position)
	result["turn"]=foot_record()
	await player_frame(spec.id,"at-turn")
	for i in range(reached.size()-1,-1,-1):
		var p:Vector3=reached[i]
		if Vector2(actor.body.global_position.x-p.x,actor.body.global_position.z-p.z).length()<.29:continue
		var step:=await WalkTest._walk(scene,[p],str(spec.id)+"_back_"+str(i))
		result["return"].append({"target_enu":enu(p),"movement":step,"after":foot_record()})
		if not step["pass"]:break
	physics_frame.disconnect(sample)
	result["end"]=foot_record()
	await player_frame(spec.id,"returned")
	result["out_goals"]=reached.size()-1
	result["out_complete"]=reached.size()==path.size()
	result["return_start_gap_m"]=Vector2(actor.body.global_position.x-start.x,actor.body.global_position.z-start.z).length()
	result["samples"]=samples
	return result

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(output)
	RenderingServer.render_loop_enabled=false
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--grid-frames=") and DisplayServer.get_name()!="headless":
			frame_routes=argument.trim_prefix("--grid-frames=").split(",",false)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var src: String=get_script().resource_path.get_base_dir()+"/routes.json"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--grid-routes="):src=arg.trim_prefix("--grid-routes=")
	var plan:Array=JSON.parse_string(FileAccess.get_file_as_string(src))
	var results:Array=[]
	for route:Dictionary in plan:
		results.append(await run_route(route))
		FileAccess.open(output.path_join("exterior-walks.json"),FileAccess.WRITE).store_string(JSON.stringify({"scene":scene.scene_file_path,"physics_hz":Engine.physics_ticks_per_second,"routes":results}," "))
	quit(0)
