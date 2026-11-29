extends "../east_road_seam/survey.gd"
## Same-layer first hits, public lane widths, and unmodified structures at the registered wall foot.
const NAMED := ["COL_Road_1189963547_0_asphalt","COL_EastSeam_Nanqu","COL_EastSeam_SplitterWall",
	"COL_EastSeam_Splitter","COL_EastSeam_ZhongxingSouth","COL_EastSeam_Kerb","COL_R23_PathFoundations",
	"COL_EastRoad_1256840008","COL_Residential734_Road"]
const BANKS := ["COL_Outer500_Surface_07_03","R22_Bank_Outer"]

func nearest(x: float, n: float, high: float, low: float) -> Array:
	var q := PhysicsRayQueryParameters3D.create(Vector3(x,high,-n),Vector3(x,low,-n),1)
	q.hit_back_faces=true
	var hit:=scene.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty(): return []
	return [str(hit.collider.get_parent().name),hit.position.y,hit.normal.x,hit.normal.y,hit.normal.z]

func fingerprint_mesh(node: MeshInstance3D) -> String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(var_to_bytes(node.global_transform))
	for s in node.mesh.get_surface_count():
		var a:=node.mesh.surface_get_arrays(s)
		for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT,Mesh.ARRAY_COLOR,
				Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:
			if a[slot]!=null:
				h.update(a[slot].to_byte_array())
	return h.finish().hex_encode()

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var report:={"sample_unit":"m ENU","dense":[],"guards":[],"upper":[],"mesh_identity":{},"banks":{}}
	var city:=scene.get_node("City")
	for name in NAMED + BANKS:
		var part:=city.find_child(name,true,false) as MeshInstance3D
		if part==null or part.mesh==null:continue
		if name in NAMED:
			report.mesh_identity[name]=fingerprint_mesh(part)
		else:
			var finish:=part.get_active_material(0) as ShaderMaterial
			var bank:={"digest":fingerprint_mesh(part),"surfaces":part.mesh.get_surface_count(),
				"solid_bodies":part.find_children("*","StaticBody3D",true,false).size(),"geometry":str(scene.get_path_to(part))}
			if finish and finish.shader: bank.shader=finish.shader.resource_path
			report.banks[name]=bank
	for i in range(85):
		for j in range(57):
			var x:=99.6+i*.025;var n:=-89.25+j*.025
			report.dense.append([x,n,nearest(x,n,9.70,8.6)])
	for i in range(21):
		for j in range(17):
			var x:=95.+i*.5;var n:=-93.+j*.5
			if x>=99.7 and x<=101.75 and n>=-89.45 and n<=-87.75:continue
			report.guards.append([x,n,nearest(x,n,12.0,6.0)])
	for i in range(-8,9):
		var at:=Vector2(78.643234,-100.+i*.125)
		report.upper.append([at.x,at.y,layers_at(at)])
	FileAccess.open(output.path_join("wall-contact.json"),FileAccess.WRITE).store_string(JSON.stringify(report))
	print("WALL_FOOT_CONTACT ",report.dense.size()," protected ",report.guards.size()," upper ",report.upper.size())
	quit(0)
