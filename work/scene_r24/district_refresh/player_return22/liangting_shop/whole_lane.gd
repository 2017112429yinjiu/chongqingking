extends "../../continuous_site_walk.gd"
## Independently traverse the full registered Liangtingzi way with a single starting placement.
func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var guide_file: String=get_script().resource_path.get_base_dir().path_join("../../street_groups/run/plot-registration.json").simplify_path()
	var guide: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(guide_file))
	var coordinates: Array=guide.ways["1025797976"].east_north
	var path: Array[Vector3]=[]
	for k in range(coordinates.size()-1):
		var a:=Vector2(coordinates[k][0],coordinates[k][1])
		var b:=Vector2(coordinates[k+1][0],coordinates[k+1][1])
		var steps:=ceili(a.distance_to(b)/3.0)
		for i in steps:
			var p:=a.lerp(b,float(i)/steps)
			path.append(ground_point([p.x,p.y],.045))
	path.append(ground_point(coordinates[-1],.045))
	scene.explorer.begin_route_test(path[0],path[1])
	await frames(24)
	var start: Vector3=scene.explorer.body.global_position
	var first:=await leg_without_placement("liangtingzi_way_1025797976_out",path.slice(1))
	if first["pass"]:
		path.reverse()
		await leg_without_placement("liangtingzi_way_1025797976_back",path.slice(1))
	var gap:=start.distance_to(scene.explorer.body.global_position)
	check("return_to_western_endpoint",walks.size()==2 and gap<.5,gap)
	FileAccess.open(output.path_join("whole-lane.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"osm_way":"1025797976","source_vertices":coordinates,"metres_sample_spacing_max":3,
		"initial_placements":1,"teleports_between_legs":0,"walks":walks,"closure_m":gap,"checks":checks}," "))
	quit(2 if ever_failed else 0)
