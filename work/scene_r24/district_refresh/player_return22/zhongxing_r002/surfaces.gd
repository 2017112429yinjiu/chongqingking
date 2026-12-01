extends "../../riverside/survey.gd"
## Export the actual collision triangles used under the registered street and frontage.
func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):
		await physics_frame
	await frames(18)
	var surfaces := {}
	for shape: CollisionShape3D in scene.find_children("*","CollisionShape3D",true,false):
		if not shape.shape is ConcavePolygonShape3D:
			continue
		var logical := String(shape.get_parent().get_parent().name)
		if not (logical.begins_with("COL_Outer500_Surface_") or logical.begins_with("COL_Zhongxing10_") or logical.begins_with("COL_Fenghuangtai11_Road") or "17603469" in logical or "176034707" in logical):
			continue
		var bound := (shape.get_parent().get_parent() as MeshInstance3D)
		if bound != null and bound.mesh != null:
			var box := bound.global_transform*bound.get_aabb()
			if not box.intersects(AABB(Vector3(207,-30,-216),Vector3(46,160,78))):
				continue
		var faces: PackedVector3Array=shape.shape.get_faces()
		var kept := []
		for k in range(0,faces.size(),3):
			var a := shape.global_transform*faces[k]
			var b := shape.global_transform*faces[k+1]
			var c := shape.global_transform*faces[k+2]
			if maxf(a.x,maxf(b.x,c.x))<208 or minf(a.x,minf(b.x,c.x))>253 or maxf(a.z,maxf(b.z,c.z)) < -216 or minf(a.z,minf(b.z,c.z)) > -138:
				continue
			kept.append([[a.x,-a.z,a.y],[b.x,-b.z,b.y],[c.x,-c.z,c.y]])
		if not kept.is_empty():surfaces[logical]=kept
	var n := []
	for key: String in surfaces:n.append([key,surfaces[key].size()])
	FileAccess.open(output.path_join("surface-triangles.json"),FileAccess.WRITE).store_string(JSON.stringify(surfaces))
	FileAccess.open(output.path_join("counts.json"),FileAccess.WRITE).store_string(JSON.stringify(n," "))
	quit(0 if surfaces.has("COL_Outer500_Surface_09_08") else 2)
