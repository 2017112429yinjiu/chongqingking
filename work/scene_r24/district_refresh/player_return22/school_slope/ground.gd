extends "../../riverside/survey.gd"

func verify()->void:
	var dest:=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(12)
	var samples:Array=[]
	for north in range(87,140):
		for east in range(-78,-25):
			var layers:=column([east,north])
			var h:Array=[]
			for contact:Array in layers:
				var key:=str(contact[0])
				if key.begins_with("COL_Terrain_200m") or key.begins_with("COL_Outer500_Surface") or key.begins_with("COL_Road_1513362409"):
					h.append(contact)
			samples.append([east,north,h])
	FileAccess.open(dest.path_join("terrain-grid.json"),FileAccess.WRITE).store_string(JSON.stringify(samples))
	quit()
