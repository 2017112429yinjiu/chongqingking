extends "../../continuous_site_walk.gd"
## Capture the unmodified public view first. Two diagnostic draws keep every normal occluder and depth test.
const IDS = {"field": Color.RED, "paint": Color.GREEN, "basket": Color.BLUE,
	"wing": Color.YELLOW, "windows": Color.CYAN, "arcade": Color.MAGENTA}
var typed_slots: Array = []
var flat_materials: Dictionary = {}
var evidence: Array = []
var live_finishes: Dictionary = {}

func point(a: Array) -> Vector3:
	return Vector3(a[0],a[2],-a[1])

func category(mesh: String, finish: String) -> String:
	var material := finish.get_slice(".",0)
	if mesh in ["CourtSurfaces","COL_LowerYardSportDeck"]:
		if material in ["Court","Runoff"]: return "field"
		if material == "Paint": return "paint"
	elif mesh == "LowerYardCourtLines": return "paint"
	elif mesh in ["BasketballHoopsAndNets","LowerYardBaskets"]: return "basket"
	elif mesh in ["ClassroomWing","COL_StreetClassroomWing","StreetClassroomWindowBays","StreetClassroomArcadeRails"]:
		if material in ["Building","Yard","Gate"]: return ""
		if material in ["Glass","Recess"]: return "windows"
		if mesh == "StreetClassroomArcadeRails" or material in ["Iron","Rail"]: return "arcade"
		return "wing"
	return ""

func index_live_geometry() -> void:
	for key in ["off"]+IDS.keys():
		var flat:=StandardMaterial3D.new()
		flat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		flat.albedo_color=Color.BLACK if key=="off" else IDS[key]
		flat_materials[key]=flat
	for mesh:MeshInstance3D in scene.get_node("SchoolCourt").find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree() or mesh.mesh==null:continue
		for i in mesh.mesh.get_surface_count():
			var active:=mesh.get_active_material(i)
			if not active:continue
			if scene.get_node_or_null("SchoolCourt/StreetSideCampus") and scene.get_node("SchoolCourt/StreetSideCampus").is_ancestor_of(mesh):
				var finish := active as BaseMaterial3D
				var uvs: PackedVector2Array = mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV]
				var bounds := Rect2(uvs[0], Vector2.ZERO) if not uvs.is_empty() else Rect2()
				for uv in uvs:bounds=bounds.expand(uv)
				var bound := finish != null and finish.albedo_texture != null and finish.normal_enabled and finish.normal_texture != null and bounds.get_area()>.000001
				if not bound:check(str(mesh.name)+"_"+str(i)+"_pbr_uv",false,active.resource_name)
				live_finishes[active.resource_name]={"example":str(mesh.name),"albedo_and_normal_bound":bound,"uv_area":bounds.get_area(),"uv_corners":uvs.size()}
			var owner:=category(str(mesh.name),active.resource_name)
			if owner.is_empty():continue
			typed_slots.append([mesh,i,owner,mesh.get_surface_override_material(i)])

func apply_ids(mode: String) -> void:
	for row: Array in typed_slots:
		var mesh: MeshInstance3D=row[0]
		var mat: Material=row[3] if mode=="native" else flat_materials["off" if mode=="off" else row[2]]
		mesh.set_surface_override_material(row[1],mat)

func capture_image(name: String) -> void:
	RenderingServer.force_draw(false,1.0/60.0)
	var picture:=root.get_texture().get_image()
	check(name,picture.get_size()==Vector2i(800,500) and picture.save_png(output.path_join(name+".png"))==OK)
	print("CQ_STREET_FRAME ",name)

func floor_at(x: float,n: float) -> Dictionary:
	var ray:=PhysicsRayQueryParameters3D.create(Vector3(x,45.4,-n),Vector3(x,34.5,-n),1)
	ray.hit_back_faces=true
	var hit=scene.get_world_3d().direct_space_state.intersect_ray(ray)
	return {} if hit.is_empty() else {"owner":str(scene.get_path_to(hit.collider)),"h":hit.position.y}

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	for tick in 1500:
		await physics_frame
		if scene.gameplay:break
	if not check("ready",scene.gameplay!=null and DisplayServer.get_name()!="headless"):quit(2);return
	await frames(25)
	scene.hud.hide()
	var camera:=Camera3D.new()
	camera.cull_mask=scene.explorer.camera.cull_mask & ~scene.explorer.FIRST_PERSON_BODY_LAYER
	scene.add_child(camera)
	camera.make_current()
	var src: String=get_script().resource_path.get_base_dir().path_join("../dec03_feedback/cameras.json")
	var fixed: Dictionary={}
	for row:Dictionary in JSON.parse_string(FileAccess.get_file_as_string(src)):
		if row.id=="02-street-side":fixed=row
	if not check("frozen_matrix",not fixed.is_empty() and point(fixed.eye_enu).is_equal_approx(Vector3(70,41,-166.6)) and point(fixed.target_enu).is_equal_approx(Vector3(65,54.5,-224)) and float(fixed.fov_deg)==68.0,fixed):quit(2);return
	var base_eye:=point(fixed.eye_enu)
	var direction:=point(fixed.target_enu)-base_eye
	var stations: Array=[{"id":"02-street-side","eye":base_eye,"support":{}}]
	for nearby: Array in [["standing-shoulder",70.00,166.60],["one-step-west",69.24,166.92]]:
		var hit:=floor_at(nearby[1],nearby[2])
		if not check(str(nearby[0])+"_standing_ground",not hit.is_empty(),hit):quit(2);return
		stations.append({"id":nearby[0],"eye":Vector3(nearby[1],hit.h+1.65,-nearby[2]),"support":hit})
	index_live_geometry()
	var cache=scene.get_node_or_null("DistrictCells")
	for st: Dictionary in stations:
		camera.global_position=st.eye
		camera.look_at(st.eye+direction)
		camera.fov=fixed.fov_deg
		camera.force_update_transform()
		camera.reset_physics_interpolation()
		if cache:
			cache.request_focus(camera)
			for tick in 900:
				await process_frame
				if tick>22 and cache.pending.is_empty() and cache.preparing.is_empty():break
		else:
			# With streaming disabled there is no cell-loading frame to flush a new camera transform.
			await process_frame
			await process_frame
		var view := camera.get_camera_transform()
		var live_camera := root.get_camera_3d() == camera and view.origin.is_equal_approx(st.eye) and (-view.basis.z).is_equal_approx(direction.normalized())
		if not check(str(st.id)+"_active_camera",live_camera,{"origin_enu":enu(view.origin),"camera":str(camera.get_path())}):
			quit(2)
			return
		apply_ids("native")
		capture_image(st.id)
		apply_ids("off")
		capture_image(st.id+"-ids-off")
		apply_ids("color")
		capture_image(st.id+"-ids-on")
		apply_ids("native")
		var hits: Array=[]
		for sample:Vector2 in [Vector2(310,175),Vector2(402,183),Vector2(560,398),Vector2(690,390),Vector2(390,250)]:
			var start:=camera.project_ray_origin(sample)
			var ray:=PhysicsRayQueryParameters3D.create(start,start+camera.project_ray_normal(sample)*145,1)
			ray.hit_back_faces=true
			var hit=scene.get_world_3d().direct_space_state.intersect_ray(ray)
			hits.append({"pixel":[sample.x,sample.y],"owner":"" if hit.is_empty() else str(scene.get_path_to(hit.collider))})
		evidence.append({"id":st.id,"eye_enu":enu(st.eye),"target_enu":enu(st.eye+direction),"fov_deg":camera.fov,
			"resolution":[800,500],"rotation_godot":[str(camera.global_basis.x),str(camera.global_basis.y),str(camera.global_basis.z)],
			"support":st.support,"active_cells":[] if not cache else cache.active.duplicate(),"physics_samples":hits})
	var slots: Array=[]
	for slot:Array in typed_slots:
		slots.append({"node":str(scene.get_path_to(slot[0])),"surface":slot[1],"category":slot[2]})
	var result:={"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),
		"device":RenderingServer.get_video_adapter_name(),"capture":"normal material pass then depth-tested black/colour object-mask pair with all other drawables unchanged",
		"stations":evidence,"material_slots":slots,"live_finishes":live_finishes,"checks":checks}
	FileAccess.open(output.path_join("views.json"),FileAccess.WRITE).store_string(JSON.stringify(result,"  ")+"\n")
	quit(2 if ever_failed else 0)
