extends "../school_street_side/walk.gd"
## All main stages use the CharacterBody3D received from the normal game's exploration entrance.
var boundary := PackedVector2Array()
var trace: Array=[]
var extent_tests: Array=[]
var outside_ticks := 0
var furthest_outside := 0.0
var trace_enabled := false
var current_stage := ""

func footprint_distance(p: Vector2) -> float:
	if Geometry2D.is_point_in_polygon(p,boundary):return 0.
	var h:=INF
	for i in boundary.size():
		h=minf(h,Geometry2D.get_closest_point_to_segment(p,boundary[i],boundary[(i+1)%boundary.size()]).distance_to(p))
	return h

func sample_body() -> void:
	if not trace_enabled:return
	var q:Vector3=actor.body.global_position
	var d:=footprint_distance(Vector2(q.x,-q.z))
	if venue.inside and d>.21:
		outside_ticks+=1
		furthest_outside=maxf(furthest_outside,d)
	if Engine.get_physics_frames()%8==0:
		trace.append({"tick":Engine.get_physics_frames(),"stage":current_stage,"foot_enu":enu(q),
			"through_gate":venue.inside,"outside_distance_m":d,"floor":actor.body.is_on_floor()})

func physical_floor(q: Vector3) -> Dictionary:
	var params:=PhysicsRayQueryParameters3D.create(q+Vector3.UP*.25,q-Vector3.UP*.45,1,[actor.body.get_rid()])
	params.hit_back_faces=true
	var hit=scene.get_world_3d().direct_space_state.intersect_ray(params)
	return {} if hit.is_empty() else {"owner":str(scene.get_path_to(hit.collider.get_parent())),"enu":enu(hit.position)}

func stage(leg:String,id:String,goals:Array) -> bool:
	current_stage=id
	return await walk_section(leg,id,goals)

func reversed_path(route:Array) -> Array:
	var rev:=route.duplicate()
	rev.reverse()
	return rev

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	graphics=DisplayServer.get_name()!="headless"
	RenderingServer.render_loop_enabled=false
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	if graphics:root.size=Vector2i(800,500)
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	for tick in 1500:
		await physics_frame
		if scene.gameplay:break
	if not check("normal_first_shift",scene.gameplay!=null):quit(2);return
	await frames(28)
	actor=scene.explorer
	venue=scene.get_node("SchoolCourt")
	var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(venue.SITE))
	for q:Array in cfg.boundary_enu:boundary.append(Vector2(q[0],q[1]))
	var start:Vector3=actor.body.global_position
	var start_id:int=actor.body.get_instance_id()
	var camera_id:int=actor.camera.get_instance_id()
	var street:Array=[start]
	for q:Array in cfg.street_approach_en.slice(1):street.append(Vector3(q[0],0.,-q[1]))
	var public_apron:Array=[plaza(1.52,-.62),plaza(1.52,.34),plaza(1.52,.80),plaza(1.52,1.40),plaza(.64,2.08),plaza(-.76,2.91),venue.local_goal(0,-1.08)]
	var into_gate:Array=[venue.local_goal(0,.64)]+venue.link.slice(1)
	var to_court:Array=[venue.court_goal(1.84,6.30),venue.court_goal(.48,12.9)]
	var to_wing:Array=[venue.court_goal(-2.1,18.66),venue.court_goal(-1.57,22.66),venue.court_goal(-1.44,24.52)]
	var field_mesh=venue.yard.get_node("Campus/CourtSurfaces")
	var wing_mesh=venue.yard.get_node("Campus/ClassroomWing")
	check("one_main_court_and_wing",scene.find_children("CourtSurfaces","MeshInstance3D",true,false).size()==1 and scene.find_children("ClassroomWing","MeshInstance3D",true,false).size()==1)
	var former:Array=[]
	for name in ["COL_LowerYardSportDeck","LowerYardBaskets","COL_StreetClassroomWing","COL_LowerYardGalleryWalk","COL_Dec03_SchoolLinkFlags","COL_Dec03_SchoolTerraceMasonry"]:
		if scene.find_child(name,true,false)!=null:former.append(name)
	check("superseded_court_classroom_bridge_and_terrace_removed",former.is_empty(),former)
	check("normal_street_body",Vector2(start.x,-start.z).distance_to(Vector2(70.,166.6))<.23 and actor.body.is_on_floor(),enu(start))
	var cache=scene.get_node_or_null("DistrictCells")
	if not "--qa-full-detail" in OS.get_cmdline_user_args():check("production_cell_paging",cache!=null and cache.cells.size()==25)
	scene.hud.hide()
	await photo("01-street-player")
	var gate_events:Array=[]
	var support:Dictionary={}
	var gallery:Dictionary={}
	trace_enabled=true
	physics_frame.connect(sample_body)
	var ok:=await stage("out","street_shoulder_to_forecourt",street.slice(1))
	if ok:ok=await stage("out","three_steps_and_left_turn",public_apron)
	if ok:
		await photo("02-left-at-original-gate",venue.local_goal(0,2.4,1.40))
		ok=await stage("out","same_gate_to_inside_landing",into_gate)
	if ok:
		ok=check("crossed_original_sill_inward",venue.inside and venue.crossings.size()==1,venue.crossings)
		await photo("03-inside-the-gate",venue.court_goal(.35,13.,2.2))
	if ok:ok=await stage("out","onto_the_registered_main_field",to_court)
	if ok:
		support=physical_floor(actor.body.global_position)
		ok=check("feet_on_visible_field_mesh",support.get("owner","")==str(scene.get_path_to(field_mesh)),support)
		await photo("04-main-court-facing-school",venue.court_goal(.3,27.,4.0))
		await photo("05-same-field-looking-back-to-street",start+Vector3.UP*1.65)
	if ok:ok=await stage("out","court_to_teaching_gallery",to_wing)
	if ok:
		gallery=physical_floor(actor.body.global_position)
		ok=check("feet_on_visible_teaching_wing",gallery.get("owner","")==str(scene.get_path_to(wing_mesh)),gallery)
		await photo("06-gallery-toward-court-and-street",venue.court_goal(.4,5.,1.12))
	if ok:
		ok=await stage("back","gallery_back_across_same_court",reversed_path(to_wing).slice(1)+reversed_path(to_court))
	if ok:ok=await stage("back","enclosed_walk_back_to_original_gate",reversed_path(into_gate))
	if ok:ok=await stage("back","leave_gate_and_descend_forecourt",reversed_path(public_apron)+[street[-1]])
	if ok:
		ok=check("crossed_original_sill_outward",not venue.inside and venue.crossings.size()==2,venue.crossings)
		await photo("07-look-back-from-forecourt",venue.gate_pose.origin+Vector3.UP*1.25)
	if ok:ok=await stage("back","same_street_shoulder",reversed_path(street).slice(1))
	if ok:await photo("08-shoulder-return",Vector3(65,54.5,-224))
	trace_enabled=false
	physics_frame.disconnect(sample_body)
	var closure:=start.distance_to(actor.body.global_position)
	check("same_body_same_camera_return",ok and closure<.46 and actor.body.get_instance_id()==start_id and actor.camera.get_instance_id()==camera_id,closure)
	check("all_footsteps_after_gate_on_enclosed_land",outside_ticks==0,{"outside_ticks":outside_ticks,"max_outside_m":furthest_outside})
	var main_dist:=distance_by_leg.duplicate()
	var main_stages:=route_log.duplicate(true)
	gate_events=venue.crossings.duplicate(true)
	actor.end_route_test()
	var road_heads: Array=[]
	for q:Array in [[76.30,180.10],[78.80,180.90],[81.50,181.80],[84.50,182.90],[87.10,183.80]]:
		var pt:=public_floor(q,40.9)
		road_heads.append(pt)
		var cast:=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.20,pt+Vector3.UP*12.0,1,[actor.body.get_rid()])
		var contact=scene.get_world_3d().direct_space_state.intersect_ray(cast)
		check("road_open_above_"+str(q),contact.is_empty(),{} if contact.is_empty() else {"owner":str(contact.collider.get_parent().name),"enu":enu(contact.position)})
	await between("unbridged_public_carriageway",road_heads)
	var layout:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/layout.json"))
	for plot:Dictionary in layout.plots:
		if int(plot.plot_id) not in [41,42]:continue
		var front:float=-plot.depth/2.
		var door:float=plot.door_u
		await between("residence_%d"%int(plot.plot_id),[world(plot,door,front-.94,.072),world(plot,door,front+.70,.072),world(plot,door,front+1.57,.072)])
	var report:={"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"device":RenderingServer.get_video_adapter_name(),
		"main_distance_m":main_dist,"return_error_m":closure,"start_enu":enu(start),"between_leg_placements":0,"main_body_id":start_id,
		"field_node":str(scene.get_path_to(field_mesh)),"field_contact":support,"teaching_wing_node":str(scene.get_path_to(wing_mesh)),"gallery_contact":gallery,
		"main_stages":main_stages,"other_routes":extra_routes,"gate_crossings":gate_events,"outside_ticks":outside_ticks,
		"checks":checks,"samples":trace,"native_frames":shots}
	FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE).store_string(JSON.stringify(report," ")+"\n")
	quit(2 if ever_failed else 0)
