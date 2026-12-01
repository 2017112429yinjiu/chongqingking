extends "../../continuous_site_walk.gd"
## The source eyes face the market at 84 degrees. The walker follows the street north-northwest.
const STATIONS := [[231.58,146.83],[227.46,169.26],[223.19,190.67]]

func street_foot(en: Array) -> Vector3:
	var layers := column(en)
	for hit: Array in layers:
		var owner := String(hit[0])
		if owner.begins_with("COL_R002_") or owner.begins_with("COL_Outer500_Surface_") or owner.begins_with("COL_Road_"):
			return Vector3(en[0], hit[1]+.05, -en[1])
	push_error("No street-level support at " + str(en))
	return Vector3.INF

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(output)
	RenderingServer.render_loop_enabled = false
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(30)
	var samples := []
	var offsets := [-5.0,-3.0,-1.5,-.5,0.,.5,1.5,3.0,5.0]
	for segment in 2:
		var a := Vector2(STATIONS[segment][0],STATIONS[segment][1])
		var b := Vector2(STATIONS[segment+1][0],STATIONS[segment+1][1])
		var along := (b-a).normalized()
		var toward_market := Vector2(along.y,-along.x)
		for step in range(0,12 if segment==0 else 13):
			var centre := a.lerp(b,step/12.)
			for offset: float in offsets:
				var point := centre+toward_market*offset
				var en := [point.x,point.y]
				samples.append({"segment":segment,"fraction":step/12.,"cross_m_east":offset,"en":en,"layers":column(en)})
	var sidewalk := "--r002-footway" in OS.get_cmdline_user_args()
	var anchors: Array = STATIONS
	if sidewalk:
		var spec: String = get_script().resource_path.get_base_dir().path_join("sidewalk.json")
		anchors=JSON.parse_string(FileAccess.get_file_as_string(spec))
	var route: Array = []
	for station: Array in anchors:
		route.append(street_foot(station))
	var starts := []
	var normal_scene := str(scene.scene_file_path)
	var required := {}
	for name_part in ["COL_Huihuigou_HighStreetHall","COL_Huihuigou_SharedPodium","COL_Zhongxing10_PublicStopShelter","Huihuigou_Registered_Tower_Outlines"]:
		var body := scene.find_child(name_part,true,false)
		required[name_part] = body != null
		check(name_part+"_present",body!=null)
	scene.explorer.begin_route_test(route[0],route[1])
	await frames(30)
	starts.append(enu(scene.explorer.body.global_position))
	var case_name := "market_public_footway" if sidewalk else "market_three_stations"
	var out_leg := await leg_without_placement(case_name+"_north",route.slice(1))
	route.reverse()
	var resets := 0
	if not out_leg["pass"]:
		scene.explorer.end_route_test()
		scene.explorer.begin_route_test(route[0],route[1])
		await frames(30)
		resets=1
	starts.append(enu(scene.explorer.body.global_position))
	var back_leg := await leg_without_placement(case_name+"_south",route.slice(1))
	var end: Vector3 = scene.explorer.body.global_position
	check("returned_to_original_street",out_leg["pass"] and back_leg["pass"] and end.distance_to(Vector3(starts[0][0],starts[0][2],-starts[0][1]))<.65)
	var pager := scene.get_node_or_null("DistrictCells")
	var paging := {}
	if pager:
		paging = pager.snapshot()
		paging["manifest_sha256"] = FileAccess.get_sha256("res://.cq_district_cells/manifest.json")
	if "--qa-full-detail" not in OS.get_cmdline_user_args():
		check("normal_market_cell_active",pager != null and 24 in paging.get("wanted",[]))
	scene.explorer.end_route_test()
	var record := {"scene":normal_scene,"engine":Engine.get_version_info().string,"entry":OS.get_cmdline_user_args(),"rate_hz":Engine.physics_ticks_per_second,
		"source_heading_deg":84,"station_en":anchors,"case":case_name,"initial_foot_positions":starts,"placements_between_legs":resets,
		"fixture_placements_before_out":1,"checks":checks,"walks":walks,"standing_meshes":required,"transverse_sections":samples,"paging":paging}
	FileAccess.open(output.path_join("market-street.json"),FileAccess.WRITE).store_string(JSON.stringify(record," "))
	quit(2 if ever_failed else 0)
