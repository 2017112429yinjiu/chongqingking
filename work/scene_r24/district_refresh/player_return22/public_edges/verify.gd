extends "../../continuous_site_walk.gd"

var sections: Array=[]
func along(origin:Vector2,axis:Vector2,u:float,v:float,z:float)->Vector3:
	var p:=origin+axis*u+Vector2(-axis.y,axis.x)*v
	return Vector3(p.x,z,-p.y)

func passage(label:String,route:Array)->void:
	scene.explorer.begin_route_test(route[0],route[1])
	await frames(24)
	var start:Vector3=scene.explorer.body.global_position
	var leg:=await leg_without_placement(label+"_in",route.slice(1))
	if leg["pass"]:
		route.reverse()
		await leg_without_placement(label+"_out",route.slice(1))
		check(label+"_returned_to_start",start.distance_to(scene.explorer.body.global_position)<.46)
	scene.explorer.end_route_test()

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	for site:Array in [["42_school",89.55,188.28,91.67,189.98,43.011869,1.51,2.28],
			["43_shop",105.56,164.43,108.85,166.05,36.355399,1.82,.97]]:
		var start:=Vector2(site[1],site[2])
		var axis:=(Vector2(site[3],site[4])-start).normalized()
		var route: Array=[]
		for v:float in [-.86,-.19,.32,.67,float(site[7])]:
			var p:=along(start,axis,site[6],v,site[5])
			route.append(p+Vector3.UP*.08)
			sections.append({"site":site[0],"u":site[6],"v":v,"surfaces":column([p.x,-p.z])})
		await passage(site[0],route)
	var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/matix_streets.json"))
	var stairs:Array=[]
	var route: Dictionary=scene.get_node("City/OuterDistrict500").get_meta("liangting_shop_rear_stair",spec.rear_stair)
	for p:Array in route.path_east_north_up:stairs.append(Vector3(p[0],p[2]+.075,-p[1]))
	await passage("43_rear_two_flights",stairs)
	FileAccess.open(output.path_join("public-fronts.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"checks":checks,"sections":sections,"walks":walks,"engine":Engine.get_version_info().string,
		"scene":scene.scene_file_path,"teleports_between_legs":0},"  "))
	quit(2 if ever_failed else 0)
