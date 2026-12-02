extends "../podium09/regression.gd"
## Exercise the ordinary street player. A blocked outward attempt retains a distinct reverse start.
var records: Array = []
var profiles: Array = []
var contacts: Dictionary = {}
var materials: Dictionary = {}

func support_below(p: Vector3) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * .25, p + Vector3.DOWN * .65, 1)
	var hit := scene.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty():
		return {}
	return {"mesh": str(hit.collider.get_parent().name), "h": hit.position.y, "normal_y": hit.normal.y}

func run_leg(label: String, goals: Array) -> Dictionary:
	var actor = scene.explorer
	var floor_counts := {}
	var air := [0, 0]
	var captured := [false]
	var sample := func() -> void:
		if graphics and not captured[0]:
			var here := Vector3(actor.body.global_position)
			if Vector2(here.x, -here.z).distance_to(Vector2(167.55792, -105.15057)) < .72:
				captured[0] = true
				RenderingServer.force_draw(false, 1.0/60.0)
				var file := label + "_on_paving.png"
				var saved := root.get_texture().get_image().save_png(output.path_join(file))
				check("frame_" + file, saved == OK, enu(here))
				view_positions.append({"frame":file, "feet_enu":enu(here), "eye_enu":enu(actor.camera.global_position),
					"direction_xyz":str(-actor.camera.global_basis.z), "tick":Engine.get_physics_frames()})
		air[0] = 0 if actor.body.is_on_floor() else air[0] + 1
		air[1] = maxi(air[1], air[0])
		if Engine.get_physics_frames() % 8 == 0:
			var mesh := str(support_below(actor.body.global_position).get("mesh", "no short support"))
			floor_counts[mesh] = int(floor_counts.get(mesh, 0)) + 1
	physics_frame.connect(sample)
	var result := await leg_without_placement(label, goals)
	physics_frame.disconnect(sample)
	result["max_unfloored_ticks"] = air[1]
	result["floor_samples_by_mesh"] = floor_counts
	result["end_support"] = support_below(actor.body.global_position)
	return result

func store_output() -> void:
	var summary := {"engine": Engine.get_version_info().string, "scene": scene.scene_file_path,
		"routes": records, "walks": walks, "checks": checks, "profiles": profiles,
		"sections":contacts, "material_bindings":materials, "player_frames":view_positions,
		"renderer":RenderingServer.get_current_rendering_method(), "display":DisplayServer.get_name(),
		"device":RenderingServer.get_video_adapter_name(),
		"registered_gate_axis": [[158.360538, -94.836514], [167.986364, -99.013881]]}
	FileAccess.open(output.path_join("frontage.json"), FileAccess.WRITE).store_string(JSON.stringify(summary, " "))

func one_route(label: String, points: Array) -> void:
	var start_support: Variant = street_support("frontage_lower", points[0])
	var end_support: Variant = street_support("frontage_lower", points[-1], true)
	check(label+"_ground", start_support != null and end_support != null, [points[0],points[-1]])
	if start_support == null or end_support == null:
		return
	var actor = scene.explorer
	var actor_id: int = actor.body.get_instance_id()
	var goals: Array[Vector3] = []
	for xy: Array in points:
		goals.append(Vector3(xy[0], start_support.y, -float(xy[1])))
	var original_spawn := Vector3(actor.body.global_position)
	var start_without_placement := "--guoco-use-spawn" in OS.get_cmdline_user_args()
	if start_without_placement:
		check("normal_spawn",Vector2(original_spawn.x-goals[0].x, original_spawn.z-goals[0].z).length()<.5,enu(original_spawn))
		actor.aim_route_test(goals[1])
	else:
		actor.begin_route_test(start_support,goals[1])
	await frames(22)
	var start := Vector3(actor.body.global_position)
	if graphics:
		await eye_frame("street-start", null)
	var outward := await run_leg(label+"_out",goals.slice(1))
	var turn := Vector3(actor.body.global_position)
	goals.reverse()
	if not outward["pass"]:
		actor.end_route_test()
		actor.begin_route_test(end_support,goals[1])
		await frames(22)
	else:
		actor.aim_route_test(goals[1])
	if graphics:
		await eye_frame("east-turn", null)
	var return_start := Vector3(actor.body.global_position)
	var back := await run_leg(label+"_back",goals.slice(1))
	var finish := Vector3(actor.body.global_position)
	if graphics:
		await eye_frame("street-returned", null)
	var closure := finish.distance_to(start)
	var joined: bool = outward["pass"] and back["pass"] and turn.distance_to(return_start)<.001 and closure<.49
	check(label+"_continuous_return",joined and actor_id==actor.body.get_instance_id(),{"gap_m":closure,"turn_gap_m":turn.distance_to(return_start)})
	records.append({"label":label,"stations_en":points,"out":outward,"back":back,"start_enu":enu(start),
		"turn_enu":enu(turn),"reverse_start_enu":enu(return_start),"returned_enu":enu(finish),"closure_m":closure,
		"start_body":actor_id,"end_body":actor.body.get_instance_id(),"placements_at_turn":0 if outward["pass"] else 1,
		"initial_probe_placement":not start_without_placement,"joined":joined})
	actor.end_route_test()
	store_output()

func seam_at_street_level(previous: Dictionary, en: Vector2, current: Dictionary) -> Dictionary:
	var lo := Vector2(previous.en[0],previous.en[1])
	var hi := en
	var along := (hi-lo).normalized()
	var reference := .5*(float(previous.h)+float(current.h))+.15
	for _tick in 9:
		var mid := .5*(lo+hi)
		var hit := support_below(Vector3(mid.x,reference,-mid.y))
		if hit.get("mesh","")==previous.mesh:
			lo=mid
		else:
			hi=mid
	var boundary := .5*(lo+hi)
	var a := boundary-along*.002
	var b := boundary+along*.002
	var first := support_below(Vector3(a.x,reference,-a.y))
	var last := support_below(Vector3(b.x,reference,-b.y))
	return {"en":[boundary.x,boundary.y],"ray_spacing_m":.004,"before":first,"after":last,
		"rise_m":absf(float(first.get("h",reference))-float(last.get("h",reference)))}

func material_above(mesh_node: MeshInstance3D, en: Array) -> Array:
	var point := Vector2(en[0],en[1])
	var matches := []
	for slot in mesh_node.mesh.get_surface_count():
		var arrays := mesh_node.mesh.surface_get_arrays(slot)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for i in range(0,indices.size(),3):
			var a: Vector3 = mesh_node.global_transform*vertices[indices[i]]
			var b: Vector3 = mesh_node.global_transform*vertices[indices[i+1]]
			var c: Vector3 = mesh_node.global_transform*vertices[indices[i+2]]
			var pa := Vector2(a.x,-a.z)
			var pb := Vector2(b.x,-b.z)
			var pc := Vector2(c.x,-c.z)
			if absf((pb-pa).cross(pc-pa))>.000005 and Geometry2D.point_is_inside_triangle(point,pa,pb,pc):
				matches.append(mesh_node.get_active_material(slot).resource_name)
				break
	return matches

func check_tree_opening(obj: MeshInstance3D, tree: Dictionary) -> void:
	var base: Array = tree.trunk_en
	var origin := Vector2(base[0],base[1])
	var plant := scene.find_child(tree.name,true,false) as Node3D
	var trunks := scene.find_child("OuterDistrictTreeTrunks",true,false)
	var radius := 0.
	if trunks:
		for child in trunks.get_children():
			if child is CollisionShape3D and child.shape is CylinderShape3D:
				var xy := Vector2(child.global_position.x,-child.global_position.z)
				if xy.distance_to(origin)<.012:
					radius=child.shape.radius
					break
	var root_surfaces := material_above(obj,base)
	var probes := []
	var expected := true
	for kind: String in ["material_probes_en","stone_lip_probes_en"]:
		var suffix := "permeable tree bed" if kind=="material_probes_en" else "sawn grey edging"
		for en: Array in tree[kind]:
			var matches := material_above(obj,en)
			var hit := support_below(Vector3(en[0],float(tree.existing_soil_height_m)+.1,-float(en[1])))
			var ok: bool = matches.size()==1 and str(matches[0]).ends_with(suffix) and hit.get("mesh","")=="COL_GuocoLow_PublicReturnFlags"
			expected = expected and ok
			probes.append({"en":en,"materials":matches,"support":hit,"pass":ok})
	var root_gap := INF
	if plant:
		root_gap=Vector2(plant.global_position.x,-plant.global_position.z).distance_to(origin)
	contacts["tree"]={"name":tree.name,"center_en":base,"visual_axis_error_m":root_gap,
		"original_cylinder_radius_m":radius,"paving_surfaces_at_axis":root_surfaces,"probes":probes,
		"design_root_aperture_radius_m":tree.root_aperture_radius_m,"level_clear_path_width_m":tree.level_clear_path_width_m}
	check("retained_tree_and_flush_opening",root_gap<.01 and absf(radius-float(tree.trunk_radius_m))<.001 and root_surfaces.is_empty() and expected,contacts.tree)

func check_public_paving(frozen_rows: Array = []) -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/guoco-low-street.json"))
	var rows: Array = plan.surface_sections if frozen_rows.is_empty() else frozen_rows
	var transverse := []
	var misses := 0
	var surface_counts := {}
	var left := Vector2.ZERO
	for i in rows.size():
		var here := Vector2(rows[i].en[0], rows[i].en[1])
		var lo: Array = rows[maxi(0,i-1)].en
		var hi: Array = rows[mini(rows.size()-1,i+1)].en
		var tangent := Vector2(hi[0]-lo[0],hi[1]-lo[1]).normalized()
		left = Vector2(-tangent.y,tangent.x)
		var section := []
		for offset: float in [-.87,0.,.87]:
			var en := here + left*offset
			var h := float(rows[i].terrain_h)
			var hit := support_below(Vector3(en.x,h+.17,-en.y))
			if hit.is_empty():
				misses += 1
			var owner := str(hit.get("mesh","missing"))
			surface_counts[owner] = int(surface_counts.get(owner,0))+1
			section.append({"offset_m":offset,"en":[en.x,en.y],"contact":hit})
		transverse.append({"station_m":rows[i].station_m,"rays":section})
	var changes := []
	var previous := {}
	var fine_count := 0
	var fine_missing := 0
	var max_new_join := 0.
	var max_lip := 0.
	for i in range(1,rows.size()):
		var a := Vector2(rows[i-1].en[0],rows[i-1].en[1])
		var b := Vector2(rows[i].en[0],rows[i].en[1])
		var steps := ceili(a.distance_to(b)/.04)
		for j in range(0 if i==1 else 1,steps+1):
			var f := float(j)/steps
			var en := a.lerp(b,f)
			var h := lerpf(rows[i-1].terrain_h,rows[i].terrain_h,f)
			var hit := support_below(Vector3(en.x,h+.17,-en.y))
			fine_count += 1
			if hit.is_empty():
				fine_missing += 1
				previous = {}
				continue
			if not previous.is_empty() and previous.mesh != hit.mesh:
				var delta := absf(hit.h-previous.h)
				var lip := seam_at_street_level(previous,en,hit)
				changes.append({"lip":lip,"previous":previous,"next":{"en":[en.x,en.y],"h":hit.h,"mesh":hit.mesh},"rise_m":delta})
				if "COL_GuocoLow_PublicReturnFlags" in [previous.mesh,hit.mesh]:
					max_new_join=maxf(max_new_join,delta)
					max_lip=maxf(max_lip,lip.rise_m)
			previous={"en":[en.x,en.y],"h":hit.h,"mesh":hit.mesh}
	contacts={"cross_sections":transverse,"cross_missing":misses,"cross_owners":surface_counts,
		"fine_step_limit_m":.04,"fine_rays":fine_count,"fine_missing":fine_missing,"changes":changes,
		"max_new_mesh_join_rise_m":max_new_join,"max_lip_at_4mm_m":max_lip}
	check("traversable_cross_sections",misses==0 and fine_missing==0 and surface_counts.has("COL_GuocoLow_PublicReturnFlags"),surface_counts)
	check("new_ground_join",max_new_join<=.12 and max_lip<.022 and changes.size()>0,{"four_cm":max_new_join,"four_mm":max_lip})
	var obj := scene.find_child("COL_GuocoLow_PublicReturnFlags",true,false) as MeshInstance3D
	var wrong := []
	if obj and obj.mesh:
		for slot in obj.mesh.get_surface_count():
			var mat := obj.get_active_material(slot) as BaseMaterial3D
			if not mat or not plan.pbr_maps.has(mat.resource_name):
				wrong.append(slot)
				continue
			var paths := []
			for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				paths.append(tex.resource_path if tex else "")
			var uv: PackedVector2Array = obj.mesh.surface_get_arrays(slot)[Mesh.ARRAY_TEX_UV]
			var rect := Rect2(uv[0],Vector2.ZERO)
			for pt in uv:
				rect = rect.expand(pt)
			if paths != [plan.surface_textures[mat.resource_name],plan.pbr_maps[mat.resource_name][0],plan.pbr_maps[mat.resource_name][1]] or not mat.normal_enabled or rect.get_area() < .00001:
				wrong.append(slot)
			materials[mat.resource_name]={"textures":paths,"uv_vertices":uv.size(),"uv_span":[rect.size.x,rect.size.y]}
	check("native_pbr_materials",wrong.is_empty() and materials.size()==plan.pbr_maps.size(),{"wrong":wrong,"bindings":materials})
	if plan.has("retained_tree") and obj and obj.mesh:
		check_tree_opening(obj,plan.retained_tree)

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled = false
	scene = load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(24)
	graphics = DisplayServer.get_name() != "headless" and "--guoco-player-frames" in OS.get_cmdline_user_args()
	if graphics:
		scene.hud.hide()
	if "--guoco-public-sections" in OS.get_cmdline_user_args():
		check_public_paving()
	var spec := {}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--guoco-plan="):
			spec = JSON.parse_string(FileAccess.get_file_as_string(arg.trim_prefix("--guoco-plan=")))
	if spec.has("frozen_reference_sections"):
		check_public_paving(spec.frozen_reference_sections)
		var repeated := []
		for pair: Dictionary in spec.get("previous_junctions", []):
			var readings := []
			for side: String in ["previous","next"]:
				var record: Dictionary = pair[side]
				var en: Array = record.en
				var foot := Vector3(en[0],float(record.h)+.12,-float(en[1]))
				var hit := support_below(foot)
				readings.append({"en":en,"previous_h":record.h,"previous_mesh":record.mesh,"candidate":hit})
			var first: Dictionary = readings[0].candidate
			var last: Dictionary = readings[1].candidate
			var valid := not first.is_empty() and not last.is_empty()
			var rise := absf(float(first.get("h",0))-float(last.get("h",0)))
			check("repeated_old_junction_%d"%repeated.size(),valid and rise<.12,readings)
			repeated.append({"before_rise_m":pair.rise_m,"candidate_rise_m":rise,"rays":readings})
		contacts["repeated_first_attempt_junctions"] = repeated
	for xy: Array in spec.get("sample_enu_plan",[]):
		profiles.append({"en":xy,"layers":column(xy)})
	var lines: Dictionary=spec.get("lines",{})
	if lines.is_empty():
		var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/guoco-frontages.json"))
		lines={"frontage_lower":map.ground_walks.frontage_lower}
	for key:String in lines:
		await one_route(key,lines[key])
	store_output()
	quit(2 if ever_failed else 0)
