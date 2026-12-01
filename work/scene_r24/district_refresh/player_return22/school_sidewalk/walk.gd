extends "../../continuous_site_walk.gd"
## A single normally spawned explorer walks the public pavement, turns on the street and returns.
const PLAN := "res://assets/district_500/school-sidewalk.json"
const STATIONS := [Vector2(-3.30,-2.54), Vector2(-1.00,-2.66), Vector2(1.53,-2.78),
		Vector2(4.15,-2.95), Vector2(6.65,-3.08), Vector2(9.10,-3.32), Vector2(11.55,-3.92),
		Vector2(14.30,-4.86)]
var images := []

func street_point(station: Vector2) -> Vector3:
	var axis := Vector2(2.12,1.70).normalized()
	var p := Vector2(89.55,188.28) + station.x*axis + station.y*Vector2(-axis.y,axis.x)
	return Vector3(p.x,0,-p.y)

func street_frame(label: String, toward: Variant = null) -> void:
	var actor = scene.explorer
	if toward != null:
		actor.aim_route_test(toward)
	await frames(3)
	var pager := scene.get_node("DistrictCells")
	var state: Dictionary
	var settled := false
	for tick in 2400:
		await process_frame
		state = pager.snapshot()
		if state.high.size()==5 and state.pending.is_empty() and state.wanted.all(func(id):return id in state.high):
			settled=true
			break
	check(label+"_paging",settled)
	if graphics:
		RenderingServer.force_draw(false,1.0/60.0)
		var error := root.get_texture().get_image().save_png(output.path_join(label+".png"))
		check(label+"_saved",error==OK)
	images.append({"id":label,"foot_enu":enu(actor.body.global_position),"eye_enu":enu(actor.camera.global_position),
			"tick":Engine.get_physics_frames(),"high":state.high,"pending":state.pending})

func material_check(plan: Dictionary) -> Dictionary:
	var district:=scene.get_node("City/OuterDistrict500")
	var checked: Dictionary={}
	var wrong: Array=[]
	for label: String in plan.replacement_meshes + plan.new_meshes:
		var part:=district.find_child(label,true,false) as MeshInstance3D
		if not part or not part.mesh:
			wrong.append([label,"missing mesh"])
			continue
		if plan.borrowed_materials.has(label):
			var original_slots: Array = plan.borrowed_materials[label].values()
			var installed_slots: Array = []
			var mapped := true
			for surface in part.mesh.get_surface_count():
				var inherited := part.get_active_material(surface)
				installed_slots.append(str(inherited.resource_name) if inherited else "")
				var coords: PackedVector2Array = part.mesh.surface_get_arrays(surface)[Mesh.ARRAY_TEX_UV]
				mapped = mapped and not coords.is_empty()
			original_slots.sort()
			installed_slots.sort()
			check("original_retaining_materials_and_uv", mapped and installed_slots==original_slots,
				{"expected":original_slots,"installed":installed_slots,"uv":mapped})
			continue
		for surface in part.mesh.get_surface_count():
			var mat:=part.get_active_material(surface) as BaseMaterial3D
			if not mat or not plan.pbr_maps.has(mat.resource_name):
				wrong.append([label,surface,"missing material"])
				continue
			var uv: PackedVector2Array = part.mesh.surface_get_arrays(surface)[Mesh.ARRAY_TEX_UV]
			var bounds:=Rect2(uv[0],Vector2.ZERO) if not uv.is_empty() else Rect2()
			for v in uv:bounds=bounds.expand(v)
			var textures: Array=[]
			for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				textures.append(tex.resource_path if tex!=null else "")
			var expected: Array=[plan.surface_textures[mat.resource_name],plan.pbr_maps[mat.resource_name][0],plan.pbr_maps[mat.resource_name][1]]
			if textures!=expected or not mat.normal_enabled or bounds.get_area()<=.000001:
				wrong.append([label,surface,mat.resource_name,textures,bounds.size])
			checked[mat.resource_name]={"maps":textures,"uv_count":uv.size(),"uv_span":[bounds.size.x,bounds.size.y]}
	check("mapped_street_finishes",wrong.is_empty() and checked.size()==plan.pbr_maps.size(),{"problems":wrong,"expected":plan.pbr_maps.size(),"found":checked.size()})
	return checked

func fixed_eye_heights() -> Dictionary:
	var guide: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("views.json")))
	var measured: Dictionary={}
	for view: Dictionary in guide.views:
		var eye: Array=view.eye_enu
		var foot:=Vector3(eye[0],float(eye[2])-1.65,-float(eye[1]))
		var hit:=preload("res://scripts/build_collisions.gd").raycast_ground(scene,foot+Vector3.UP*.25,.58)
		if not check(str(view.id)+"_foot_support",not hit.is_empty()):continue
		var height:float=float(eye[2])-hit.position.y
		measured[view.id]={"eye_height_m":height,"support":str(hit.collider.get_parent().name)}
		check(str(view.id)+"_eye_height",absf(height-1.65)<.055,measured[view.id])
	return measured

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	graphics=DisplayServer.get_name()!="headless"
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics:root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var actor=scene.explorer
	var front_entry := "--player-return=school-front" in OS.get_cmdline_user_args()
	if front_entry:
		var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("views.json"))).views[0]
		var published: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-views.json"))["school-front"]
		var eye := Vector3(reference.eye_enu[0], reference.eye_enu[2], -reference.eye_enu[1])
		var aim := Vector3(reference.target_enu[0], reference.target_enu[2], -reference.target_enu[1])
		var eye_error: float = actor.camera.global_position.distance_to(eye)
		var heading_error := rad_to_deg((aim-eye).angle_to(-actor.camera.global_basis.z))
		check("registered_normal_front_entry", published==reference and actor.walking and actor.body.is_on_floor()
				and eye_error<0.10 and heading_error<0.10 and is_equal_approx(actor.camera.fov, float(reference.fov_deg)),
				{"eye_enu":enu(actor.camera.global_position),"eye_error_m":eye_error,"bearing_error_deg":heading_error,"fov_deg":actor.camera.fov})
		await street_frame("normal-front-entry")
	scene.hud.hide()
	var body_id:int=actor.body.get_instance_id()
	var start:Vector3=actor.body.global_position
	var goals:Array=[]
	var stations: Array = STATIONS.duplicate()
	if "--old-contact" in OS.get_cmdline_user_args():
		stations[-2] = Vector2(11.55, -3.50)
		stations[-1] = Vector2(14.11, -3.66)
	var visiting_apron := "--forecourt" in OS.get_cmdline_user_args()
	if visiting_apron:
		stations = [STATIONS[0], STATIONS[1], STATIONS[2], Vector2(1.52,-0.63),
			Vector2(1.52,0.25), Vector2(1.52,0.73), Vector2(1.52,1.35),
			Vector2(0.47,1.59), Vector2(-0.63,1.66)]
	if front_entry:
		stations = stations.slice(2)
	for st:Vector2 in stations:goals.append(street_point(st))
	var start_gap:=Vector2(start.x-goals[0].x,start.z-goals[0].z).length()
	var good:=check("normal_sidewalk_spawn",actor.walking and actor.body.is_on_floor() and start_gap<.18,{"gap_m":start_gap})
	if good:good=bool((await leg_without_placement("along_pavement",goals.slice(1)))["pass"])
	if good:
		var look: Vector3 = goals[-2]
		if visiting_apron:
			look = street_point(Vector2(-5.3,3.37))
			look.y = actor.camera.global_position.y
		await street_frame("left-return-from-apron" if visiting_apron else "turn-on-pavement",look)
		goals.reverse()
		good=bool((await leg_without_placement("back_on_pavement",goals.slice(1)))["pass"])
	if good:await street_frame("back-at-start",goals[-2])
	var end:Vector3=actor.body.global_position
	var gap:=start.distance_to(end)
	check("round_trip",good and body_id==actor.body.get_instance_id() and gap<.48,{"gap_m":gap})
	var plan: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(PLAN))
	var mats:=material_check(plan)
	var heights:=fixed_eye_heights()
	var result:={"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),
		"device":RenderingServer.get_video_adapter_name(),"start_enu":enu(start),"end_enu":enu(end),"closure_m":gap,"start_body":body_id,
		"end_body":actor.body.get_instance_id(),"teleports_between_legs":0,"journey":walks,"player_views":images,
		"live_materials":mats,"fixed_eye_heights":heights,"checks":checks}
	FileAccess.open(output.path_join("street-walk.json"),FileAccess.WRITE).store_string(JSON.stringify(result," "))
	quit(2 if ever_failed else 0)
