extends "../../continuous_site_walk.gd"

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"): await physics_frame
	await frames(20)
	var sections:Array=[]
	for p: Array in [[66.,104.],[56.,110.],[68.,117.],[55.,117.],[62.,110.]]:
		var layers:=column(p)
		sections.append({"en":p,"layers":layers})
		check("mapped_roof_"+str(p),layers.any(func(h):return h[0]=="COL_Player10_OSM809889604_NorthWing" and absf(h[1]-55.21336)<.16),layers)
	var path:Array=[]
	# Follow the outline from the former crop line via the west setback to the north verge.
	for en: Array in [[50.,101.],[49.8,104.],[49.75,108.],[49.7,112.],[49.68,115.6],[51.8,116.1],[52.0,119.9],[53.4,121.4],[56.5,121.4],[60.,121.6]]:
		var support=column(en).filter(func(h):return str(h[0]).begins_with("COL_Outer500_Surface") and h[2]>.38)
		if support.is_empty():
			check("verge_support",false,en)
			continue
		path.append(Vector3(en[0],support[0][1]+.05,-en[1]))
	if path.size()>1:
		scene.explorer.begin_route_test(path[0],path[1])
		await frames(20)
		var start:Vector3=scene.explorer.body.global_position
		var out:=await leg_without_placement("to_north_corner",path.slice(1))
		if out["pass"]:
			path.reverse()
			await leg_without_placement("to_crop_line",path.slice(1))
			check("same_verge",start.distance_to(scene.explorer.body.global_position)<.50)
		scene.explorer.end_route_test()
	FileAccess.open(output.path_join("mapped-604-walk.json"),FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,"walks":walks,"columns":sections,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
