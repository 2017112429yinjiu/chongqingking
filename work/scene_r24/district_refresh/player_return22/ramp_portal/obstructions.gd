extends "../../riverside/survey.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(16)
	var result:Dictionary={}
	var db:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-bore-route.json"))
	var rows:Array=db.centreline_enu
	var space:PhysicsDirectSpaceState3D=scene.get_world_3d().direct_space_state
	for group:Array in [["west",false,-66.72,-166.24],["east",true,-89.18,-39.14]]:
		var tests:Array=[]
		for along in range(-24,34):
			var n:float=group[2]+float(along)*.10
			var nearest:=INF
			var grade:=0.
			for q:Array in rows:
				var gap:=Vector2(q[0]-group[3],q[1]-n).length()
				if gap<nearest:nearest=gap; grade=q[2]
			for offset:float in [-.50,0.,.50]:
				var e:float=group[3]+offset
				var col:=column([e,n])
				var lanes:=col.filter(func(h):return h[0]=="COL_Player16_TunnelCarriageway")
				if not lanes.is_empty():grade=lanes[0][1]
				var from:=Vector3(e,grade+.30,-n)
				var near:Dictionary={}
				for h:float in [.15,.55,1.,1.5,1.95]:
					var origin:=Vector3(e,grade+h,-n)
					var ray:=PhysicsRayQueryParameters3D.create(origin,origin+Vector3(0,0,1.50 if group[1] else -1.50),1)
					ray.hit_back_faces=true
					var hit:=space.intersect_ray(ray)
					if not hit.is_empty():near[str(h)]=[str(hit.collider.get_parent().name),str(hit.position),str(hit.normal)]
				if not near.is_empty():tests.append({"en":[e,n],"deck":grade,"ahead":near,"column":col})
		result[group[0]]=tests
	FileAccess.open(output.path_join("first-obstructions.json"),FileAccess.WRITE).store_string(JSON.stringify(result,"  "))
	quit(0)
