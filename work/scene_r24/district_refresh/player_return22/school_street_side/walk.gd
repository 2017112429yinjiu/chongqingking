extends "../school_court/walk.gd"
## One real player leaves the public street, turns through the same gate and reaches the street-visible court.
var extra_routes: Array=[]
var clearances: Array=[]

func wp(q: Array) -> Vector3:
	return Vector3(q[0],q[2],-q[1])

func subdivide_path(stops: Array) -> Array:
	var result: Array=[stops[0]]
	for i in range(1,stops.size()):
		var a:Vector3=stops[i-1]
		var b:Vector3=stops[i]
		var count:=maxi(1,ceili(a.distance_to(b)/3.4))
		for j in range(1,count+1):result.append(a.lerp(b,float(j)/count))
	return result

func between(id: String,points: Array) -> void:
	actor.begin_route_test(points[0],points[1])
	await frames(26)
	var actual:Vector3=actor.body.global_position
	var who:int=actor.body.get_instance_id()
	var out=await walk_section("out",id+"_out",points.slice(1))
	var back:=false
	if out:
		var reversed:Array=points.duplicate()
		reversed.reverse()
		back=await walk_section("back",id+"_back",reversed.slice(1))
	var gap:=actual.distance_to(actor.body.global_position)
	extra_routes.append({"id":id,"out":out,"back":back,"return_error_m":gap,"body":who})
	check(id+"_both",out and back and gap<.48 and who==actor.body.get_instance_id(),gap)
	actor.end_route_test()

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
	await frames(26)
	actor=scene.explorer
	venue=scene.get_node("SchoolCourt")
	var here: String=get_script().resource_path.get_base_dir()
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(here.path_join("site.json")))
	var blueprint:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/layout.json"))
	var body:int=actor.body.get_instance_id()
	var start:Vector3=actor.body.global_position
	var close_only:bool="--from-street-side" in OS.get_cmdline_user_args()
	var forward:Array=[]
	if close_only:
		for q:Array in plan.street_entry:forward.append(wp(q))
		forward += [wp([73.16,171.48,39.85]),wp([75.23,170.95,39.85])]
	else:
		forward=[plaza(1.52,-.62),plaza(1.52,.34),plaza(1.52,.80),plaza(1.52,1.40),plaza(.64,2.08),plaza(-.76,2.91),
			venue.local_goal(0,-1.08),venue.local_goal(0,.64),venue.link[1]]
		forward += venue.link.slice(2)
		forward += [wp([63.74,205.46,49.45]),wp([65.60,204.52,49.436])]
		for section:Dictionary in plan.sports_link.sections:forward.append(wp(section.b))
		forward += [wp([86.40,170.02,39.84]),wp([81.35,170.04,39.84]),wp([75.23,170.95,39.84])]
	var route:=subdivide_path([start]+forward)
	var got:=await walk_section("out","street_visible_court",route.slice(1))
	if got:
		if not close_only:check("entered_left_gate",venue.inside and venue.crossings.size()==1)
		await photo("on_lower_court",wp([73.70,171.74,42.87]))
		route.reverse()
		got=await walk_section("back","same_player_back_to_street",route.slice(1))
		if not close_only:check("left_same_gate",not venue.inside and venue.crossings.size()==2)
	var gap:=start.distance_to(actor.body.global_position)
	check("same_body_return",got and body==actor.body.get_instance_id() and gap<.45,gap)
	if close_only:
		for stage: Dictionary in route_log:
			check(stage.leg+"_street_apron_contacts",stage.max_unfloored_ticks==0 and stage.max_local_step_m<.16,
					{"airborne_ticks":stage.max_unfloored_ticks,"max_step_m":stage.max_local_step_m})
	if not close_only:
		for stage: Dictionary in route_log:
			check(stage.leg+"_gate_and_landing_contacts",stage.max_unfloored_ticks==0 and stage.max_local_step_m<.30,
					{"airborne_ticks":stage.max_unfloored_ticks,"max_step_m":stage.max_local_step_m})
	var main_distance:=distance_by_leg.duplicate()
	var main_crossings:Array=venue.crossings.duplicate(true)
	actor.end_route_test()
	if not close_only:
		for plot:Dictionary in blueprint.plots:
			if int(plot.plot_id) not in [41,42]:continue
			var front:float=-plot.depth/2.
			var door:float=plot.door_u
			await between("residence_%d"%int(plot.plot_id),[world(plot,door,front-.94,.072),world(plot,door,front+.70,.072),world(plot,door,front+1.57,.072)])
		var under:Array=[]
		for q:Array in [[76.3,180.1],[78.8,180.9],[81.5,181.8],[84.5,182.9],[87.1,183.8]]:
			under.append(public_floor(q,40.9))
		await between("street_under_gallery",under)
		for q:Array in plan.sports_link.check_clearance:
			var road:=public_floor(q,40.0)
			var ray:=PhysicsRayQueryParameters3D.create(road+Vector3.UP*.22,road+Vector3.UP*12,1)
			ray.hit_back_faces=true
			var hit=scene.get_world_3d().direct_space_state.intersect_ray(ray)
			var path_owner:="" if hit.is_empty() else str(hit.collider.get_parent().name)
			var first_clearance:float=0. if hit.is_empty() else hit.position.y-road.y+.045
			var underside_ground:float=road.y-.045
			var layer:="street"
			if path_owner=="COL_Dec03_SchoolLinkFlags":
				# This abutment crosses the existing raised school path above the terrain.
				var top_query:=PhysicsRayQueryParameters3D.create(road+Vector3.UP*3.0,road,1)
				var top_hit:=scene.get_world_3d().direct_space_state.intersect_ray(top_query)
				if not top_hit.is_empty() and str(top_hit.collider.get_parent().name)==path_owner:
					layer="school_path"
					road=top_hit.position+Vector3.UP*.045
					ray.from=road+Vector3.UP*.22
					ray.to=road+Vector3.UP*12
					hit=scene.get_world_3d().direct_space_state.intersect_ray(ray)
			var h:float=0. if hit.is_empty() else hit.position.y-road.y+.045
			var owner:="" if hit.is_empty() else str(hit.collider.get_parent().name)
			clearances.append({"en":q,"layer":layer,"surface_m":road.y-.045,"clearance_m":h,"owner":owner,
					"from_lower_ground":{"surface_m":underside_ground,"overhead":path_owner,"clearance_m":first_clearance}})
			check(layer+"_headroom_%s"%str(q),h>=4.40 and owner=="COL_LowerYardGalleryWalk",h)
	var record:={"scene":scene.scene_file_path,"godot":Engine.get_version_info().string,"from_street_side":close_only,
		"start_enu":enu(start),"end_body_same":body==actor.body.get_instance_id(),"between_leg_placements":0,
		"main_distance_m":main_distance,"closure_m":gap,"gate_crossings":main_crossings,"stages":route_log,
		"other_routes":extra_routes,"vehicle_clearances":clearances,"checks":checks,"samples":samples}
	FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE).store_string(JSON.stringify(record," ")+"\n")
	quit(2 if ever_failed else 0)
