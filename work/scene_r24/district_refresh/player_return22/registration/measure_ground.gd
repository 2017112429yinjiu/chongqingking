extends "../../riverside/survey.gd"
func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	var filename:=""
	for arg:String in OS.get_cmdline_user_args():
		if arg.begins_with("--section-controls="):filename=arg.trim_prefix("--section-controls=")
	var sites:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(filename))
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(18)
	for k:String in sites:
		for row:Dictionary in sites[k]:
			row["parent_surfaces"]=column(row.en)
	FileAccess.open(output.path_join("ground-controls.json"),FileAccess.WRITE).store_string(JSON.stringify(sites,"  "))
	quit(0)
