extends "../../continuous_site_walk.gd"
## One first_shift explorer starts at the registered plot-43 street spawn.
## Reverse the same waypoints where the player actually reaches each end.
const SPAWN := Vector2(105.06,162.10)
var journeys := []
var pictures := []
var body_id: int
var max_tick_m := 0.0
var previous_foot: Vector3
var first_tick: int

func survey_foot() -> void:
	var foot: Vector3 = scene.explorer.body.global_position
	max_tick_m = maxf(max_tick_m, previous_foot.distance_to(foot))
	previous_foot = foot

func local_goal(u: float, v: float) -> Vector3:
	var axis := Vector2(3.29,1.62).normalized()
	var en := Vector2(105.56,164.43) + axis*u + Vector2(-axis.y,axis.x)*v
	return Vector3(en.x,0,-en.y)

func vector_en(x: float, n: float) -> Vector3:
	return Vector3(x,0,-n)

func run_leg(label: String, goals: Array) -> bool:
	var report := await leg_without_placement(label,goals)
	return bool(report["pass"])

func there_and_back(label: String, path: Array, photo: String = "") -> bool:
	var start: Vector3 = scene.explorer.body.global_position
	var complete := await run_leg(label+"_out",path.slice(1))
	if complete:
		if graphics and not photo.is_empty():
			await photograph(photo, path[-2])
		var reversed := path.duplicate()
		reversed.reverse()
		complete = await run_leg(label+"_back",reversed.slice(1))
	var gap := start.distance_to(scene.explorer.body.global_position)
	check(label+"_closure",complete and gap < .5,{"gap_m":gap})
	journeys.append({"route":label,"returned":complete,"gap_m":gap})
	return complete

func photograph(label: String, look: Vector3) -> void:
	scene.explorer.aim_route_test(look)
	await frames(3)
	var pager := scene.get_node("DistrictCells")
	var ready := false
	for i in 2000:
		await process_frame
		var state: Dictionary = pager.snapshot()
		if state.pending.is_empty() and state.high.size()==5 and state.wanted.all(func(id):return id in state.high):
			ready = true
			break
	check(label+"_cells",ready)
	RenderingServer.force_draw(false,1.0/60.0)
	var error := root.get_texture().get_image().save_png(output.path_join(label+".png"))
	check(label+"_frame",error==OK)
	pictures.append({"name":label,"foot":enu(scene.explorer.body.global_position),"eye":enu(scene.explorer.camera.global_position),
		"basis":str(scene.explorer.camera.global_basis),"tick":Engine.get_physics_frames()})

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	graphics=DisplayServer.get_name()!="headless"
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics: root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"): await physics_frame
	await frames(24)
	scene.hud.hide()
	var actor=scene.explorer
	body_id=actor.body.get_instance_id()
	var origin: Vector3=actor.body.global_position
	var gap:=Vector2(origin.x,-origin.z).distance_to(SPAWN)
	var active:=check("normal_43_spawn",actor.walking and actor.body.is_on_floor() and gap<.18,{"gap":gap,"foot":enu(origin)})
	previous_foot=origin
	first_tick=Engine.get_physics_frames()
	physics_frame.connect(survey_foot)
	var west_eye:=vector_en(97.347928,153.359070)
	var centre_eye:=vector_en(110.951063,161.256022)
	var east_eye:=vector_en(120.58711,166.98925)
	var approach: Array=[origin,local_goal(-3,-3),local_goal(-6.4,-5.46),local_goal(-9,-5.99),west_eye]
	var lane: Array=[west_eye,local_goal(-9,-6.10),local_goal(-5,-5.82),local_goal(-1,-5.54),centre_eye,
		local_goal(7.2,-4.98),local_goal(11.0,-4.62),east_eye]
	var stair_link: Array=[east_eye,local_goal(16.45,-4.16),local_goal(17.3,-3.08),local_goal(16.8,-1.57)]
	var parent_stair: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/matix_streets.json")).rear_stair
	var stair: Array=[]
	for point: Array in parent_stair.path_east_north_up: stair.push_front(vector_en(point[0],point[1]))
	if active: active=await run_leg("spawn_to_west_eye",approach.slice(1))
	if active: active=await run_leg("lane_west_to_east",lane.slice(1))
	if active and graphics: await photograph("eastern_station_look_back",centre_eye)
	if active: active=await run_leg("street_to_stair_toe",stair_link.slice(1))
	if active: active=await there_and_back("two_flights",stair,"at_rear_door")
	stair_link.reverse()
	if active: active=await run_leg("stair_to_same_street",stair_link.slice(1))
	lane.reverse()
	if active: active=await run_leg("lane_east_to_west",lane.slice(1))
	if active and graphics: await photograph("western_station_return",centre_eye)
	approach.reverse()
	if active: active=await run_leg("west_eye_to_spawn",approach.slice(1))
	var entrance: Array=[origin,local_goal(.5,-1.5),local_goal(1.82,-.86),local_goal(1.82,-.19),local_goal(1.82,.32),local_goal(1.82,.67),local_goal(1.82,.97)]
	if active: active=await there_and_back("shop_steps",entrance,"at_shop_threshold")
	physics_frame.disconnect(survey_foot)
	check("same_player_and_street",active and body_id==actor.body.get_instance_id() and actor.body.global_position.distance_to(origin)<.5)
	FileAccess.open(output.path_join("shop-walk.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),
		"device":RenderingServer.get_video_adapter_name(),"root_body_id":body_id,"end_body_id":actor.body.get_instance_id(),
		"start_enu":enu(origin),"end_enu":enu(actor.body.global_position),"start_tick":first_tick,"end_tick":Engine.get_physics_frames(),
		"teleports_between_legs":0,"max_frame_displacement_m":max_tick_m,"journeys":journeys,"walks":walks,"pictures":pictures,"checks":checks}," "))
	quit(2 if ever_failed else 0)
