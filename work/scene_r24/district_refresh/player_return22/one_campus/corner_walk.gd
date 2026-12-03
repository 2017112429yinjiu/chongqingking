extends "walk.gd"
## The ordinary player crosses the original gate, follows the court around and returns.
## For each eye the native frame is saved before applying a depth-tested diagnostic material.
var face_stations: Array = []
var turn_frames: Array = []
var playing_polygon := PackedVector2Array()
var floor_samples: Array = []
var end_en: Vector2
var long_en: Vector2
var inward_en: Vector2
var wing_length: float
var gallery_depth: float
var roof_height: float
var measured_slots: Array = []
var material_black: StandardMaterial3D
var use_corner: bool
var turn_marks: Array = []

func flat(colour: Color) -> StandardMaterial3D:
	var finish := StandardMaterial3D.new()
	finish.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	finish.disable_fog = true
	finish.albedo_color = colour
	return finish

func initialize_faces() -> void:
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(venue.SITE))
	use_corner = spec.has("wing_near_en")
	for corner:Array in spec.court_en:
		playing_polygon.append(Vector2(corner[0],corner[1]))
	# Parent envelope bound to the metre-scale donor in the released editable source.
	end_en = Vector2(66.64-12.84,209.82)
	long_en = Vector2.RIGHT
	inward_en = Vector2.UP * -1.
	wing_length = 25.68
	gallery_depth = (26.08-23.76)*1.22
	roof_height = 37.78+9.65*1.28
	if use_corner:
		end_en = Vector2(spec.wing_near_en[0],spec.wing_near_en[1])
		var angle := deg_to_rad(float(spec.wing_heading_deg))
		long_en = Vector2(sin(angle),cos(angle))
		inward_en = Vector2(-long_en.y,long_en.x)
		wing_length = spec.wing_length_m
		gallery_depth = 1.92
		roof_height = spec.playing_floor_m+12.02
		turn_marks = spec.get("turn_marks_en",[])
	var shader := Shader.new()
	shader.code = FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("wing_faces.gdshader"))
	var diagnostic := ShaderMaterial.new()
	diagnostic.shader = shader
	for entry in [["near_en",end_en],["long_en",long_en],["inward_en",inward_en],["length_m",wing_length],["gallery_depth",gallery_depth],["roof_height",roof_height]]:
		diagnostic.set_shader_parameter(entry[0],entry[1])
	var field := flat(Color.BLUE)
	var baskets := flat(Color.CYAN)
	material_black = flat(Color.BLACK)
	for mesh: MeshInstance3D in venue.yard.find_children("*","MeshInstance3D",true,false):
		if mesh.name not in ["ClassroomWing","CourtSurfaces","BasketballHoopsAndNets"]:continue
		for surface in mesh.mesh.get_surface_count():
			var live := mesh.get_active_material(surface)
			if mesh.name=="CourtSurfaces" and live.resource_name.get_slice(".",0) not in ["Court","Paint","Runoff"]:continue
			var id: Material = diagnostic if mesh.name=="ClassroomWing" else (field if mesh.name=="CourtSurfaces" else baskets)
			measured_slots.append([mesh,surface,mesh.get_surface_override_material(surface),id])

func draw_capture(label:String) -> void:
	RenderingServer.force_draw(false,1./60.)
	var image := root.get_texture().get_image()
	check(label,image.get_size()==Vector2i(800,500) and image.save_png(output.path_join(label+".png"))==OK)

func camera_record(cam: Camera3D) -> Dictionary:
	var pose := cam.get_camera_transform()
	var f := -pose.basis.z
	var eye := pose.origin
	var towards := (end_en+long_en*wing_length*.5-Vector2(eye.x,-eye.z)).normalized()
	return {"view_origin_enu":enu(eye),"forward_godot":vec(f),"basis_xyz":[vec(pose.basis.x),vec(pose.basis.y),vec(pose.basis.z)],
		"heading_deg":rad_to_deg(atan2(f.x,-f.z)),"vertical_fov":cam.fov,"near_m":cam.near,"far_m":cam.far,
		"horizontal_bearing_to_wing_deg":rad_to_deg(atan2(towards.x,towards.y)),
		"angle_from_gallery_outward_normal_deg":rad_to_deg(acos(clampf(towards.dot(inward_en),-1.,1.))),
		"body_enu":enu(actor.body.global_position),"eye_above_feet_m":eye.y-actor.body.global_position.y,
		"body_id":actor.body.get_instance_id(),"is_current":root.get_camera_3d()==cam,"physics_tick":Engine.get_physics_frames()}

func take_faces(id:String,cam:Camera3D) -> void:
	await process_frame
	cam.force_update_transform()
	cam.reset_physics_interpolation()
	await process_frame
	check(id+"_current",cam==root.get_camera_3d())
	draw_capture(id)
	for mode in ["off","ids","restore"]:
		for row:Array in measured_slots:
			var mesh:MeshInstance3D=row[0]
			var material:Material=row[2] if mode=="restore" else (material_black if mode=="off" else row[3])
			mesh.set_surface_override_material(row[1],material)
		if mode!="restore":draw_capture(id+"-"+mode)
	var data:=camera_record(cam)
	data["id"]=id
	face_stations.append(data)

func save_measurements() -> void:
	var data:={"engine":Engine.get_version_info().string,"device":RenderingServer.get_video_adapter_name(),
		"backend":RenderingServer.get_current_rendering_method(),"size":[800,500],"new_wing":use_corner,
		"facade":{"near_en":[end_en.x,end_en.y],"axis_en":[long_en.x,long_en.y],"inward_en":[inward_en.x,inward_en.y],"length_m":wing_length},
		"stations":face_stations,"turn":turn_frames,"playing_floor_samples":floor_samples}
	FileAccess.open(output.path_join("corner.json"),FileAccess.WRITE).store_string(JSON.stringify(data," ")+"\n")

func photo(id:String,target:Variant=null) -> void:
	if not graphics:return
	if id=="01-street-player":
		initialize_faces()
		var source: String=get_script().resource_path.get_base_dir().path_join("../dec03_feedback/cameras.json")
		var reg: Dictionary={}
		for item:Dictionary in JSON.parse_string(FileAccess.get_file_as_string(source)):
			if item.id=="02-street-side":reg=item
		var fixed:=Camera3D.new()
		fixed.cull_mask=actor.camera.cull_mask & ~actor.FIRST_PERSON_BODY_LAYER
		scene.add_child(fixed)
		fixed.global_position=wp(reg.eye_enu)
		var direction:=wp(reg.target_enu)-wp(reg.eye_enu)
		fixed.look_at(fixed.global_position+direction)
		fixed.fov=reg.fov_deg
		fixed.make_current()
		await take_faces("fixed-street",fixed)
		actor.camera.make_current()
		fixed.queue_free()
		actor.camera.look_at(actor.camera.global_position+direction)
		actor._sync_angles()
		await take_faces("street-player",actor.camera)
		save_measurements()
	await super.photo(id,target)
	if id=="04-main-court-facing-school":
		await take_faces("inside-facing",actor.camera)
		save_measurements()
	if id=="08-shoulder-return":save_measurements()

func sample_body() -> void:
	super.sample_body()
	if trace_enabled and current_stage=="onto_the_registered_main_field" and Engine.get_physics_frames()%24==0:
		var actual:Vector3=actor.body.global_position
		var foot:Dictionary=physical_floor(actual)
		floor_samples.append({"enu":enu(actual),"tick":Engine.get_physics_frames(),"owner":foot.get("owner",""),
			"inside_painted_rectangle":Geometry2D.is_point_in_polygon(Vector2(actual.x,-actual.z),playing_polygon)})
	if not graphics or not trace_enabled or current_stage!="onto_the_registered_main_field" or turn_frames.size()>=turn_marks.size():return
	var mark:Array=turn_marks[turn_frames.size()]
	var p:Vector3=actor.body.global_position
	if Vector2(p.x,-p.z).distance_to(Vector2(mark[0],mark[1]))>.35:return
	var name:="turn-%02d"%(turn_frames.size()+1)
	draw_capture(name)
	var record:=camera_record(actor.camera)
	record["frame"]=name+".png"
	turn_frames.append(record)
