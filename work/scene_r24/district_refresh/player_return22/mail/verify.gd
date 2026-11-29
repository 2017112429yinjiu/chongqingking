extends "../../continuous_site_walk.gd"

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var cross_sections: Array=[]
	for x in [-55.40,-55.25,-55.085]:
		for y in [16.52,17.18,18.02,19.10]:
			var query:=PhysicsRayQueryParameters3D.create(Vector3(x,y,19.05),Vector3(x,y,17.58),1)
			var hit:=scene.get_world_3d().direct_space_state.intersect_ray(query)
			cross_sections.append({"x":x,"y":y,"first":"" if hit.is_empty() else str(hit.collider.get_parent().name)})
			check("closed_seam_%s_%s"%[x,y],not hit.is_empty() and str(hit.collider.get_parent().name)=="COL_Unit22_MailWallReturn")
	var route: Array=[Vector3(-54.98,16.49,19.49),Vector3(-55.80,16.52,19.49),
		Vector3(-58.12,18.03,19.49),Vector3(-61.64,19.91,19.49),Vector3(-62.13,19.91,19.49)]
	scene.explorer.begin_route_test(route[0],route[1])
	await frames(24)
	var up:=await leg_without_placement("actual_two_flights_up",route.slice(1))
	if up["pass"]:
		route.reverse()
		await leg_without_placement("same_two_flights_down",route.slice(1))
	scene.explorer.end_route_test()
	FileAccess.open(output.path_join("mail-wall.json"),FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,
		"sections":cross_sections,"walks":walks,"scene":scene.scene_file_path,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
