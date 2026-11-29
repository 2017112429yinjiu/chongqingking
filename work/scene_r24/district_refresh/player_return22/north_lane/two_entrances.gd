extends "../../continuous_site_walk.gd"
## Check both apertures of the house in player image 07 with the normal walking body.
var plot: Dictionary
var sections: Dictionary = {}

func station(side:int, distance:float)->Vector3:
	var angle:float=plot.bearing
	var along:=Vector2(cos(angle),sin(angle))
	var cross_axis:=Vector2(-along.y,along.x)
	var base:=Vector2(plot.east_north[0],plot.east_north[1])
	var en:=base+along*float(plot.door_u)+cross_axis*side*(float(plot.depth)*.5+distance)
	return Vector3(en.x,float(plot.height)+.075,-en.y)

func entrance(label:String, side:int, extent:float)->void:
	var route:Array=[]
	var observations:Array=[]
	var distances:Array=[-1.50,-.45,.12,.85,1.39]
	var count:=roundi((extent-1.40)/.32)
	for i in count:distances.append(1.4+(.5+i)*.32)
	distances.append(extent+.32)
	for s:float in distances:
		var p:=station(side,s)
		route.append(p)
		observations.append({"from_threshold_m":s,"en":[p.x,-p.z],"floors":column([p.x,-p.z])})
	scene.explorer.begin_route_test(route[0],route[1]);await frames(24)
	var start:Vector3=scene.explorer.body.global_position
	var out:=await leg_without_placement(label+"_from_inside_to_exterior",route.slice(1))
	var foot:Vector3=scene.explorer.body.global_position
	if out["pass"]:
		route.reverse()
		await leg_without_placement(label+"_from_exterior_to_inside",route.slice(1))
		check(label+"_returned_inside",start.distance_to(scene.explorer.body.global_position)<.46)
	sections[label]={"marks":observations,"original_run_m":extent,"original_treads":count,
		"indoor_start_enu":enu(start),"outside_foot_enu":enu(foot),"measured_rise_m":start.y-foot.y}
	scene.explorer.end_route_test()

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate();root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var layout:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/layout.json"))
	for h:Dictionary in layout.plots:
		if int(h.plot_id)==46:plot=h;break
	await entrance("street_front",-1,plot.front_stair_m)
	await entrance("downhill_rear",1,plot.back_stair_m)
	FileAccess.open(output.path_join("07-two-entrances.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"plot":46,"player_image":7,
		"sections":sections,"walks":walks,"checks":checks,"teleports_between_legs":0},"  "))
	quit(2 if ever_failed else 0)
