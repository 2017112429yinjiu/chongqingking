extends SceneTree
## Bake from the fully assembled first_shift, after parcel retirement and material installation.
## The hidden staging directory is moved outside res:// before the runtime pack test.
const Bundle := preload("res://scripts/district_cell_asset.gd")
const CACHE := "res://.cq_district_cells/"
var catalog := {}
var cells: Array = []
var pack_paths: Array[String] = []
var pinned := {}
var total_instances := 0

func _initialize() -> void:
	call_deferred("bake")

func store_asset(resource: Resource,path: String) -> void:
	var err := ResourceSaver.save(resource,path,ResourceSaver.FLAG_COMPRESS | ResourceSaver.FLAG_CHANGE_PATH)
	assert(err == OK,path)
	pack_paths.append(path)

func cell_id(point: Vector3) -> int:
	var x := floori((point.x+250.)/100.)
	var z := floori((-point.z+250.)/100.)
	return z*5+x if x>=0 and z>=0 and x<5 and z<5 else -1

func eligible(part: MeshInstance3D,path: String,box: AABB) -> String:
	if not part.is_visible_in_tree() or not part.mesh is ArrayMesh or part.skin != null:
		return "inactive_or_skinned"
	if path.contains("@") or part.get_script()!=null or part.mesh.get_blend_shape_count()>0:
		return "runtime_owned"
	if maxf(box.size.x,box.size.z)>94. or cell_id(box.get_center())==-1:
		return "continuous_or_beyond_district"
	if path.begins_with("City/OuterDistrict500/"):
		for tag in ["worker","npc","resident","handoff","pedestrian","animation","character","vehicle","receipt"]:
			if path.to_lower().contains(tag):return "gameplay"
		return ""
	# Central original model uses these stable, static meshes for masonry and trees.
	if path.get_slice_count("/")==2 and (path.begins_with("City/B_") or path.begins_with("City/Planted_tree_")):
		return "" if cell_id(box.get_center())==12 else "core_outside_central_cell"
	return "other_scene"

func prepare(mesh: ArrayMesh) -> Dictionary:
	var rid := mesh.get_instance_id()
	if catalog.has(rid):return catalog[rid]
	var handle:=catalog.size()
	var path:=CACHE+"g%d.res"%handle
	var imp:=ImporterMesh.from_mesh(mesh)
	var high:=mesh.duplicate(false) as ArrayMesh
	# The imported resource uses position-only vertices for eligible depth/shadow passes.
	# Keep it independent of the imported GLB scene in the portable archive.
	if mesh.shadow_mesh:
		high.shadow_mesh = mesh.shadow_mesh.duplicate(false) as ArrayMesh
	var approximate_bytes:=0
	for s in high.get_surface_count():
		high.surface_set_material(s,null)
		approximate_bytes+=high.surface_get_array_len(s)*48+high.surface_get_array_index_len(s)*4
	# Source LODs are retained for the near mesh. The distant assembly samples their actual surfaces.
	var needs_lod:=false
	for s in imp.get_surface_count():
		if imp.get_surface_lod_count(s)==0 and high.surface_get_array_index_len(s)>360:
			needs_lod=true
	if needs_lod:imp.generate_lods(55.,45.,[])
	store_asset(high,path)
	# Give the shared mesh its external path before the cell resources are saved.
	high.take_over_path(path)
	var lows: Array=[]
	for s in imp.get_surface_count():
		if imp.get_surface_primitive_type(s)!=Mesh.PRIMITIVE_TRIANGLES:
			lows.append({})
			continue
		var arrays:=imp.get_surface_arrays(s)
		var positions: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var tc: PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
		var normals: PackedVector3Array=arrays[Mesh.ARRAY_NORMAL] if arrays[Mesh.ARRAY_NORMAL]!=null else PackedVector3Array()
		var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
		var colors: PackedColorArray=arrays[Mesh.ARRAY_COLOR] if arrays[Mesh.ARRAY_COLOR]!=null else PackedColorArray()
		var levels:=imp.get_surface_lod_count(s)
		if levels:
			var best:=indices.size() if indices.size() else positions.size()
			for k in levels:
				var reduced:=imp.get_surface_lod_indices(s,k)
				if reduced.size()>0 and reduced.size()<best:
					best=reduced.size()
					indices=reduced
		if indices.is_empty():
			indices.resize(positions.size())
			for k in positions.size():indices[k]=k
		lows.append({"v":positions,"n":normals,"uv":tc,"c":colors,"i":indices})
	var info:={"resource":high,"far":lows,"id":handle,"bytes":approximate_bytes}
	catalog[rid]=info
	return info

func append_far(cell: Dictionary, part: MeshInstance3D, path: String, source: Dictionary) -> void:
	var transform:=part.global_transform
	var normal_basis:=transform.basis.inverse().transposed()
	for s in source.far.size():
		var view: Dictionary=source.far[s]
		if view.is_empty():continue
		var mat:=part.get_active_material(s)
		var key:=mat.get_instance_id() if mat else -1
		if not cell.batches.has(key):
			var st:=SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			cell.batches[key]=st
			var depth := SurfaceTool.new()
			depth.begin(Mesh.PRIMITIVE_TRIANGLES)
			cell.depth_batches[key]=depth
			cell.slots[key]=[path,s]
		var builder: SurfaceTool=cell.batches[key]
		var depth_builder: SurfaceTool=cell.depth_batches[key]
		for idx: int in view.i:
			var normal: Vector3=normal_basis*view.n[idx] if view.n.size() else Vector3.UP
			builder.set_normal(normal.normalized())
			builder.set_uv(view.uv[idx] if view.uv.size() else Vector2.ZERO)
			builder.set_color(view.c[idx] if view.c.size() else Color.WHITE)
			var world_position: Vector3=transform*view.v[idx]
			builder.add_vertex(world_position)
			depth_builder.add_vertex(world_position)
		cell.far_triangles+=view.i.size()/3

func bake() -> void:
	var output:=OS.get_environment("CQ_QA_DIR")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(CACHE))
	var scene:=load("res://first_shift.tscn").instantiate() as Node3D
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for i in 12:await physics_frame
	for i in 25:
		cells.append({"instances":[],"bundle":Bundle.new(),"local_ids":{},"slots":{},"batches":{},"depth_batches":{},
			"far_triangles":0,"bytes":0,"rects":[]})
	for part: MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
		var path:=str(scene.get_path_to(part))
		if not part.mesh:continue
		var box:=part.global_transform*part.get_aabb()
		var reason:=eligible(part,path,box)
		if reason!="":
			pinned[reason]=int(pinned.get(reason,0))+1
			continue
		var cell: Dictionary=cells[cell_id(box.get_center())]
		var source:=prepare(part.mesh)
		if not cell.local_ids.has(source.id):
			cell.local_ids[source.id]=cell.bundle.meshes.size()
			cell.bundle.meshes.append(source.resource)
			cell.bytes+=source.bytes
		cell.instances.append([path,cell.local_ids[source.id]])
		cell.rects.append([box.position.x,-box.end.z,box.end.x,-box.position.z])
		if box.size.length()>=2.5:append_far(cell,part,path,source)
		total_instances+=1
		if total_instances%100==0:print("CELL_BAKE_INSTANCES ",total_instances)
	var manifest:={"version":1,"cell_m":100,"southwest_en":[-250,-250],"cells":[],
		"static_instances":total_instances,"unique_near_meshes":catalog.size(),"always_native":pinned}
	for id in 25:
		var cell: Dictionary=cells[id]
		var low:=ArrayMesh.new()
		var shadow:=ArrayMesh.new()
		var slots: Array=[]
		for key in cell.batches:
			var builder: SurfaceTool=cell.batches[key]
			builder.index()
			builder.commit(low)
			var depth: SurfaceTool=cell.depth_batches[key]
			depth.index()
			depth.commit(shadow)
			slots.append(cell.slots[key])
		assert(not cell.instances.is_empty(),"Cell %d has no geometry"%id)
		if low.get_surface_count()>0:
			low.shadow_mesh=shadow
			store_asset(low,CACHE+"far%d.res"%id)
		store_asset(cell.bundle,CACHE+"near%d.res"%id)
		manifest.cells.append({"id":id,"instances":cell.instances,"geometry_bytes":cell.bytes,
			"footprints":cell.rects,"far_slots":slots,"far_triangles":cell.far_triangles})
	var manifest_path:=CACHE+"manifest.json"
	FileAccess.open(manifest_path,FileAccess.WRITE).store_string(JSON.stringify(manifest))
	pack_paths.append(manifest_path)
	# When requested, still bake every resource and only pack members whose bytes differ.
	var filename := "district-cells.zip"
	for arg in OS.get_cmdline_user_args():
		if not arg.begins_with("--qa-delta-hashes="):
			continue
		var digests: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arg.trim_prefix("--qa-delta-hashes=")))
		var changes: Array[String] = []
		for path: String in pack_paths:
			var name := path.trim_prefix("res://")
			if digests.get(name, "") != FileAccess.get_sha256(path):
				changes.append(path)
			digests.erase(name)
		if not digests.is_empty():
			push_error("Cell bake removed parent resources")
			quit(2)
			return
		pack_paths = changes
		filename = "district-cells-delta.zip"
	var zip:=ZIPPacker.new()
	var code:=zip.open(output.path_join(filename))
	assert(code==OK)
	for path in pack_paths:
		assert(zip.start_file(path.trim_prefix("res://"))==OK,path)
		assert(zip.write_file(FileAccess.get_file_as_bytes(path))==OK,path)
		assert(zip.close_file()==OK)
	assert(zip.close()==OK)
	FileAccess.open(output.path_join("bake.json"),FileAccess.WRITE).store_string(JSON.stringify(manifest))
	print("CELL_BAKE_DONE ",total_instances," ",catalog.size()," ",pack_paths.size())
	quit()
