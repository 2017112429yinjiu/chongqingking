extends "../../continuous_site_walk.gd"

var sections := []
func paved(label:String,points:Array,max_height:float)->void:
	var path:Array=[]
	for p:Array in points:
		var layers:=column(p)
		var support:=Vector3.INF
		for contact:Array in layers:
			if (str(contact[0]).begins_with("COL_Outer500_Surface") or str(contact[0])=="COL_Player15_DrainedWindowApron") and contact[1]<max_height and contact[2]>.38:
				support=Vector3(p[0],float(contact[1])+.045,-p[1])
				break
		sections.append({"route":label,"xy":p,"column":layers})
		if not support.is_finite():
			check(label+"_missing_walkable_surface",false,p)
			return
		path.append(support)
	scene.explorer.begin_route_test(path[0],path[1])
	await frames(24)
	var begin:Vector3=scene.explorer.body.global_position
	var leg:=await leg_without_placement(label+"_approach",path.slice(1))
	if leg["pass"]:
		path.reverse()
		await leg_without_placement(label+"_return",path.slice(1))
		check(label+"_at_street_start",begin.distance_to(scene.explorer.body.global_position)<.48)
	scene.explorer.end_route_test()

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var bottom_supports:=[]
	for i in 11:
		var left:=Vector2(171.7663,57.857)
		var right:=Vector2(204.6763,65.3134)
		var en:=left.lerp(right,(i+.5)/11.0)
		var out:=Vector2(.221,-.975)
		var a:=en+out*.64
		var from:=Vector3(a.x,31.94,-a.y)
		var test:=PhysicsRayQueryParameters3D.create(from,from+Vector3(-out.x,0.,out.y)*1.10,1)
		var h:=scene.get_world_3d().direct_space_state.intersect_ray(test)
		bottom_supports.append({"enu":enu(from),"hit":"" if h.is_empty() else str(h.collider.get_parent().name)})
	check("visible_southern_wall_has_real_support",bottom_supports.filter(func(x):return x.hit=="COL_Player09_ContinuousFoundation").size()>=9,bottom_supports)
	await paved("09_foot_of_the_retaining_wall",[[180.,57.0],[183.,57.8],[186.,58.5],[189.,59.2]],33.)
	await paved("15_beside_first_glazed_row",[[-242.7742, 72.8632], [-242.5222, 74.3419], [-242.2702, 75.8206], [-242.0182, 77.2992], [-241.7662, 78.7779], [-241.5512, 80.0397], [-241.63, 80.6], [-242.05, 80.88], [-243.14, 81.05]],34.)
	FileAccess.open(output.path_join("house-footings.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"walks":walks,"sections":sections,"checks":checks,"cross_rays":bottom_supports},"  "))
	quit(2 if ever_failed else 0)
