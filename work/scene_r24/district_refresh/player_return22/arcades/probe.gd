extends "../../continuous_site_walk.gd"

var tri_by_id:Dictionary={}
func world_point(p:Array)->Vector3:return Vector3(p[0],p[2],-p[1])
func rendered_hits(from:Vector3,to:Vector3)->Array:
	var near:Array=[]
	for node:MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
		if not node.mesh or not node.is_visible_in_tree():continue
		var inv:=node.global_transform.affine_inverse()
		var a:=inv*from
		var b:=inv*to
		if not node.get_aabb().intersects_segment(a,b):continue
		var id:=node.mesh.get_instance_id()
		if not tri_by_id.has(id):tri_by_id[id]=node.mesh.generate_triangle_mesh()
		var tri:TriangleMesh=tri_by_id[id]
		if not tri:continue
		var h:=tri.intersect_segment(a,b)
		if h.is_empty():continue
		var p:Vector3=node.global_transform*Vector3(h.position)
		near.append({"mesh":String(node.name),"metres":from.distance_to(p),"enu":enu(p)})
	near.sort_custom(func(a:Dictionary,b:Dictionary)->bool:return a.metres<b.metres)
	return near.slice(0,8)
func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(18)
	var file:="res://../../scene_r24/district_refresh/player_return22/registration/arcade-21.json"
	var eye:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(file)).views[0]
	var rows:Array=[]
	for bay in eye.headers.size():
		var a:=world_point(eye.headers[bay][0]);var b:=world_point(eye.headers[bay][1])
		for f:float in [.20,.52,.81]:
			var p:=a.lerp(b,f)-Vector3.UP*1.15
			var origin:=world_point(eye.eye_enu)
			rows.append({"bay":bay,"width_fraction":f,"first_visible_meshes":rendered_hits(origin,origin+(p-origin)*1.45)})
	var materials:Array=[]
	for sub:MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
		if not sub.is_visible_in_tree() or not sub.mesh or not "PlayerReturnArcades" in str(sub.get_path()):continue
		for index in sub.mesh.get_surface_count():
			var mat:=sub.get_active_material(index) as BaseMaterial3D
			if not mat or not "coated architectural glass" in mat.resource_name:continue
			var arrays:=sub.mesh.surface_get_arrays(index)
			var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
			materials.append({"mesh":str(sub.name),"material":mat.resource_name,"uv_vertices":uv.size(),
				"albedo":mat.albedo_texture.resource_path if mat.albedo_texture else "",
				"normal":mat.normal_texture.resource_path if mat.normal_texture else "",
				"roughness":mat.roughness_texture.resource_path if mat.roughness_texture else ""})
	FileAccess.open(output.path_join("live-glass-materials.json"),FileAccess.WRITE).store_string(JSON.stringify(materials,"  "))
	FileAccess.open(output.path_join("door-rays.json"),FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))
	quit(0)
