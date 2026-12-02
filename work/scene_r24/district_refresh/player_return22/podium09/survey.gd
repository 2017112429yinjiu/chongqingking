extends "../../continuous_site_walk.gd"
## Read the walkable layers at the registered eyes and both sides of each street contact.
func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled = false
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	var survey: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("CQ_STREET_SECTIONS")))
	var measured := {}
	for name: String in survey:
		var rows := []
		for xy: Array in survey[name]:
			rows.append({"en":xy, "surfaces":column(xy)})
		measured[name] = rows
	FileAccess.open(output.path_join("street-sections.json"), FileAccess.WRITE).store_string(JSON.stringify(measured, " "))
	quit()
