extends "../../scene_r24/day_one/verify.gd"

const NanquGrade := preload("res://scripts/nanqu_rail_grade.gd")
func is_graded_deck(surface: String) -> bool:
	return surface.begins_with("COL_Road_59146775_") or surface == "COL_R24_LinkDeck_R24_link_asphalt"

func support(space: PhysicsDirectSpaceState3D, x: float, z: float, h: Variant, expected_surface: String = "") -> Array:
	var top := 80.0 if h == null else float(h) + 0.38
	var low := -13.0 if h == null else float(h) - 1.65
	var ray := PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, low, z), 1)
	var skipped: Array[RID] = []
	while true:
		var hit := space.intersect_ray(ray)
		if hit.is_empty():
			break
		var owner_name := str(hit.collider.get_parent().name)
		if expected_surface.is_empty() or owner_name == expected_surface:
			return [snappedf(hit.position.y, 0.001), owner_name]
		skipped.append(hit.rid)
		ray.exclude = skipped
	return [null, ""]

func graded_grid_owners() -> Dictionary:
	# The old grid query stores heights only. Its source retains the sampled deck at each level.
	var survey: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://../../scene_r24/district_age/survey_after.json"))
	var owners := {}
	for point: Array in survey.grid:
		var levels: Array = point[2]
		if not levels.is_empty() and is_graded_deck(levels[0][1]):
			owners[Vector2(point[0], -float(point[1]))] = levels[0][1]
	return owners

func joint_support(space: PhysicsDirectSpaceState3D, x: float, z: float, reference: float,
		owner_name: String, joints: Array) -> Array:
	# At a boundary a ray may land exactly between two separately clipped triangle meshes.
	# Two different registered decks must meet within 2 cm and include the original owner.
	for direction: Vector2 in [Vector2.RIGHT, Vector2.DOWN]:
		var offset := direction * 0.01
		var a := support(space, x - offset.x, z - offset.y, reference)
		var b := support(space, x + offset.x, z + offset.y, reference)
		if not is_graded_deck(a[1]) or not is_graded_deck(b[1]) or a[1] == b[1]:
			continue
		if owner_name not in [a[1], b[1]] or absf(a[0] - b[0]) > 0.02:
			continue
		if maxf(absf(a[0] - reference), absf(b[0] - reference)) > 0.10:
			continue
		joints.append({"xz": [x, z], "reference_m": reference, "source": owner_name,
				"center": support(space, x, z, reference), "offset_xz": [offset.x, offset.y],
				"negative": a, "positive": b})
		return a if a[1] == owner_name else b
	return [null, ""]

func survey_support(space: PhysicsDirectSpaceState3D, x: float, z: float, old_height: Variant,
		surface: String, plan: Dictionary, results: Dictionary, group: String) -> Array:
	if old_height == null or plan.is_empty() or not is_graded_deck(surface):
		return support(space, x, z, old_height)
	var reference := float(old_height) + NanquGrade.delta_at(x, plan)
	var hit := support(space, x, z, reference, surface)
	results[group] += 1
	if hit[0] == null:
		hit = joint_support(space, x, z, reference, surface, results.joints)
	if hit[0] == null:
		results.misses.append([group, x, z, reference, surface])
	else:
		results.max_error_m = maxf(results.max_error_m, absf(float(hit[0]) - reference))
	return hit

func verify()->void:
	output=preload("res://scripts/qa_context.gd").directory()
	scene=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(scene)
	while not scene.get("gameplay"):await physics_frame
	await frames(15)
	var space:=scene.get_world_3d().direct_space_state
	var query:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://../../scene_r24/district_age/road_queries.json"))
	var rows:=[];var grid:=[];var absent:=[];var props:=[]
	var grade_plan:=NanquGrade.installed_plan(scene)
	var grid_owners := {} if grade_plan.is_empty() else graded_grid_owners()
	if not grade_plan.is_empty() and grid_owners.is_empty():
		push_error("Missing bridge deck owners in the original district survey grid")
		quit(2)
		return
	var graded := {"sections": 0, "grid": 0, "joints": [], "misses": [], "max_error_m": 0.0}
	for row: Array in query.sections:
		var hit := survey_support(space, row[2], row[3], row[4], row[5], grade_plan, graded, "sections")
		rows.append(row + hit)
		if hit[0] == null:
			absent.append(row)
	for pt: Array in query.ground_grid:
		var surface: String = grid_owners.get(Vector2(pt[0], pt[1]), "")
		grid.append(pt + survey_support(space, pt[0], pt[1], pt[2], surface, grade_plan, graded, "grid"))
	var layout:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_age/layout.json"))
	var omit:Array[RID]=[]
	for m in scene.find_children("*","MeshInstance3D",true,false):
		if str(m.name).begins_with("COL_Yard20_Bike") or str(m.name).begins_with("COLH_Yard20_Parked"):
			for body in m.get_children():
				if body is StaticBody3D:omit.append(body.get_rid())
	for pt:Array in layout.posts+layout.tyres+layout.pump_feet:
		var p:=Vector3(pt[0],pt[1],pt[2])
		var r:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.18,p-Vector3.UP*.32,1)
		r.exclude=omit
		var contact:=space.intersect_ray(r)
		props.append({"point":pt,"error_m":null if contact.is_empty() else p.y-contact.position.y,"support":"" if contact.is_empty() else str(contact.collider.get_parent().name)})
	var verge:=[]
	for at in range(225,345):
		var x:=float(at)*.1
		var stations:Array=layout.road.south_asphalt_joint
		var near:Array=stations[0]
		for j:Array in stations:
			if absf(x-float(j[0]))<absf(x-float(near[0])):near=j
		var y:float=-near[1]-(x-float(near[0]))*.071
		for k in range(-12,15):
			var z:=y+k*.012
			verge.append([x,z]+support(space,x,z,8.7))
	var median:=[]
	for p:Array in JSON.parse_string(FileAccess.get_file_as_string("res://../../scene_r24/district_age/median_sections.json")):
		var h:=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p[0],p[2]+1.,p[1]),Vector3(p[0],p[2]-.60,p[1]),1))
		median.append(p+[null,""] if h.is_empty() else p+[h.position.y,str(h.collider.get_parent().name)])
	var median_edge:=[]
	for p:Array in JSON.parse_string(FileAccess.get_file_as_string("res://../../scene_r24/district_age/median_open_pixels.json")):
		var h:=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p[0],14.,p[1]),Vector3(p[0],-2.,p[1]),1))
		median_edge.append(p+[null,""] if h.is_empty() else p+[h.position.y,str(h.collider.get_parent().name)])
	var report={"western_extra":median_edge,"western_median":median,"south_joint":verge,"routes":query.routes,"sections":rows,"grid":grid,"void_samples":absent,"contacts":props,"engine":Engine.get_version_info().string,"scene":scene.scene_identity.get("district_connections",{}),"registered_bridge_grade_rays":graded.sections,"registered_bridge_grid_rays":graded.grid,"graded_bridge":graded,"below_another_level":query.probes_below_a_higher_surface,"underground_projection":query.underground_alignment_excluded}
	FileAccess.open(output.path_join("district.json"),FileAccess.WRITE).store_string(JSON.stringify(report))
	quit(2 if not graded.misses.is_empty() else 0)
