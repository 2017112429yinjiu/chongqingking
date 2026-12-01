extends "../../street_groups/houci_14_16/ride_connectors.gd"
## Normal ScooterController inputs at 60 physics ticks/s. Each direction starts once.

const PLAN_PATH := "res://assets/district_500/acceptance-r061.json"

func extend_to_approach(line: Array, east: float, at_west: bool) -> Dictionary:
	var a: Vector3=world(line[0] if at_west else line[-1])
	var b: Vector3=world(line[1] if at_west else line[-2])
	var probe:=a+(b-a)*((east-a.x)/(b.x-a.x))
	# At the lower joins this ray stays below the continuing upper deck.
	var ground:=support(probe,2.0,4.0)
	if ground.is_empty():
		return {}
	var station: Array=[east,-probe.z,ground.y]
	if at_west:
		line.push_front(station)
	else:
		line.push_back(station)
	return {"enu":station,"parent_support":ground}

func write_results(results: Dictionary, materials: Dictionary) -> void:
	var report := {"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,
		"physics_hz":Engine.physics_ticks_per_second,"renderer":RenderingServer.get_current_rendering_method(),
		"controller":bike.get_script().resource_path,"placements_during_each_drive":0,
		"upper_and_lower":results,"native_materials":materials,"checks":checks}
	FileAccess.open(output.path_join("r061-rides.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	game=scene.gameplay
	bike=game.scooter
	bike.enter(game.actor)
	bike.automation=true
	var plan: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(PLAN_PATH))
	var layer: Node3D=scene.get_node("City/OuterDistrict500/BinjiangR061")
	var materials := {}
	for part: MeshInstance3D in layer.find_children("*","MeshInstance3D",true,false):
		if not str(part.name).begins_with("COL_R061_"):
			continue
		var rows := []
		for i in part.mesh.get_surface_count():
			var m:=part.get_active_material(i) as BaseMaterial3D
			var uv:=bool(part.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV)
			rows.append({"finish":m.resource_name,"uv":uv,"albedo":m.albedo_texture.resource_path if m.albedo_texture else "",
				"normal":m.normal_texture.resource_path if m.normal_enabled and m.normal_texture else "",
				"roughness":m.roughness_texture.resource_path if m.roughness_texture else ""})
		materials[str(part.name)]=rows
	var results := {}
	for level: String in ["upper","lower"]:
		var line: Array=plan.routes_enu[level].duplicate(true)
		var allowed: Array = ["COL_R061_RiversideUpper"] if level=="upper" else ["COL_R061_LoadingStreet"]
		var joins: Array = []
		for east: float in ([-42.,-47.] if level=="upper" else [59.,55.,52.,212.,215.,219.]):
			var join:=extend_to_approach(line,east,east<65.)
			joins.append(join)
			if not join.is_empty():
				var owner:=str(join.parent_support.body)
				if (owner.begins_with("COL_Outer500_Surface_") or owner=="COL_EastRoad_1324001436") and owner not in allowed:
					allowed.append(owner)
		var sections := []
		for here: Array in line:
			var contact := support(world(here),.34,.48)
			sections.append({"enu":here,"support":contact})
			var body:=str(contact.get("body",""))
			if level=="upper" and float(here[0]) < -28. and body.begins_with("COL_Outer500_Surface_") and not body in allowed:
				allowed.append(body)
		var interior_ok:=true
		for section: Dictionary in sections:
			var east: float=section.enu[0]
			if east>=79. and east<=178.:
				interior_ok=interior_ok and str(section.support.get("body",""))==allowed[0] and absf(float(section.support.get("y",-200.))-float(section.enu[2]))<.11
		check(level+"_registered_surface",interior_ok,{"expected":allowed[0],"stations":sections.size()})
		results[level]={"station_supports":sections,"approaches":joins}
		for direction: String in ["out","back"]:
			var route:=line.duplicate(true)
			if direction=="back":
				route.reverse()
			var measurement:=await drive(route,allowed,false,8500)
			results[level][direction]=measurement
			check(level+"_"+direction,measurement.pass,{"metres":measurement.distance_m,
				"airborne_frames":measurement.airborne_frames,"reached":measurement.reached,"targets":measurement.targets,
				"same_level_samples":measurement.intended_surface_samples,"samples":measurement.sample_count})
			write_results(results,materials)
	quit(2 if ever_failed else 0)
