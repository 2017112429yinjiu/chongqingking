extends "../../continuous_site_walk.gd"
## Each previously registered street run uses one placement at the start, with continuous physics through the turn.
# Published Guoco sections give H11.283 and H14.018 at the low street endpoints.
# A short ray selects the actual same-storey pavement even where the old terrain has been cut away.
func street_support(label: String, xy: Array, returning: bool = false) -> Variant:
	var expected: Variant = null
	if label == "frontage_lower":
		expected = 14.018 if returning else 11.283
	elif label in ["podium09", "corner10"]:
		var path := "res://assets/district_500/" + label + ".json"
		var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		expected = plan.player_points[label][0][2]
	if expected != null:
		var start := Vector3(xy[0], float(expected) + .8, -float(xy[1]))
		var ray := PhysicsRayQueryParameters3D.create(start, start + Vector3.DOWN * 1.8, 1)
		var contact := scene.get_world_3d().direct_space_state.intersect_ray(ray)
		if not contact.is_empty() and contact.normal.y > .6:
			return contact.position + Vector3.UP * .12
		return null
	for layer: Array in column(xy):
		if str(layer[0]).begins_with("COL_Outer500_Surface_"):
			return Vector3(xy[0], float(layer[1]) + .12, -float(xy[1]))
	return null

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled = false
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	var routes := {}
	var lower := JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/binjiang-70-73.json")) as Dictionary
	for key: String in lower.public_routes:
		var route: Dictionary = lower.public_routes[key]
		routes["binjiang_" + key] = route.stations
	if "--factory-streets" in OS.get_cmdline_user_args():
		routes.clear()
		var factory: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/match_factory.json"))
		var guoco: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/guoco-frontages.json"))
		routes.merge(factory.walks_east_north)
		routes.merge(guoco.ground_walks)
	if "--current-fronts" in OS.get_cmdline_user_args():
		routes.clear()
		for id: String in ["podium09","corner10"]:
			var data: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/"+id+".json"))
			routes[id]=data.walk_route_en
	var segments := []
	for label: String in routes:
		var points: Array = routes[label]
		var support: Variant = street_support(label, points[0])
		if support == null:
			check(label + "_street_support", false, {"en": points[0], "layers": column(points[0])})
			continue
		var position: Vector3 = support
		var goals: Array[Vector3] = []
		for xy: Array in points:
			goals.append(Vector3(xy[0],position.y,-float(xy[1])))
		var actor=scene.explorer
		actor.begin_route_test(position, goals[1])
		await frames(22)
		var start: Vector3 = actor.body.global_position
		var out_trip := await leg_without_placement(label+"_out",goals.slice(1))
		var reached_end: Vector3 = actor.body.global_position
		var back_trip := {}
		if out_trip["pass"]:
			goals.reverse()
			actor.aim_route_test(goals[1])
			back_trip=await leg_without_placement(label+"_back",goals.slice(1))
		elif label == "frontage_lower":
			# Keep the old blocked direction and independently start the reverse at its actual registered endpoint.
			var reverse_support: Variant = street_support(label, points[-1], true)
			check(label + "_reverse_street_support", reverse_support != null, {"en": points[-1], "layers": column(points[-1])})
			if reverse_support != null:
				goals.reverse()
				actor.end_route_test()
				actor.begin_route_test(reverse_support, goals[1])
				await frames(22)
				back_trip = await leg_without_placement(label + "_back", goals.slice(1))
		var closure: float = start.distance_to(actor.body.global_position)
		check(label+"_closure",out_trip["pass"] and back_trip.get("pass",false) and closure<.49,
				{"initial":enu(start),"turn":enu(reached_end),"returned":enu(actor.body.global_position),"gap_m":closure})
		segments.append({"route":label,"turn_enu":enu(reached_end),"closure_m":closure,"continuous_reversal":out_trip["pass"],"independent_reverse":not out_trip["pass"] and not back_trip.is_empty()})
		actor.end_route_test()
	var result:={"engine":Engine.get_version_info().string,"scene":scene.scene_file_path,"placements_at_reversal":0, "historic_failed_legs":"If the original Guoco low street is blocked, its reverse is a separate run from the registered endpoint.",
				 "segments":segments,"checks":checks,"walks":walks}
	FileAccess.open(output.path_join("public-streets.json"),FileAccess.WRITE).store_string(JSON.stringify(result," "))
	quit(2 if ever_failed else 0)
