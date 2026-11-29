extends SceneTree
func _initialize()->void:call_deferred("survey")
func survey()->void:
	var scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for tick in 18:await physics_frame
	var space=scene.get_world_3d().direct_space_state
	var rows:Array=[]
	var trace_path := OS.get_environment("CQ_SCHOOL_TRACES")
	if trace_path.is_empty():
		trace_path = get_script().resource_path.get_base_dir().path_join("../evidence/final/school-crossing/original-foot-traces.json")
	var path:Array=JSON.parse_string(FileAccess.get_file_as_string(trace_path))
	var pts:Array=[]
	for rec in path:
		for row in rec.trace_enu:pts.append([rec.id,row])
	var across:=Vector2(-.19183,.98143)
	var along:=Vector2(.98143,.19183)
	var origin:=Vector2(85.299676,191.68452)
	for i in range(-24,17):
		for j in range(-14,15):
			var en=origin+along*i*.23+across*j*.20
			pts.append(["grid",[en.x,en.y,43.36-.24*i*.23+.08*j*.20]])
	for pair in pts:
		var pos=pair[1]
		var x:float=pos[0];var z:float=-pos[1];var level:float=pos[2]
		var ray=PhysicsRayQueryParameters3D.create(Vector3(x,level+2.3,z),Vector3(x,level-3.3,z),1)
		var owners:Array=[];var skip:Array[RID]=[]
		for k in 16:
			var hit=space.intersect_ray(ray)
			if hit.is_empty():break
			var body=hit.collider
			owners.append([str(scene.get_path_to(body)),hit.position.y,hit.normal.y])
			skip.append(hit.rid)
			ray.exclude=skip
		rows.append([pair[0],pos,owners])
	var out=OS.get_environment("CQ_QA_DIR")
	FileAccess.open(out.path_join("physical-surfaces.json"),FileAccess.WRITE).store_string(JSON.stringify(rows))
	print("SCHOOL_CROSSING_PROFILE ",rows.size())
	quit()
