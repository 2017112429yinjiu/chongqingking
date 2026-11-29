extends "../north_lane/verify.gd"

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var guide:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-footway-route.json"))
	var steps:Array=guide.walking_enu
	var contacts := []
	for row:Array in steps:
		var found:=column(row)
		var h=found.filter(func(hit):return str(hit[0])=="COL_Player04_ContinuousPublicFootway" and absf(hit[1]-row[2])<.11)
		contacts.append({"enu":row,"pavement":h})
	check("backed_walk_support_at_every_station",contacts.all(func(c):return not c.pavement.is_empty()),contacts)
	await through("from_grade_across_retaining_edge",steps,float(steps[0][2]))
	FileAccess.open(output.path_join("footway-trip.json"),FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,"walks":walks,"contacts":contacts,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
