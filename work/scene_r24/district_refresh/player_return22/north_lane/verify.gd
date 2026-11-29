extends "../../continuous_site_walk.gd"

var section_results := []

func through(label: String, route: Array, start_height: float) -> void:
	var points: Array = []
	for p: Array in route:
		points.append(Vector3(p[0],0.,-p[1]))
	points[0].y = start_height + .05
	scene.explorer.begin_route_test(points[0], points[1])
	await frames(24)
	var start: Vector3 = scene.explorer.body.global_position
	var forward := await leg_without_placement(label+"_out",points.slice(1))
	if forward["pass"]:
		points.reverse()
		await leg_without_placement(label+"_back",points.slice(1))
		check(label+"_same_start", start.distance_to(scene.explorer.body.global_position)<.48)
	scene.explorer.end_route_test()

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"): await physics_frame
	await frames(24)
	var area: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-yard-sections.json"))
	var observed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("ground-controls.json")))
	var hits := 0
	var wall_points:Array = observed["03"].filter(func(r):return absf(float(r.v)-3.56)<.001)
	for row: Dictionary in observed["03"]:
		if absf(float(row.v)-3.56)>.001: continue
		var found := false
		var pos := Vector2(row.en[0],row.en[1])
		var station := section_results.size()
		# Record the exact trim seam and the bearing surface 3 cm inside the two end caps.
		var rim := column(row.en)
		if station==0 or station==wall_points.size()-1:
			var neighbour: Array = wall_points[1 if station==0 else station-1].en
			pos += (Vector2(neighbour[0],neighbour[1])-pos).normalized()*.03
		var layers := column([pos.x,pos.y])
		for h: Array in layers:
			if h[0] == "COL_Player03_BackfilledRetainingTerrace":
				found = true
		hits += int(found)
		section_results.append({"edge_en":row.en,"edge_contacts":rim,"bearing_en":[pos.x,pos.y],"layers":layers})
	check("stone_wall_back_supported_every_section", hits==23, hits)
	var public_road: Array = []
	for s: int in [0,4,8,12,16,20,22]:
		var a: Array = observed["03"][6*s].en
		var b: Array = observed["03"][6*s+1].en
		var outward := (Vector2(a[0],a[1])-Vector2(b[0],b[1])).normalized()
		var street := Vector2(a[0],a[1])+outward*3.
		public_road.append([street.x,street.y])
	var ground_height := 0.
	for hit: Array in column(public_road[0]):
		if str(hit[0]).begins_with("COL_Outer500_Surface"): ground_height = hit[1]; break
	await through("03_along_display_street",public_road,ground_height)
	var side: Array = []
	for i in range(0,49,4): side.append(area["06_centerline_enu"][i])
	await through("06_through_two_houses", side, side[0][2])
	var stair: Array = []
	for i in [0,3,7,11,15,19,23,27,31,34,36]:
		stair.append(observed["07"][i*5+2].en)
	# Begin inside the existing rear door, then cross its threshold before descending.
	var first := Vector2(stair[0][0],stair[0][1])
	var next := Vector2(stair[1][0],stair[1][1])
	var inner := first+(first-next).normalized()*1.20
	stair.push_front([inner.x,inner.y])
	await through("07_existing_rear_door_and_all_treads", stair, float(area["46_back_treads"][0][2]))
	FileAccess.open(output.path_join("north-yard-walks.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"wall_cross_sections":section_results,"checks":checks,"walks":walks,"same_body_between_legs":true},"  "))
	quit(2 if ever_failed else 0)
