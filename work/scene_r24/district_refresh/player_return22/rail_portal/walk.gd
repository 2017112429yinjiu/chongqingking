extends "../north_lane/verify.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate();root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(22)
	var ctl:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-rail-sections.json"))
	var direction:=Vector3(ctl.former_bridge_direction[0],0,-ctl.former_bridge_direction[1])
	var space:PhysicsDirectSpaceState3D=scene.get_world_3d().direct_space_state
	var bearings:Array=[]
	for sample:Dictionary in ctl.front_sections_enu:
		var p:Array=sample.bearing
		var toe:Array=sample.toe
		var mid:=Vector3(p[0],lerpf(toe[2],p[2],.55),-p[1])
		var query:=PhysicsRayQueryParameters3D.create(mid-direction*.8,mid+direction*.8,1)
		query.hit_back_faces=true
		var hit:=space.intersect_ray(query)
		bearings.append({"enu":enu(mid),"first_body":"" if hit.is_empty() else str(hit.collider.get_parent().name)})
	check("both_old_bearing_wings_present",scene.find_child("COL_NanquGrade_RegisteredNorthAbutment",true,false)!=null)
	check("rear_supported_across_rail_fascia",bearings.all(func(q):return q.first_body=="COL_Player17_NorthPortalEarthAndMasonry"),bearings)
	var path:Array=ctl.approach_ground_enu
	await through("public_toe_of_railway",path,float(path[0][2]))
	FileAccess.open(output.path_join("rail-portal-walk.json"),FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,"walks":walks,"side_sections":bearings,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
