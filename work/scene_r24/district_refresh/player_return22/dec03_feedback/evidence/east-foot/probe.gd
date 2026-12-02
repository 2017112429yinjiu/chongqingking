extends "../../../school_sidewalk/surface_probe.gd"
## Compare the real visible mesh and physics at the downhill edge of the ochre house.
const HOUSE_FLOOR := 36.60829
const LOW := Vector2(115.51,143.67)
const TANGENT := Vector2(0.47695,-0.87893)
const OUTSIDE := Vector2(0.87893,0.47695)

func location(en: Vector2, height: float) -> Vector3:
	return Vector3(en.x,height,-en.y)

func ground_at(en: Vector2) -> Dictionary:
	return physical_line(location(en,38.75),location(en,31.5))

func hit_pair(a: Vector3,b: Vector3) -> Dictionary:
	var visible:=render_hits(a,b)
	return {"start_enu":enu(a),"end_enu":enu(b),"visible":visible.front() if not visible.is_empty() else {},
		"physics":physical_line(a,b)}

func settled_cells(camera: Camera3D, cache: Node) -> Dictionary:
	if not cache:return {}
	cache.request_focus(camera)
	for tick in 1800:
		await process_frame
		var state: Dictionary=cache.snapshot()
		if state.high.size()==5 and state.wanted.all(func(id):return id in state.high) and state.pending.is_empty() and cache.preparing.is_empty():
			return state
	return cache.snapshot()

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.gameplay:await physics_frame
	await frames(24)
	var full:bool="--qa-full-detail" in OS.get_cmdline_user_args()
	var cache:Node=scene.get_node_or_null("DistrictCells")
	check("requested_detail_mode", (cache==null)==full)
	var actor=scene.explorer
	var camera:Camera3D=actor.camera
	camera_mask=camera.cull_mask & ~actor.FIRST_PERSON_BODY_LAYER
	camera.cull_mask=camera_mask
	scene.hud.hide()
	var legacy:=ground_at(Vector2(74.5,103.2))
	var base_ground:=ground_at(LOW+OUTSIDE*.045)
	var stations: Array=[]
	var profiles: Array=[]
	var material_proof: Dictionary={}
	check("original_eye_was_under_terrain",not legacy.is_empty() and float(legacy.at_enu[2])>36.45,legacy)
	var target:=location(LOW,HOUSE_FLOOR-1.18)
	for item: Array in [
		["10-east-low",LOW+OUTSIDE*5.75,target],
		["10-east-oblique",LOW+OUTSIDE*4.3+TANGENT*6.7,target],
		["10-east-wide-grounded",Vector2(74.5,103.2),Vector3(103,43.2,-125)]]:
		var en:Vector2=item[1]
		var foot:=ground_at(en)
		if not check("walkable_ground_"+str(item[0]),not foot.is_empty(),foot):continue
		var ground:=point(foot.at_enu)
		actor.begin_route_test(ground+Vector3.UP*.045,item[2])
		await frames(26)
		var actual_foot:Vector3=actor.body.global_position
		var fixed_eye:=ground+Vector3.UP*float(actor.EYE_HEIGHT)
		check("normal_standing_player_"+str(item[0]),actor.body.is_on_floor() and actual_foot.distance_to(ground)<.07,{"body":enu(actual_foot),"support":foot})
		camera.global_position=fixed_eye
		camera.look_at(item[2]);camera.force_update_transform()
		actor._sync_angles()
		var state:=await settled_cells(camera,cache)
		camera.global_position=fixed_eye
		camera.look_at(item[2]);camera.force_update_transform();camera.reset_physics_interpolation()
		instances.clear()
		for m:MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):instances.append(m)
		var ray:=hit_pair(fixed_eye,fixed_eye+fixed_eye.direction_to(item[2])*65.0)
		var record:={"id":item[0],"camera_enu":enu(fixed_eye),"foot_enu":enu(actual_foot),"terrain_first":foot,"target_enu":enu(item[2]),"fov":camera.fov,"basis":str(camera.global_basis),"centre":ray,"cell":state,"eye_above_support_m":fixed_eye.y-ground.y}
		if cache:check("paged_high_detail_"+str(item[0]),state.high.size()==5 and state.errors.is_empty(),state)
		if DisplayServer.get_name()!="headless":
			RenderingServer.force_draw(false,1.0/60.0)
			var im:=root.get_texture().get_image()
			check("png_"+str(item[0]),im.save_png(output.path_join(str(item[0])+".png"))==OK)
			record["size"]=[im.get_width(),im.get_height()]
		stations.append(record)
		if item[0]=="10-east-low":
			var plinth:=scene.find_child("COL_Dec03_EastOchrePlinth",true,false) as MeshInstance3D
			if plinth and plinth.mesh is ArrayMesh:
				var mat:=plinth.get_active_material(0) as BaseMaterial3D
				var arrays:=plinth.mesh.surface_get_arrays(0)
				if mat and mat.albedo_texture and mat.normal_texture and mat.roughness_texture:
					material_proof={"name":mat.resource_name,"albedo":mat.albedo_texture.resource_path,
						"normal":mat.normal_texture.resource_path,"roughness":mat.roughness_texture.resource_path,
						"uv_vertices":arrays[Mesh.ARRAY_TEX_UV].size(),"vertices":arrays[Mesh.ARRAY_VERTEX].size()}
			for along in [-4.0,-2.0,0.0,2.0,4.0]:
				var at:=LOW+TANGENT*float(along)
				var terrain:=ground_at(at+OUTSIDE*.045)
				if terrain.is_empty():continue
				var z:float=terrain.at_enu[2]
				for height in [z+.17,(z+HOUSE_FLOOR)*.5,HOUSE_FLOOR-.08,HOUSE_FLOOR+.18]:
					var row:=hit_pair(location(at+OUTSIDE*.62,height),location(at-OUTSIDE*.52,height))
					row.merge({"along_m":along,"z":height,"terrain":terrain})
					profiles.append(row)
		actor.end_route_test()
	if "--expect-east-foundation" in OS.get_cmdline_user_args():
		check("plinth_runtime_textures_and_uv",not material_proof.is_empty() and material_proof.uv_vertices==material_proof.vertices,material_proof)
		var verified:=0
		for row: Dictionary in profiles:
			if float(row.z)>=HOUSE_FLOOR:continue
			var visible_owner:=str(row.visible.get("owner",""))
			var collider_owner:=str(row.physics.get("owner",""))
			if "COL_Dec03_EastOchrePlinth" in visible_owner and "COL_Dec03_EastOchrePlinth" in collider_owner:
				verified+=1
		check("underfloor_render_and_physics",verified==15,{"matched":verified,"required":15})
	var walking_start:=LOW+OUTSIDE*3.1-TANGENT*3.2
	var walking_end:=LOW+OUTSIDE*3.1+TANGENT*3.2
	var origin:=ground_at(walking_start)
	if not origin.is_empty():
		actor.begin_route_test(point(origin.at_enu)+Vector3.UP*.045,location(walking_end,HOUSE_FLOOR))
		await frames(20)
		await leg_without_placement("east-foot-out",[location(walking_end,0.0)])
		await leg_without_placement("east-foot-back",[location(walking_start,0.0)])
		actor.end_route_test()
	var save:={"full_detail":full,"godot":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),"device":RenderingServer.get_video_adapter_name(),"scene":scene.scene_file_path,"legacy_eye_enu":[74.5,103.2,36.45],"legacy_terrain":legacy,"low_point":base_ground,"house_floor_m":HOUSE_FLOOR,"plinth_material":material_proof,"stations":stations,"edge_profiles":profiles,"walks":walks,"checks":checks}
	FileAccess.open(output.path_join("east-foot.json"),FileAccess.WRITE).store_string(JSON.stringify(save," "))
	print("CQ_EAST_FOOT ",full," ",profiles.size()," ",stations.size())
	quit(2 if ever_failed else 0)
