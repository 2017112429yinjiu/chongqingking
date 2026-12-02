extends "../../continuous_site_walk.gd"
## A single physics body walks from the standard street spawn to the school wing and back.
var venue
var actor
var route_log: Array = []
var shots: Array = []
var distance_by_leg := {"out":0.0,"back":0.0}
var samples: Array = []

func plaza(u: float,v: float) -> Vector3:
	var along:=Vector2(2.12,1.70).normalized()
	var xy:=Vector2(89.55,188.28)+along*u+Vector2(-along.y,along.x)*v
	return Vector3(xy.x,43.46,-xy.y)

func photo(id: String,target: Variant=null) -> void:
	if not graphics:return
	if target!=null:
		actor.camera.look_at(target,Vector3.UP)
		actor._sync_angles()
	await process_frame
	RenderingServer.force_draw(false,1.0/60.0)
	await process_frame
	RenderingServer.force_draw(false,1.0/60.0)
	var raw:Image=root.get_texture().get_image()
	var error:=raw.save_png(output.path_join(id+".png"))
	check(id+"_saved",error==OK)
	shots.append({"frame":id+".png","tick":Engine.get_physics_frames(),"in_game_yard":venue.inside,
			"body":actor.body.get_instance_id(),"camera":actor.camera.get_instance_id(),
			"player_eye_world_xyz":vec(actor.camera.global_position),"view_forward":vec(-actor.camera.global_basis.z),
			"eye_height_m":actor.camera.global_position.y-actor.body.global_position.y,
			"width":raw.get_width(),"height":raw.get_height(),"vertical_fov":actor.camera.fov})

func vec(p: Vector3) -> Array:return [p.x,p.y,p.z]

func walk_section(leg: String,label: String,goals: Array) -> bool:
	var tick0:=Engine.get_physics_frames()
	var previous:Vector3=venue.to_gate(actor.body.global_position)
	var distance:=0.0
	var largest_stride:=0.0
	var reached:=0
	var contacts: Array=[]
	var max_off:=0
	var off:=0
	actor.automation_driving=true
	actor.automation_axis=Vector2(0,-1)
	for goal: Vector3 in goals:
		for j in range(360):
			actor.aim_route_test(goal)
			await physics_frame
			var p: Vector3=venue.to_gate(actor.body.global_position)
			distance+=Vector2(p.x-previous.x,p.z-previous.z).length()
			largest_stride=maxf(largest_stride,p.distance_to(previous))
			previous=p
			off=0 if actor.body.is_on_floor() else off+1
			max_off=maxi(max_off,off)
			if j%12==0:
				samples.append({"tick":Engine.get_physics_frames(),"stage":label,"inside":venue.inside,"local_xyz":vec(p),"on_floor":actor.body.is_on_floor()})
			var now: Vector3=actor.body.global_position
			if Vector2(now.x-goal.x,now.z-goal.z).length()<.18:
				reached+=1
				break
			if j==359:
				for i in actor.body.get_slide_collision_count():
					var hit:KinematicCollision3D=actor.body.get_slide_collision(i)
					contacts.append({"owner":str(hit.get_collider().get_parent().name),
							"point":vec(hit.get_position()),"normal":vec(hit.get_normal())})
		if reached<goals.find(goal)+1:break
	actor.automation_axis=Vector2.ZERO
	for i in 10:
		await physics_frame
		var p:Vector3=venue.to_gate(actor.body.global_position)
		distance+=Vector2(p.x-previous.x,p.z-previous.z).length()
		previous=p
	var ok:bool=reached==goals.size() and actor.body.is_on_floor() and largest_stride<.45
	distance_by_leg[leg]+=distance
	var result:={"leg":leg,"stage":label,"reached":reached,"goals":goals.size(),"metres":distance,"ticks":Engine.get_physics_frames()-tick0,
			"max_local_step_m":largest_stride,"max_unfloored_ticks":max_off,"stage_end_local":vec(previous),"stall_hits":contacts}
	route_log.append(result)
	check(label,ok,result)
	return ok

func surface_audit() -> Dictionary:
	var audit: Dictionary = {}
	var problems: Array = []
	for part: MeshInstance3D in venue.yard.find_children("*","MeshInstance3D",true,false):
		for slot in part.mesh.get_surface_count():
			var mat := part.get_active_material(slot) as BaseMaterial3D
			if not mat or not mat.albedo_texture:
				problems.append([part.name,slot,"missing albedo"])
				continue
			var uv: PackedVector2Array = part.mesh.surface_get_arrays(slot)[Mesh.ARRAY_TEX_UV]
			if uv.is_empty():
				problems.append([part.name,slot,"missing UV"])
				continue
			var bounds := Rect2(uv[0],Vector2.ZERO)
			for at in uv:bounds=bounds.expand(at)
			if bounds.get_area()<.00001:problems.append([part.name,slot,"collapsed UV"])
			var tagged := String(mat.resource_name)
			if tagged not in ["Building","Gate","Yard"] and (not mat.normal_enabled or not mat.normal_texture):
				problems.append([tagged,"missing surface normal"])
			audit[tagged]={"example_mesh":str(part.name),"albedo_pixels":str(mat.albedo_texture.get_size()),
					"normal_bound":mat.normal_enabled and mat.normal_texture!=null,"uv_corners":uv.size()}
	check("game_yard_live_materials",problems.is_empty() and audit.size()==19,{"problems":problems,"finishes":audit.size()})
	return audit

func registered_street() -> void:
	if not graphics:return
	var path: String = get_script().resource_path.get_base_dir().path_join("../school_sidewalk/views.json")
	var views: Array=JSON.parse_string(FileAccess.get_file_as_string(path)).views
	root.size=Vector2i(800,500)
	var camera:=Camera3D.new()
	camera.cull_mask=actor.camera.cull_mask & ~actor.FIRST_PERSON_BODY_LAYER
	scene.add_child(camera)
	camera.make_current()
	for station: Dictionary in views:
		var e: Array=station.eye_enu
		var t: Array=station.target_enu
		camera.global_position=Vector3(e[0],e[2],-e[1])
		camera.look_at(Vector3(t[0],t[2],-t[1]))
		camera.fov=station.fov_deg
		await process_frame
		RenderingServer.force_draw(false,1.0/60.0)
		var img:=root.get_texture().get_image()
		var id: String="fixed-"+station.id+".png"
		check(id,img.save_png(output.path_join(id))==OK)
	actor.camera.make_current()
	camera.queue_free()

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	graphics=DisplayServer.get_name()!="headless"
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics:root.size=Vector2i(960,600)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	var timeout:=0
	while not scene.get("gameplay") and timeout<1200:
		await physics_frame
		timeout+=1
	if not check("first_shift_ready",scene.get("gameplay")!=null):
		quit(2)
		return
	await frames(32)
	actor=scene.explorer
	venue=scene.get_node("SchoolCourt")
	if "--school-materials-only" in OS.get_cmdline_user_args():
		var live := surface_audit()
		var sample := {"scene":scene.scene_file_path,"renderer":RenderingServer.get_current_rendering_method(),
				"device":RenderingServer.get_video_adapter_name(),"materials":live,"checks":checks}
		FileAccess.open(output.path_join("materials.json"),FileAccess.WRITE).store_string(JSON.stringify(sample,"  ")+"\n")
		quit(2 if ever_failed else 0)
		return
	check("single_physical_campus",venue.yard.get_world_3d()==scene.get_world_3d() and not venue.yard.find_child("*Viewport*",true,false) and venue.court_pose.origin.distance_to(venue.gate_pose.origin)<80.0)
	var start:Vector3=actor.body.global_position
	var player:int=actor.body.get_instance_id()
	var start_camera:int=actor.camera.get_instance_id()
	var plan:=plaza(1.53,-2.78)
	var spawn_error:=Vector2(start.x-plan.x,start.z-plan.z).length()
	var good:=check("normal_street_spawn",actor.walking and actor.body.is_on_floor() and spawn_error<.18,spawn_error)
	var cache=scene.get_node_or_null("DistrictCells")
	check("production_district_cells",cache!=null and cache.cells.size()==25)
	await photo("01-street")
	scene.hud.hide()
	var apron:=[plaza(1.52,-.62),plaza(1.52,.34),plaza(1.52,.80),plaza(1.52,1.40),plaza(.64,2.08),plaza(-.76,2.91)]
	var through:=[venue.local_goal(0,-1.08),venue.local_goal(0,.64),venue.link[1]]
	var on_court: Array=venue.link.slice(2)+[venue.court_goal(1.84,6.30),venue.court_goal(.48,12.9)]
	var to_wing:=[venue.court_goal(-2.1,18.66),venue.court_goal(-1.57,22.66),venue.court_goal(-1.44,24.52)]
	if good:good=await walk_section("out","street_to_left_turn",apron)
	if good:
		await photo("02-left-facing-open-gates",venue.local_goal(0,5.6,1.44))
		good=await walk_section("out","through_open_leaves",through)
	if good:
		good=check("entered_original_yard",venue.inside and venue.crossings.size()==1)
		await photo("03-just-inside",venue.link[4]+Vector3.UP*1.40)
	if good:good=await walk_section("out","walk_onto_ball_court",on_court)
	if good:
		await photo("04-court-and-hoop",venue.court_goal(8.15,15.41,2.31))
		good=await walk_section("out","reach_teaching_wing_arcade",to_wing)
	if good:
		await photo("05-arcade-look-back",venue.court_goal(.4,3.4,1.28))
		var reverse_court: Array=on_court.slice(0,-1)
		reverse_court.reverse()
		var way_back: Array=[to_wing[1],to_wing[0],on_court[-1]]+reverse_court+[through[2]]
		good=await walk_section("back","court_back_to_gateway",way_back)
	if good:
		await photo("06-return-to-street-gate",venue.local_goal(0,-3.4,1.48))
		good=await walk_section("back","return_through_same_leaves",[through[1],through[0],apron[-1]])
	if good:
		good=check("returned_to_forecourt",not venue.inside and venue.crossings.size()==2)
		await photo("07-back-at-left-turn",plaza(2.5,-1.35)+Vector3.UP*.68)
	if good:
		apron.reverse()
		good=await walk_section("back","descend_to_original_street",apron.slice(1)+[start])
	if good:
		await photo("08-street-look-back",plaza(.0,1.66)+Vector3.UP*1.35)
	actor.end_route_test()
	var gap:=start.distance_to(actor.body.global_position)
	check("same_street_character_and_camera",good and gap<.38 and player==actor.body.get_instance_id() and start_camera==actor.camera.get_instance_id(),gap)
	var materials := surface_audit()
	await registered_street()
	var report:={"live_finishes":materials,"scene":scene.scene_file_path,"school_space":"original fictional game court","engine":Engine.get_version_info().string,
			"renderer":RenderingServer.get_current_rendering_method(),"device":RenderingServer.get_video_adapter_name(),"return_gap_m":gap,
			"start_body":player,"end_body":actor.body.get_instance_id(),"camera":start_camera,"start_placements_by_test":0,
			"between_leg_placements":0,"gate_crossings":venue.crossings,"world_translation_applied":false,"distance_m":distance_by_leg,
			"tests":checks,"stages":route_log,"keyframes":shots,"samples":samples}
	FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  ")+"\n")
	quit(2 if ever_failed else 0)
