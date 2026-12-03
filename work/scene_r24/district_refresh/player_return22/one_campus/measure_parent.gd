extends SceneTree
## Record the assembled, full-detail parent mesh owners. Vertex coordinates are world XYZ in metres.
func _initialize() -> void:
	call_deferred("measure")

func xyz(v:Vector3)->Array: return [v.x,v.y,v.z]

func measure() -> void:
	RenderingServer.render_loop_enabled=false
	var scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	for tick in 1500:
		await physics_frame
		if scene.gameplay:break
	if not scene.gameplay:quit(2);return
	for i in 20: await physics_frame
	var dest:=OS.get_environment("CQ_QA_DIR")
	var file:=FileAccess.open(dest.path_join("geometry.bin"),FileAccess.WRITE)
	var inventory: Array=[]
	var area:=AABB(Vector3(38,24,-226),Vector3(63,65,72))
	for obj: MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
		if not obj.mesh or not obj.is_visible_in_tree():continue
		var box:=obj.global_transform*obj.get_aabb()
		if not box.intersects(area):continue
		var path:=str(scene.get_path_to(obj))
		var row:={"path":path,"lo":xyz(box.position),"hi":xyz(box.end),"origin":xyz(obj.global_position),"resource":obj.mesh.resource_path,"surfaces":[],"physics":obj.find_children("*","StaticBody3D",true,false).size()}
		inventory.append(row)
		if obj.skin or not obj.mesh is ArrayMesh or path.to_lower().contains("localcityframe"):continue
		var n:=path.to_lower().replace("street", "road")
		for j in obj.mesh.get_surface_count():
			var mat:=obj.get_active_material(j)
			var name:="" if not mat else mat.resource_name
			var count:int=obj.mesh.surface_get_array_len(j)
			var spec:={"mat":name,"vertices":count}
			row.surfaces.append(spec)
			if ["leaf","leaves","trunk","branch","tree","plant","hedge","foliage","shrub","npc","character","_person","pedestrian","worker","crowd","vehicle","household","curtain","prop_","clothes"].any(func(tag):return n.contains(tag)) or count>550000:continue
			var a:=obj.mesh.surface_get_arrays(j)
			var v:PackedVector3Array=obj.global_transform*(a[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
			spec["offset"]=file.get_position()
			spec["tri_indices"]=idx.size()
			file.store_buffer(v.to_byte_array())
			file.store_buffer(idx.to_byte_array())
	file.close()
	var jfile:=FileAccess.open(dest.path_join("owners.json"),FileAccess.WRITE)
	jfile.store_string(JSON.stringify(inventory))
	jfile.close()
	print("CQ_MEASURED ",inventory.size())
	quit()
