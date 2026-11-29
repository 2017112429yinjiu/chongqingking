extends "../east_road_seam/rides.gd"
## The stock actor mounts the stock scooter; only throttle, steering and brake act after initial placement.
const GUIDE := "res://../../scene_r24/district_refresh/player_return22/east_residential_seam/guide.json"
const WEARING := ["COL_Road_734116595_0_asphalt","COL_Residential734_Road","COL_Residential734_Mouth","COL_Road_176034707_0_asphalt","COL_Yard20_CornerSurface"]
const TYRE_RADIUS := .236
var outer_mask: Image

func terrain_asphalt(point: Array) -> bool:
	var x:=clampi(floori((float(point[0])+250.)*outer_mask.get_width()/500.),0,outer_mask.get_width()-1)
	var y:=clampi(floori((250.-float(point[1]))*outer_mask.get_height()/500.),0,outer_mask.get_height()-1)
	return outer_mask.get_pixel(x,y).r >= .65

func drive_residential(route: Array) -> Dictionary:
	var initial:=world(route[0]); var aim:=world(route[1])-initial
	var h:=look_down(initial,1.6,2.6)
	if h.is_empty():return {"pass":false,"missing_start":route[0]}
	bike.global_position=world(h.enu)+Vector3.UP*.18
	bike.rotation=Vector3(0.,atan2(-aim.x,-aim.z),0.)
	bike.velocity=Vector3.ZERO;bike.speed=0.;bike.parked=false;bike.last_obstacle={}
	bike.test_throttle=0.;bike.test_steer=0.;bike.test_brake=true
	await frames(25)
	var stable:=bike.is_on_floor() and not bike.is_on_wall()
	var start:=enu(bike.global_position)
	var next:=1;var idle:=0;var best:=INF;var distance:=0.;var ticks:=0
	var air:=0;var air_run:=0;var longest:=0;var seam_air:=0;var unsupported:=0
	var collisions:=[];var recorded:={};var trace:=[];var near_seam:=[]
	var heights:={"front":[],"rear":[]};var jumps:={"front":0.,"rear":0.}
	var previous:={};var crossed:={"front":[],"rear":[]};var old_side_faces:=0
	var obstacle_changes:=[];var last_report:={};var owners:={}
	for input_index in 3800:
		var offset:=world(route[next])-bike.global_position;offset.y=0.
		if offset.length()<.54:
			next+=1
			if next==route.size():break
			best=INF;idle=0
			continue
		if offset.length()<best-.025:best=offset.length();idle=0
		else:idle+=1
		if idle>190:break
		var angle:float=(-bike.global_basis.z).signed_angle_to(offset.normalized(),Vector3.UP)
		bike.test_steer=clampf(angle*2.7,-1.,1.)
		var limit:=2.35 if absf(angle)>.21 else 3.15
		bike.test_brake=bike.speed>limit+.14
		bike.test_throttle=1. if bike.speed<limit else 0.
		var prior:Vector3=bike.global_position
		await physics_frame
		ticks+=1
		var at:Vector3=bike.global_position
		distance+=prior.distance_to(at)
		var grounded:bool=bike.is_on_floor()
		air_run=0 if grounded else air_run+1;longest=maxi(longest,air_run)
		if not grounded:air+=1
		var in_seam:=absf(at.x-100.)<2.35
		if in_seam and not grounded:seam_air+=1
		var axles:={"front":wheel(bike.articulation.front_wheel),"rear":wheel(bike.articulation.rear_wheel)}
		var road_both:=true
		for id:String in axles:
			var tyre:Dictionary=axles[id]
			var owner:String=tyre.floor.get("owner","")
			owners[owner]=int(owners.get(owner,0))+1
			var wearing:bool=owner in WEARING or (owner.begins_with("COL_Outer500_Surface_") and terrain_asphalt(tyre.floor.enu))
			if not wearing:road_both=false
			if tyre.axle_above_floor_m!=null:
				tyre["rolling_radius_m"]=TYRE_RADIUS
				tyre["vertical_axle_minus_radius_m"]=float(tyre.axle_above_floor_m)-TYRE_RADIUS
				if in_seam:heights[id].append(tyre.vertical_axle_minus_radius_m)
			if previous.has(id):
				var old:Dictionary=previous[id]
				if (float(old.centre[0])-100.)*(float(tyre.centre[0])-100.)<=0. and float(old.centre[0])!=float(tyre.centre[0]):
					crossed[id].append({"tick":ticks,"before":old,"after":tyre,"chassis_on_floor":grounded})
				if in_seam and tyre.has("vertical_axle_minus_radius_m") and old.has("vertical_axle_minus_radius_m"):
					jumps[id]=maxf(jumps[id],absf(float(tyre.vertical_axle_minus_radius_m)-float(old.vertical_axle_minus_radius_m)))
			previous[id]=tyre
		unsupported+=int(not road_both)
		for i in bike.get_slide_collision_count():
			var hit:KinematicCollision3D=bike.get_slide_collision(i)
			if absf(hit.get_normal().y)>.66:continue
			var owner:=str(hit.get_collider().get_parent().name)
			var pt:=hit.get_position()
			if owner=="COL_Road_734116595_0_asphalt" and absf(pt.x-100.)<2.4:old_side_faces+=1
			var key:=owner+str(pt.snapped(Vector3.ONE*.04))
			if not recorded.has(key):
				collisions.append({"tick":ticks,"owner":owner,"at_enu":enu(pt),"normal_enu":enu(hit.get_normal())})
				recorded[key]=true
		if in_seam and bike.last_obstacle!=last_report:
			last_report=bike.last_obstacle.duplicate(true)
			obstacle_changes.append({"tick":ticks,"body_enu":enu(at),"controller_obstacle":last_report})
		var record:={"tick":ticks,"body_enu":enu(at),"floor":grounded,"speed_m_s":bike.speed,"velocity_enu":enu(bike.velocity),"wheels":axles}
		if in_seam:near_seam.append(record)
		if in_seam or not grounded or ticks%12==0:trace.append(record)
	bike.test_throttle=0.;bike.test_steer=0.;bike.test_brake=true
	await frames(22)
	for k:String in heights:heights[k].sort()
	var spans:={}
	for k:String in heights:
		var values:Array=heights[k]
		if not values.is_empty():spans[k]={"min":values.front(),"max":values.back(),"samples":values.size(),"max_tick_change_m":jumps[k]}
	var success:bool=stable and next==route.size() and longest==0 and old_side_faces==0 and not crossed.front.is_empty() and not crossed.rear.is_empty()
	return {"pass":success,"arrived":next==route.size(),"stable_start":stable,"targets":route.size()-1,"reached":next-1,"ticks":ticks,"distance_m":distance,
		"start_enu":start,"stop_enu":enu(bike.global_position),"airborne_ticks":air,"longest_contiguous_airborne_ticks":longest,"airborne_at_old_seam":seam_air,
		"max_vertical_tyre_change_and_clearance_at_seam_m":spans,"old_asphalt_end_wall_contacts":old_side_faces,"other_or_soil_wheel_ticks":unsupported,
		"side_contacts":collisions,"last_obstacle":bike.last_obstacle,"controller_obstacles_at_seam":obstacle_changes,
		"wheel_support_owners":owners,"wheel_crossings_e100":crossed,"every_tick_at_e100":near_seam,"trace":trace}

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	outer_mask=Image.load_from_file(ProjectSettings.globalize_path("res://assets/district_500/surface_mask.png"))
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24);game=scene.gameplay;bike=game.scooter
	check("regular_actor_mounted",bike.enter(game.actor))
	bike.automation=true
	var guide:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(GUIDE))
	var out:={"engine":Engine.get_version_info().string,"scene":scene.scene_file_path,"physics_hz":Engine.physics_ticks_per_second,
		"args":Array(OS.get_cmdline_user_args()),"controller":bike.get_script().resource_path,"entry_mode":"explore" if "--explore-500" in OS.get_cmdline_user_args() else "first_shift",
		"placement":"one per direction, zero during each drive","runs":{}}
	for direction:String in ["out","back"]:
		var route:Array=guide.wheel_course_enu.duplicate(true)
		if direction=="back":route.reverse()
		var leg:=await drive_residential(route)
		check("residential_"+direction,leg.pass,{"arrived":leg.get("arrived",false),"air_run":leg.get("longest_contiguous_airborne_ticks",-1),"wall_contacts":leg.get("old_asphalt_end_wall_contacts",-1)})
		out.runs[direction]=leg
		out["checks"]=checks
		FileAccess.open(output.path_join("ride.json"),FileAccess.WRITE).store_string(JSON.stringify(out))
	quit(2 if ever_failed else 0)
