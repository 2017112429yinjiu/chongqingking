extends "res://../../scene_r24/day_one/verify.gd"
## Independently start each direction, then use only throttle, steering and brake.
const COURSE="res://../../scene_r24/district_refresh/player_return22/east_road_seam/courses.json"
const ROAD_NAMES=["COL_Road_1189963547_0_asphalt","COL_Road_1189963552_0_asphalt","COL_NanquGrade_EastApproachingBranch",
	"COL_Road_59146775_1_asphalt","COL_R24_LinkDeck_R24_link_asphalt","COL_EastSeam_Nanqu","COL_EastSeam_ZhongxingSouth",
	"COL_EastSeam_ZhongxingNorth","COL_EastSeam_Jiefang"]

func world(p:Array)->Vector3:return Vector3(p[0],p[2],-float(p[1]))
func enu(p:Vector3)->Array:return [p.x,-p.z,p.y]

func look_down(p:Vector3,above:float,below:float)->Dictionary:
	var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*above,p-Vector3.UP*below,1)
	ray.hit_back_faces=false
	var hit:=scene.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty():return {}
	return {"owner":str(hit.collider.get_parent().name),"enu":enu(hit.position),"normal_y":hit.normal.y}

func wheel(which: Node3D)->Dictionary:
	var p:=which.global_position
	var ray:=look_down(p,.15,1.6)
	return {"centre":enu(p),"floor":ray,"axle_above_floor_m":p.y-float(ray.enu[2]) if not ray.is_empty() else null}

func run_course(path:Array,cross_boundary:bool,upper:bool)->Dictionary:
	var start:=world(path[0]);var aim:=world(path[1])-start
	var floor_hit:=look_down(start,1.4,2.6)
	if floor_hit.is_empty():return {"pass":false,"missing_start":path[0]}
	bike.global_position=world(floor_hit.enu)+Vector3.UP*.18
	bike.rotation=Vector3(0,atan2(-aim.x,-aim.z),0)
	bike.velocity=Vector3.ZERO;bike.speed=0.;bike.last_obstacle={}
	bike.test_throttle=0.;bike.test_steer=0.;bike.test_brake=true
	await frames(25)
	var initial:=enu(bike.global_position)
	var stable:=bike.is_on_floor() and not bike.is_on_wall()
	var destination:=1;var waiting:=0;var best:=INF
	var travelled:=0.;var air:=0;var invalid:=0;var actual:=0
	var touched:Dictionary={};var crossings:Dictionary={"front":[],"rear":[]}
	var trace:=[];var near_seam:=[];var airborne_samples:=[];var last_positions:Dictionary={}
	var minimum_e:=bike.global_position.x;var maximum_e:=minimum_e
	var max_unsupported_run:=0;var unsupported_run:=0
	for tick in 5600:
		var xy:Vector3=world(path[destination])-bike.global_position;xy.y=0.
		var distance:=xy.length()
		if distance<.57:
			destination+=1
			if destination==path.size():break
			best=INF;waiting=0
			continue
		if distance<best-.025:best=distance;waiting=0
		else:waiting+=1
		if waiting>190:break
		var angle:float=(-bike.global_basis.z).signed_angle_to(xy.normalized(),Vector3.UP)
		bike.test_steer=clampf(angle*2.7,-1.,1.)
		var limit:=2.35 if absf(angle)>.21 else 3.15
		bike.test_brake=bike.speed>limit+.14
		bike.test_throttle=1. if bike.speed<limit else 0.
		var old:Vector3=bike.global_position
		await physics_frame
		var p:Vector3=bike.global_position
		travelled+=p.distance_to(old);air+=int(not bike.is_on_floor())
		minimum_e=minf(minimum_e,p.x);maximum_e=maxf(maximum_e,p.x)
		var discs:={"front":wheel(bike.articulation.front_wheel),"rear":wheel(bike.articulation.rear_wheel)}
		var correct:=true
		for key:String in discs:
			var sample:Dictionary=discs[key]
			var owner:String=sample.floor.get("owner","")
			touched[owner]=int(touched.get(owner,0))+1
			if owner not in (["COL_Road_59146775_1_asphalt","COL_R24_LinkDeck_R24_link_asphalt"] if upper else ROAD_NAMES):correct=false
			if not upper and owner in ["COL_Road_59146775_1_asphalt","COL_R24_LinkDeck_R24_link_asphalt"]:correct=false
			if last_positions.has(key):
				var prev:Dictionary=last_positions[key]
				if (float(prev.centre[0])-100.)*(float(sample.centre[0])-100.)<=0. and float(prev.centre[0])!=float(sample.centre[0]):
					crossings[key].append({"tick":tick,"from":prev,"to":sample,"grounded":bike.is_on_floor()})
			last_positions[key]=sample
		actual+=1
		if not correct:invalid+=1;unsupported_run+=1;max_unsupported_run=maxi(max_unsupported_run,unsupported_run)
		else:unsupported_run=0
		var record:={"tick":tick,"body_enu":enu(p),"floor":bike.is_on_floor(),"wheels":discs}
		if not bike.is_on_floor():
			airborne_samples.append({"frame":record,"velocity_enu":enu(bike.velocity),"recent_obstacle":bike.last_obstacle.duplicate(true)})
		if tick%12==0:trace.append(record)
		if absf(p.x-100.)<2.2:near_seam.append(record)
	bike.test_brake=true;bike.test_throttle=0.;bike.test_steer=0.
	await frames(22)
	var passed:=stable and destination==path.size() and air<=4 and invalid==0
	if cross_boundary:passed=passed and not crossings.front.is_empty() and not crossings.rear.is_empty()
	return {"pass":passed,"stable_start":stable,"start_enu":initial,"stop_enu":enu(bike.global_position),"distance_m":travelled,
		"reached":destination-1,"targets":path.size()-1,"airborne_frames":air,"ticks":actual,"either_wheel_off_named_road_ticks":invalid,
		"max_consecutive_off_road":max_unsupported_run,"wheel_owners":touched,"min_max_body_e":[minimum_e,maximum_e],
		"wheel_crossings_e100":crossings,"airborne_samples":airborne_samples,"trace":trace,"every_tick_near_e100":near_seam,"last_obstacle":bike.last_obstacle.duplicate(true)}

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24);game=scene.gameplay;bike=game.scooter
	check("normal_rider_mounted",bike.enter(game.actor))
	bike.automation=true
	var spec_path:=COURSE
	if "--seam-wheel-margins" in OS.get_cmdline_user_args():
		spec_path=COURSE.get_base_dir().path_join("margin-courses.json")
	var courses:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(spec_path))
	var results:Dictionary={}
	for name:String in courses:
		var spec:Dictionary=courses[name]
		var result:Dictionary={}
		for direction in ["out","back"]:
			var path:Array=spec.points.duplicate(true)
			if direction=="back":path.reverse()
			var leg:Dictionary=await run_course(path,spec.cross_e100,name=="existing-upper-bridge")
			result[direction]=leg
			check(name+"_"+direction,leg.pass,{"distance":leg.get("distance_m",0.),"reached":leg.get("reached",0),"off_road_ticks":leg.get("either_wheel_off_named_road_ticks",-1)})
		results[name]=result
		FileAccess.open(output.path_join("wheel-rides.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,
			"first_shift":scene.scene_file_path,"controller":bike.get_script().resource_path,"wheels":"ArticulatedScooter WheelFront / WheelRear, physical world mask 1",
			"placements_per_direction":1,"placements_during_drive":0,"physics_hz":Engine.physics_ticks_per_second,"checks":checks,"runs":results}))
	quit(2 if ever_failed else 0)
