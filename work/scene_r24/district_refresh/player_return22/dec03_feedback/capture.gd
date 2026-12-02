extends "../../continuous_site_walk.gd"
## Fixed game-world cameras; the cell streamer follows the active camera at every station.
func point(a: Array) -> Vector3:return Vector3(a[0],a[2],-a[1])

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled=false
	graphics=DisplayServer.get_name()!="headless"
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics:root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	for i in 1500:
		await physics_frame
		if scene.gameplay:break
	if not scene.gameplay:quit(2);return
	await frames(25)
	var station_file:String=get_script().resource_path.get_base_dir().path_join("cameras.json")
	if "--detail-cameras" in OS.get_cmdline_user_args():station_file=get_script().resource_path.get_base_dir().path_join("detail-cameras.json")
	var stations:Array=JSON.parse_string(FileAccess.get_file_as_string(station_file))
	var camera:=Camera3D.new()
	camera.cull_mask=scene.explorer.camera.cull_mask & ~scene.explorer.FIRST_PERSON_BODY_LAYER
	scene.add_child(camera)
	camera.make_current()
	scene.hud.hide()
	var cache=scene.get_node("DistrictCells")
	var result: Array=[]
	for station: Dictionary in stations:
		camera.global_position=point(station.eye_enu)
		camera.look_at(point(station.target_enu))
		camera.fov=station.fov_deg
		cache.request_focus(camera)
		for i in 480:
			await process_frame
			if cache.pending.is_empty() and cache.preparing.is_empty() and i>22:
				break
		var target:=point(station.target_enu)
		var query:=PhysicsRayQueryParameters3D.create(camera.global_position,camera.global_position+camera.global_position.direction_to(target)*130,1)
		query.hit_back_faces=true
		var hit=scene.get_world_3d().direct_space_state.intersect_ray(query)
		var first:Dictionary={} if hit.is_empty() else {"owner":str(scene.get_path_to(hit.collider)),"point_enu":enu(hit.position)}
		var documented:= {"camera":station,"centre_physics":first,"near_cells":cache.active.duplicate(),"cell_errors":cache.errors.duplicate(),"resident":cache.resident.keys(),"elapsed_physics":Engine.get_physics_frames()}
		if graphics:
			RenderingServer.force_draw(false,1./60.)
			var frame:=root.get_texture().get_image()
			check(station.id,frame.save_png(output.path_join(station.id+".png"))==OK)
			documented["pixels"]=[frame.get_width(),frame.get_height()]
		result.append(documented)
		var report={"scene":scene.scene_file_path,"godot":Engine.get_version_info().string,"device":RenderingServer.get_video_adapter_name(),"renderer":RenderingServer.get_current_rendering_method(),"stations":result}
		FileAccess.open(output.path_join("views.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
		print("CQ_CAMERA ",station.id)
	quit(2 if ever_failed or not cache.errors.is_empty() else 0)
