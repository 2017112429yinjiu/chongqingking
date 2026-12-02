extends "../../continuous_site_walk.gd"
## One normal exploration spawn and one player capsule for the street, footway and three junctions.
const ROAD := [[-53.6201,192.063],[-57.93,188.6],[-60.71,185.13],[-62.38,181.0],[-62.91,176.94],[-63.65,171.0],[-63.66,165.50],[-63.5,160.0],[-63.0809,154.554],[-62.65,149.8],[-62.394,146.945]]
const EAST_OFFSETS := [4.15,4.2,4.05,3.22,2.66,2.33,2.05,2.12,2.45,2.55,2.65]
var journeys := []
var cells: Node
var audience := []
var material_rows := {}
var material_surfaces := {}
var cell_visit := {}
var the_actor: Node3D
var crossing_frames := []

func vector_goal(en: Array) -> Vector3:
	return Vector3(float(en[0]),0,-float(en[1]))

func settled_cell() -> Dictionary:
	for tick in 2400:
		await process_frame
		var state: Dictionary = cells.snapshot()
		if state.wanted.size()==5 and state.high.size()==5 and state.pending.is_empty() and state.wanted.all(func(i):return i in state.high):
			return {"wanted":state.wanted,"high":state.high,"errors":state.errors,"resident":state.resident}
	return {"errors":["cell timeout"]}

func inspect_materials() -> void:
	var group := scene.get_node("City/OuterDistrict500/MatijieR066") as Node3D
	var street_meshes := group.find_children("*R066_*", "MeshInstance3D", true, false)
	# The planted beds and several original street finishes now also occur in the Dec03 layer.
	var repairs := scene.get_node_or_null("City/OuterDistrict500/Dec03MatiHousingAndEdges")
	if repairs != null:
		street_meshes.append_array(repairs.find_children("*", "MeshInstance3D", true, false))
	for part: MeshInstance3D in street_meshes:
		if not part.mesh:continue
		for index in part.mesh.get_surface_count():
			var mat := part.get_active_material(index) as StandardMaterial3D
			if mat == null or not mat.resource_name.begins_with("R066 "):continue
			var arrays := part.mesh.surface_get_arrays(index)
			var tex: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
			var rect := Rect2(tex[0],Vector2.ZERO) if not tex.is_empty() else Rect2()
			for uv in tex:rect=rect.expand(uv)
			var row := {"owner":str(part.name),"uv_span":[rect.size.x,rect.size.y],
				"albedo":mat.albedo_texture.resource_path if mat.albedo_texture else "",
				"normal":mat.normal_texture.resource_path if mat.normal_enabled and mat.normal_texture else "",
				"roughness":mat.roughness_texture.resource_path if mat.roughness_texture else ""}
			material_rows[mat.resource_name] = row
			var key := "%s/%s[%d]" % [scene.get_path_to(part), mat.resource_name, index]
			material_surfaces[key] = row

func has_runtime_maps(row: Dictionary) -> bool:
	return row.albedo != "" and row.normal != "" and row.roughness != "" and row.uv_span[0] > .001 and row.uv_span[1] > .001

func view(label: String, look: Array) -> void:
	the_actor.aim_route_test(vector_goal(look))
	await frames(3)
	var state := await settled_cell()
	check(label+"_paged",state.errors.is_empty(),state)
	if not state.errors.is_empty():return
	inspect_materials()
	var pos: Array = enu(the_actor.body.global_position)
	var camera: Camera3D=the_actor.camera
	var row := {"id":label,"foot_enu":pos,"camera_enu":enu(camera.global_position),"look":look,
		"orientation_godot":[str(camera.global_basis.x),str(camera.global_basis.y),str(camera.global_basis.z)],"cell":state}
	if graphics and label in ["01-upstream","down-2","down-8","up-4"]:
		RenderingServer.force_draw(false,1.0/60.0)
		var filename := label+".png"
		var code:=root.get_texture().get_image().save_png(output.path_join(filename))
		check(label+"_image",code==OK)
		row["image"]=filename
	audience.append(row)

func capture_crossing_tick() -> void:
	var foot: Vector3=the_actor.body.global_position
	if crossing_frames.size()>=5 or (crossing_frames.is_empty() and -foot.z>150.17):return
	var tick:=Engine.get_physics_frames()
	RenderingServer.force_draw(false,1.0/60.0)
	var filename:="crossing-%02d.png" % crossing_frames.size()
	var code:=root.get_texture().get_image().save_png(output.path_join(filename))
	var state: Dictionary=cells.snapshot()
	crossing_frames.append({"tick":tick,"image":filename,"written":code==OK,"foot_enu":enu(foot),
		"camera_enu":enu(the_actor.camera.global_position),"wanted":state.wanted,"high":state.high,"pending":state.pending})

func leg(label: String, path: Array) -> bool:
	var goals: Array[Vector3]=[]
	for p: Array in path:goals.append(vector_goal(p))
	var film:=graphics and label=="down_8"
	if film:physics_frame.connect(capture_crossing_tick)
	var result := await leg_without_placement(label,goals)
	if film:
		physics_frame.disconnect(capture_crossing_tick)
		var continuous:=crossing_frames.size()==5
		for i in crossing_frames.size():
			continuous=continuous and crossing_frames[i].written and (i==0 or int(crossing_frames[i].tick)==int(crossing_frames[i-1].tick)+1)
		if continuous:
			continuous=float(crossing_frames[0].foot_enu[1])>=150. and float(crossing_frames[-1].foot_enu[1])<150.
		check("five_consecutive_crossing_ticks",continuous)
	return bool(result["pass"])

func both_ways(label: String, path: Array) -> void:
	var origin: Vector3=the_actor.body.global_position
	var begin:=walks.size()
	var passed := await leg(label+"_out",path.slice(1))
	if passed:
		var rev:=path.duplicate()
		rev.reverse()
		passed=await leg(label+"_back",rev.slice(1))
	var gap: float=the_actor.body.global_position.distance_to(origin)
	check(label+"_closure",passed and gap<.50,{"gap_m":gap})
	journeys.append({"id":label,"legs":walks.slice(begin).map(func(w):return w.id),"gap_m":gap})

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(output)
	graphics=DisplayServer.get_name()!="headless"
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics:root.size=Vector2i(640,400)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	scene.hud.hide()
	the_actor=scene.explorer
	cells=scene.get_node_or_null("DistrictCells")
	if not check("normal_streamer",cells!=null):
		quit(2)
		return
	var origin: Vector3=the_actor.body.global_position
	var start_gap:=Vector2(origin.x,-origin.z).distance_to(Vector2(ROAD[0][0],ROAD[0][1]))
	check("normal_spawn",start_gap<.14 and the_actor.body.is_on_floor(),{"gap_m":start_gap,"foot":enu(origin)})
	var sample:=func() -> void:
		var pt: Vector3=the_actor.body.global_position
		var id:=1+clampi(floori((pt.x+250.)/100.),0,4)+5*clampi(floori((-pt.z+250.)/100.),0,4)
		cell_visit[id]=int(cell_visit.get(id,0))+1
	physics_frame.connect(sample)
	await view("01-upstream",ROAD[1])
	# Stop and photograph the actual moving capsule. Continue from its exact position.
	var cuts: Array = [[0,2],[2,4],[4,6],[6,8],[8,10]]
	for direction: String in ["down","up"]:
		var groups:=cuts.duplicate(true)
		if direction=="up":groups.reverse()
		var initial: Vector3=the_actor.body.global_position
		var start_i:=walks.size()
		for pair: Array in groups:
			if ever_failed:break
			var path: Array=ROAD.slice(pair[0],pair[1]+1)
			if direction=="up":path.reverse()
			if not await leg(direction+"_"+str(pair[0]),path.slice(1)):break
			var next: int=pair[1]+1 if direction=="down" else pair[0]-1
			if next>=ROAD.size():next=ROAD.size()-2
			if next<0:next=1
			await view(direction+"-"+str(pair[0]),ROAD[next])
		journeys.append({"id":"main_"+direction,"start_enu":enu(initial),"end_enu":enu(the_actor.body.global_position),"legs":walks.slice(start_i).map(func(w):return w.id)})
		if direction=="down" and not ever_failed:
			await both_ways("lower_osm_join",[ROAD[-1],[-61.72,143.7],[-59.1,140.],[-57.53,137.4],[-55.9459,135.8304]])
	check("main_round_trip",the_actor.body.global_position.distance_to(origin)<.50,enu(the_actor.body.global_position))
	check("grid_22_and_17",cell_visit.has(22) and cell_visit.has(17),cell_visit)
	var footway: Array=[ROAD[0]]
	for i in ROAD.size():footway.append([float(ROAD[i][0])+float(EAST_OFFSETS[i])+.63,ROAD[i][1]])
	if not ever_failed:await both_ways("east_footway",footway)
	var historic: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/mati-34-35.json")).walks
	if not ever_failed:
		var join34: Array=ROAD.slice(0,7)
		join34.append_array([[-65.20,165.02],[-66.96,164.99],[-68.58,164.56]])
		join34.append_array(historic["34"])
		await both_ways("old_34_join",join34)
	if not ever_failed:
		var join35: Array=ROAD.slice(0,4)
		join35.append_array(historic["35"])
		await both_ways("old_35_join",join35)
	physics_frame.disconnect(sample)
	the_actor.end_route_test()
	var art_plan: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/matijie-r066.json"))
	var district := scene.get_node("City/OuterDistrict500")
	var group := district.get_node("MatijieR066")
	var tree_names: Array = art_plan.trees.map(func(tree):return tree.name)
	var stems_found := tree_names.filter(func(name):return group.has_node(NodePath(name)))
	check("installed_original_tree_stems",stems_found.size()==tree_names.size(),stems_found)
	var inherited := district.find_child("Outer500_Street_furniture",true,false) as MeshInstance3D
	var live_surfaces := []
	for i in inherited.mesh.get_surface_count():
		var surface := inherited.mesh.surface_get_material(i)
		live_surfaces.append(str(surface.resource_name) if surface else "")
	check("inherited_furniture_surfaces",live_surfaces.size()==art_plan.borrowed_materials["Outer500_Street_furniture"].size() and not live_surfaces.has(""),live_surfaces)
	var all_present: bool = art_plan.pbr_maps.keys().all(func(k):return material_rows.has(k))
	check("runtime_textures_and_uv", all_present and material_surfaces.values().all(has_runtime_maps), material_rows.size())
	var record:={"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"mode":OS.get_cmdline_user_args(),
		"renderer":RenderingServer.get_current_rendering_method(),"device":RenderingServer.get_video_adapter_name(),"native":graphics,
		"spawn_enu":enu(origin),"teleports_between_legs":0,"cell_ticks":cell_visit,"journeys":journeys,"checks":checks,
		"walks":walks,"frames":audience,"consecutive_crossing":crossing_frames,"materials":material_rows,"material_surfaces":material_surfaces,"passed":not ever_failed}
	FileAccess.open(output.path_join("r066-walk.json"),FileAccess.WRITE).store_string(JSON.stringify(record," "))
	print("R066_WALK ",journeys.size()," legs ",walks.size()," cells ",cell_visit," passed ",not ever_failed)
	quit(2 if ever_failed else 0)
