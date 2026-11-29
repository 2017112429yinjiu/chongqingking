extends "../../street_groups/houci_14_16/ride_connectors.gd"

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
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-bore-route.json"))
	var route:Array=plan.centreline_enu
	var allowed:Array=["COL_Player16_TunnelCarriageway","COL_Raijiapo_Ramp_1256839997","COL_Raijiapo_Ramp_1324001438","COL_EastRoad_PortalApproach_1256840006","COL_EastRoad_1375242613"]
	var sections:Array=[]
	for point:Array in route:
		var p:=world(point)
		var ground:=support(p,.28,.60)
		var up:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.30,p+Vector3.UP*6.1,1)
		up.hit_back_faces=true
		var hit:=scene.get_world_3d().direct_space_state.intersect_ray(up)
		sections.append({"point":point,"wheel":ground,"above":{} if hit.is_empty() else {"body":String(hit.collider.get_parent().name),"clear_m":hit.position.y-p.y}})
	var controls:Array=[]
	for i in range(0,route.size(),2):controls.append(route[i])
	if controls[-1]!=route[-1]:controls.append(route[-1])
	var outward:=await drive(controls,allowed,false,10500)
	controls.reverse()
	var reverse:=await drive(controls,allowed,false,10500)
	check("mapped_tunnel_forward",outward.pass,{"metres":outward.distance_m,"reached":outward.reached,"total":outward.targets})
	check("same_input_reverse",reverse.pass,{"metres":reverse.distance_m,"reached":reverse.reached,"total":reverse.targets})
	FileAccess.open(output.path_join("bore-ride.json"),FileAccess.WRITE).store_string(JSON.stringify({"out":outward,"back":reverse,"sections":sections,"checks":checks,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
