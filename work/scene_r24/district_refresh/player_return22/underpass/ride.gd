extends "../../street_groups/houci_14_16/ride_connectors.gd"
## Normal scooter input across the two ties and the former floating middle bay.
func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	game=scene.gameplay
	bike=game.scooter
	bike.enter(game.actor)
	bike.automation=true
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-through-road.json"))
	var points:Array=plan.centerline_enu
	var allowed:Array=["COL_Player02_ThroughCarriageway"]
	var controls: Array=[]
	for i in points.size():
		var info:=support(world(points[i]),.28,.5)
		controls.append([points[i],info])
		var road:=str(info.get("body",""))
		if road.begins_with("COL_Outer500_Surface_") and not road in allowed:allowed.append(road)
	var route:Array=[]
	for i in range(0,points.size(),4):route.append(points[i])
	if route[-1]!=points[-1]:route.append(points[-1])
	var forward:=await drive(route,allowed,false,6500)
	route.reverse()
	var reverse:=await drive(route,allowed,false,6500)
	check("eastbound_upper_lane",forward.pass,{"metres":forward.distance_m,"reached":forward.reached,"targets":forward.targets})
	check("westbound_closed_replay",reverse.pass,{"metres":reverse.distance_m,"reached":reverse.reached,"targets":reverse.targets})
	FileAccess.open(output.path_join("upper-rides.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"mapped_way":plan.osm_way,
		"wheel_sections":controls,"eastbound":forward,"westbound":reverse,"checks":checks},"  "))
	quit(2 if ever_failed else 0)
