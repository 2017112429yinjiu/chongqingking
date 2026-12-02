extends "../../continuous_site_walk.gd"
## Compare physical heights on both sides of the old pavement lip and at the documented wheel positions.
func limited_hit(p: Vector2, height: float) -> Dictionary:
	var a:=Vector3(p.x,height+.46,-p.y)
	var q:=PhysicsRayQueryParameters3D.create(a,a+Vector3.DOWN*1.0,1)
	var hit:=scene.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return {}
	return {"surface":str(hit.collider.get_parent().name),"enu":enu(hit.position),"up":hit.normal.y}

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled=false
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	var plan: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/corner10.json"))
	var controls: Array=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("wheel-controls.json")))
	var inward:=(Vector2(223.9245,-97.6667)-Vector2(217.4986,-115.2246)).normalized()
	var sections:=[]
	var wheels:=[]
	var peak_gap:=0.
	for section: Dictionary in plan.curb_sections:
		var registered:=Vector2(section.en[0],section.en[1])
		var reference:=maxf(section.walk_h,section.terrain_h)
		var outer:=limited_hit(registered-.14*inward,reference)
		var inner:=limited_hit(registered+.12*inward,reference)
		var gap:=INF
		if not inner.is_empty() and not outer.is_empty():
			gap=absf(inner.enu[2]-outer.enu[2])
		peak_gap=maxf(peak_gap,gap)
		var row:={"u":section.u,"outer":outer,"inner":inner,"height_difference_m":gap}
		check("pavement_lip_"+str(section.u),gap<.13 and inner.get("surface","")=="COL_Grid10_FactoryPavementAndCorner",row)
		var outside: Dictionary = limited_hit(registered - float(section.blend_width_m + .08) * inward, reference)
		var start: Dictionary = limited_hit(registered - float(section.blend_width_m - .08) * inward, reference)
		var outside_gap := INF
		if not outside.is_empty() and not start.is_empty():
			outside_gap = absf(outside.enu[2] - start.enu[2])
		row["outer_pavement"] = outside
		row["ramp_start"] = start
		row["edge_gap_m"] = outside_gap
		peak_gap = maxf(peak_gap, outside_gap)
		check("pavement_outer_edge_" + str(section.u), outside_gap < .06 and start.get("surface","") == "COL_Grid10_FactoryPavementAndCorner", row)
		sections.append(row)
	for wheel: Dictionary in controls:
		var hit:=limited_hit(Vector2(wheel.en[0],wheel.en[1]),wheel.parent_top)
		var gap:=absf(float(hit.enu[2])-float(wheel.parent_top)) if hit.has("enu") else INF
		var row:={"at":wheel.en,"expected":wheel.parent_top,"actual":hit,"height_difference_m":gap}
		check("retained_wheel_station_"+str(wheel.u),gap<.049 and not str(hit.get("surface","")).contains("Grid10"),row)
		wheels.append(row)
	var result:={"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"sections":sections,
				 "max_lip_difference_m":peak_gap,"retained_wheel_stations":wheels,"checks":checks}
	FileAccess.open(output.path_join("contacts.json"),FileAccess.WRITE).store_string(JSON.stringify(result," "))
	quit(2 if ever_failed else 0)
