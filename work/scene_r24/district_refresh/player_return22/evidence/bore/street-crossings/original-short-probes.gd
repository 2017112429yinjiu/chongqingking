extends SceneTree
# These three points newly miss the original short ray after the mapped road tunnel was fitted.
func _initialize() -> void:
	call_deferred("measure")

func measure() -> void:
	var scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for tick in 24:await physics_frame
	var space:PhysicsDirectSpaceState3D=scene.get_world_3d().direct_space_state
	var result:Array=[]
	for loc:Array in [[-42.033,99.266,5.3468],[-43.,95.,5.694],[-41.,95.,6.326]]:
		for off:Vector2 in [Vector2.ZERO,Vector2(.12,0),Vector2(-.12,0),Vector2(0,.12),Vector2(0,-.12)]:
			var x:float=loc[0]+off.x
			var z:float=loc[1]+off.y
			var h:float=loc[2]
			var row={"east_north":[x,-z],"original_elevation_m":h,"offset_m":[off.x,off.y],"heights":[]}
			for pair:Array in [["original_short",h+.38,h-1.65],["north_recheck",h+2.,h-1.65]]:
				var narrow=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,pair[1],z),Vector3(x,pair[2],z),1))
				row[pair[0]]={} if narrow.is_empty() else {"owner":str(scene.get_path_to(narrow.collider)),"height_m":narrow.position.y}
			var ray=PhysicsRayQueryParameters3D.create(Vector3(x,90,z),Vector3(x,-35,z),1)
			var skip:Array[RID]=[]
			for index in 30:
				var hit:=space.intersect_ray(ray)
				if hit.is_empty():break
				row.heights.append({"owner":str(scene.get_path_to(hit.collider)),"height_m":hit.position.y,
					 "normal_y":hit.normal.y})
				skip.append(hit.rid)
				ray.exclude=skip
			result.append(row)
	var out:=OS.get_environment("CQ_QA_DIR")
	FileAccess.open(out.path_join("changed-old-probes.json"),FileAccess.WRITE).store_string(JSON.stringify({"source":"district_age/audit.gd and district_patrol/entry_corner/north.gd","points":result},"  "))
	quit()
