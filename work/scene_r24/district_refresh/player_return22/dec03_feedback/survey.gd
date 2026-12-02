extends "../../continuous_site_walk.gd"
## The parent meshes, new contacts and walking pairs are measured in the normal first_shift world.
var actor
var cache
var outcomes:Array=[]
var contacts:Array=[]
var cell_states:Array=[]
var material_samples:Dictionary={}

func p(q:Array)->Vector3:return Vector3(q[0],q[2] if q.size()>2 else 0.0,-q[1])
func ray(a:Vector3,b:Vector3)->Dictionary:
	var query:=PhysicsRayQueryParameters3D.create(a,b,1)
	query.hit_back_faces=true
	var hit:=scene.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():return {}
	return {"owner":str(hit.collider.get_parent().name),"enu":enu(hit.position),"m":a.distance_to(hit.position)}
func verify_hit(id:String,a:Vector3,b:Vector3,wanted:String)->Dictionary:
	var hit:=ray(a,b)
	check(id,str(hit.get("owner",""))==wanted,hit)
	contacts.append({"id":id,"expected":wanted,"from":enu(a),"to":enu(b),"first":hit})
	return hit

func route(id:String,stations:Array) -> void:
	# One placement per independent address, with the original controller left on the same floor between legs.
	var goals:Array=[]
	for q:Array in stations:goals.append(p(q))
	actor.begin_route_test(goals[0]+Vector3.UP*.045,goals[1])
	await frames(24)
	var start:Vector3=actor.body.global_position
	var same:int=actor.body.get_instance_id()
	var legs:Array=[]
	for direction in ["out","back"]:
		if direction=="back":goals.reverse()
		var earlier:Vector3=actor.body.global_position
		var length:=0.0
		var reached:=0
		var longest:=0.0
		var floor_lost:=0
		var max_floor_lost:=0
		var stalled:Array=[]
		var trace:Array=[enu(earlier)]
		actor.automation_driving=true
		actor.automation_axis=Vector2(0,-1)
		for goal:Vector3 in goals.slice(1):
			var touched:=false
			for k in 440:
				actor.aim_route_test(goal)
				await physics_frame
				var current:Vector3=actor.body.global_position
				length+=Vector2(current.x-earlier.x,current.z-earlier.z).length()
				longest=maxf(longest,current.distance_to(earlier))
				floor_lost=0 if actor.body.is_on_floor() else floor_lost+1
				max_floor_lost=maxi(max_floor_lost,floor_lost)
				earlier=current
				if k%15==0:trace.append(enu(current))
				if Vector2(current.x-goal.x,current.z-goal.z).length()<.18:
					reached+=1
					touched=true
					break
			if not touched:
				for i in actor.body.get_slide_collision_count():
					var hit:KinematicCollision3D=actor.body.get_slide_collision(i)
					stalled.append([str(hit.get_collider().get_parent().name),enu(hit.get_position())])
				break
		actor.automation_axis=Vector2.ZERO
		await frames(8)
		trace.append(enu(actor.body.global_position))
		var ok:bool=reached==goals.size()-1 and longest<.52 and actor.body.is_on_floor()
		var result:={"direction":direction,"metres":length,"reached":reached,"goals":goals.size()-1,"max_3d_step":longest,"max_off_floor_frames":max_floor_lost,"stalls":stalled,"trace_enu":trace,"pass":ok}
		legs.append(result)
		check(id+"_"+direction,ok,{"metres":length,"goals":reached,"stalls":stalled})
		if not ok:break
	actor.end_route_test()
	var gap:=start.distance_to(actor.body.global_position)
	check(id+"_closure",legs.size()==2 and legs[1]["pass"] and gap<.47 and actor.body.get_instance_id()==same,gap)
	outcomes.append({"id":id,"start_placements":1,"between_leg_placements":0,"closure_m":gap,"legs":legs})

func sample_cells() -> void:
	var camera:=Camera3D.new()
	scene.add_child(camera)
	camera.make_current()
	for en:Array in [[-61,181,48],[-40,144,42],[-8,78,40],[110,-117,35],[-62,181,49]]:
		camera.global_position=p(en)
		camera.look_at(p([-58,165,49]))
		cache.request_focus(camera)
		var state:Dictionary={}
		for i in 2400:
			await process_frame
			state=cache.snapshot()
			if state.high.size()==5 and state.wanted.all(func(id):return id in state.high) and state.pending.is_empty():break
		var row={"eye_enu":en,"near":state.high,"wanted":state.wanted,"errors":state.errors}
		cell_states.append(row)
		check("loaded_"+str(en),state.high.size()==5 and state.errors.is_empty(),row)
		if en[0]==-61:
			for mesh:MeshInstance3D in scene.get_node("City/OuterDistrict500/Dec03MatiHousingAndEdges").find_children("*","MeshInstance3D",true,false):
				if not mesh.mesh:continue
				for slot in mesh.mesh.get_surface_count():
					var mat:=mesh.get_active_material(slot) as BaseMaterial3D
					if not mat:continue
					var uv:PackedVector2Array=mesh.mesh.surface_get_arrays(slot)[Mesh.ARRAY_TEX_UV]
					material_samples[str(mat.resource_name)]={"mesh":str(mesh.name),"albedo":mat.albedo_texture!=null,"normal":mat.normal_enabled and mat.normal_texture!=null,"roughness":mat.roughness_texture!=null,"uvs":uv.size()}
	var valid:=material_samples.size()>=6
	for finish:Dictionary in material_samples.values():
		valid=valid and finish.albedo and finish.normal and finish.roughness and finish.uvs>0
	check("live_materials",valid,material_samples)
	actor.camera.make_current()
	camera.queue_free()

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	RenderingServer.render_loop_enabled=false
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	for k in 1500:
		await physics_frame
		if scene.gameplay:break
	if not scene.gameplay:quit(2);return
	await frames(24)
	actor=scene.explorer
	cache=scene.get_node_or_null("DistrictCells")
	if not check("25_cells",cache!=null and cache.cells.size()==25):quit(2);return
	var model:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/dec03-streets.json"))
	var sections:Dictionary=model.sections
	var district:Node=scene.get_node("City/OuterDistrict500")
	for i in range(8):
		var tree:Node3D=district.find_child("R066_CourtyardTree_%02d"%i,true,false)
		var pos:=tree.global_position+Vector3(.04,0,0)
		var hit:=verify_hit("root_%02d"%i,pos+Vector3.UP*.39,pos-Vector3.UP*.62,"COL_Dec03_MatiRootBeds")
		if hit.has("enu"):check("root_contact_%02d"%i,absf(hit.enu[2]-pos.y)<.19,hit.enu[2]-pos.y)
	for row:Dictionary in sections.closed_residential_shells:
		var id:int=row.id
		var owner:="COL_Dec03_MatiHousing%02d"%id
		var surface:=p(row.rear_mid_enu)
		var out:=Vector3(float(row.get("side",1)),0,0)
		if id==6:out=Vector3(-.316,0,.949)
		verify_hit("rear_%02d"%id,surface+out*1.10,surface-out*.8,owner)
		var roof:=surface-out*.80
		roof.y=float(row.roof)
		verify_hit("roof_%02d"%id,roof+Vector3.UP*.85,roof-Vector3.UP*.6,owner)
	var registered:=district.find_child("R066_CourtyardFenceAndBrick",true,false)
	check("one_35_street_rail",registered!=null and not district.find_child("Mati35_LaneFenceIron",true,false) and not district.find_child("Review35_FineBlackRails",true,false))
	var landing:=p(sections.corner34.top_enu)
	verify_hit("landing34_support",landing+Vector3.UP*.50,landing-Vector3.UP*.80,"COL_Dec03_Mati34SupportedLanding")
	var toe:=p(sections.west_lane30.new_threshold_enu)
	verify_hit("returned_jamb_threshold",toe+Vector3.UP*.70,toe-Vector3.UP*.4,"COL_Dec03_West30JoinedLaneWalls")
	await sample_cells()
	var file:String=get_script().resource_path.get_base_dir().path_join("walks.json")
	var walks_registered:Array=JSON.parse_string(FileAccess.get_file_as_string(file))
	for line:Dictionary in walks_registered:await route(line.id,line.stations)
	var report:={"scene":scene.scene_file_path,"godot":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),"device":RenderingServer.get_video_adapter_name(),"contacts":contacts,"cell_changes":cell_states,"material_samples":material_samples,"routes":outcomes,"tests":checks}
	FileAccess.open(output.path_join("contacts-and-walks.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	quit(2 if ever_failed else 0)
