extends "../../continuous_site_walk.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate();root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(18)
	var a:=Vector2(-214.3536,215.2186)
	var b:=Vector2(-195.2419,235.0041)
	var t:=(b-a).normalized()
	var normal:=Vector2(t.y,-t.x)
	var path:Array=[]
	var sections:Array=[]
	for i in 12:
		var p:=a+t*(20.1+i*.63)+normal*.56
		var hits:=column([p.x,p.y])
		var floor_height:float=-INF
		for h:Array in hits:
			if (h[0]=="COL_Player05_WindowSideDrainageFlags" or str(h[0]).begins_with("COL_Outer500_Surface")) and h[1]<45. and h[2]>.6:
				floor_height=maxf(floor_height,h[1])
		var clearance:=44.272037-floor_height
		sections.append({"en":[p.x,p.y],"contacts":hits,"sill_above_support_m":clearance})
		check("sill_above_actual_walk_"+str(i),floor_height>-50. and clearance>.48 and clearance<1.30,clearance)
		if floor_height>-50.:path.append(Vector3(p.x,floor_height+.04,-p.y))
	if path.size()==12:
		scene.explorer.begin_route_test(path[0],path[1]);await frames(18)
		var start:Vector3=scene.explorer.body.global_position
		var incoming:=await leg_without_placement("beside_both_mapped_windows",path.slice(1))
		if incoming["pass"]:
			path.reverse()
			await leg_without_placement("return_on_same_drainage_flags",path.slice(1))
			check("back_at_start",start.distance_to(scene.explorer.body.global_position)<.40)
		scene.explorer.end_route_test()
	FileAccess.open(output.path_join("window-verge.json"),FileAccess.WRITE).store_string(JSON.stringify({"way":704006741,"sections":sections,"walks":walks,"checks":checks},"  "))
	quit(2 if ever_failed else 0)
