extends "../../continuous_site_walk.gd"

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(25)
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/layout.json"))
	var beds: Dictionary = {}
	var report := {"scene": scene.scene_file_path, "engine": Engine.get_version_info().string,
		"installation": scene.find_child("PlayerReturnRooms", true, false) != null, "materials": {},
		"room_walks": walks, "checks": checks}
	check("room_layer_installed", report.installation)
	for plot: Dictionary in plan.plots:
		var id := int(plot.plot_id)
		if id not in [12,34,41,42,43,45]:
			continue
		if id != 45:
			var mattress := scene.find_child("PlayerRoom%d_Bedding" % id,true,false) as MeshInstance3D
			var books := scene.find_child("PlayerRoom%d_BoundBooks" % id,true,false) as MeshInstance3D
			var cabinet := scene.find_child("COL_PlayerRoom%d_LowStorage" % id,true,false) as MeshInstance3D
			check("physical_low_storage_%d" % id, cabinet != null and cabinet.find_children("*","StaticBody3D",true,false).size() > 0)
			for part in [books,mattress]:
				if part == null:
					check("visible_household_%d" % id,false)
					continue
				for s in part.mesh.get_surface_count():
					var mat: BaseMaterial3D = part.get_active_material(s)
					var row := {"color":mat.albedo_texture.resource_path if mat and mat.albedo_texture else "",
						"normal":mat.normal_texture.resource_path if mat and mat.normal_texture else "",
						"roughness":mat.roughness_texture.resource_path if mat and mat.roughness_texture else "",
						"uv":(part.mesh.surface_get_format(s) & Mesh.ARRAY_FORMAT_TEX_UV) != 0}
					report.materials[mat.resource_name]=row
					check("mapped_%d_%s" % [id,mat.resource_name], row.uv and not row.color.is_empty() and (part == books or not row.normal.is_empty() and not row.roughness.is_empty()))
		if id not in [42,45]:
			continue
		var door := float(plot.door_u)
		var side := float(plot.room.inside_u)
		var turn := float(plot.room.door_v)
		# The middle bay axis contains the structural post at v = -1.75.
		# Follow the open aisle on its passage side to the window reveal.
		side = move_toward(side, door, 1.0)
		var toward_window := -float(plot.depth)/2.0+1.9
		var route := [world(plot,door,turn+1.05,.072), world(plot,door,turn,.072),
			world(plot,side,turn,.072),world(plot,side,toward_window,.072)]
		scene.explorer.begin_route_test(route[0], route[1])
		await frames(24)
		var original: Vector3 = scene.explorer.body.global_position
		var out := await leg_without_placement("%02d_passage_to_window" % id, route.slice(1))
		if out["pass"]:
			route.reverse()
			await leg_without_placement("%02d_window_to_passage" % id,route.slice(1))
			check("return_%d" % id, original.distance_to(scene.explorer.body.global_position)<.5)
		scene.explorer.end_route_test()
	check("duplicated_root_removed", scene.find_child("Review46_PublicShadeTree_2",true,false)==null)
	check("duplicated_crown_removed",scene.find_child("Review46_PublicShadeTree_2Leaves",true,false)==null)
	for name in ["Liangtingzi45_LaneTree","Review46_PublicShadeTree_1","Review46_PublicShadeTree_3"]:
		var tree := scene.find_child(name,true,false) as MeshInstance3D
		check("outdoor_root_"+name,tree!=null and tree.is_visible_in_tree(), enu(tree.global_position) if tree else [])
	FileAccess.open(output.path_join("rooms.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	quit(2 if ever_failed else 0)
