extends SceneTree
## Audit dedicated depth geometry in the shipped resources, including every distant triangle corner.
const Cells = preload("res://scripts/district_cells.gd")
var shapes := {}
var near_count := 0
var near_depth := 0
var far_count := 0
var far_depth := 0
var original_vertices := 0
var depth_vertices := 0
var checked_corners := 0
var worst_corner_m := 0.0
var failures: Array = []
var cells: Array = []

func _initialize() -> void:
	call_deferred("audit")

func check_distant(id: int, low: ArrayMesh) -> void:
	far_count+=1
	var shadow:=low.shadow_mesh
	if not shadow:return
	far_depth+=1
	if low.get_surface_count()!=shadow.get_surface_count():
		failures.append([id,"different surface count"]);return
	var corners:=0
	var largest:=0.0
	for s in low.get_surface_count():
		var main:=low.surface_get_arrays(s)
		var depth:=shadow.surface_get_arrays(s)
		var v:PackedVector3Array=main[Mesh.ARRAY_VERTEX]
		var d:PackedVector3Array=depth[Mesh.ARRAY_VERTEX]
		var ix:PackedInt32Array=main[Mesh.ARRAY_INDEX]
		var di:PackedInt32Array=depth[Mesh.ARRAY_INDEX]
		original_vertices+=v.size()
		depth_vertices+=d.size()
		if ix.size()!=di.size():failures.append([id,s,"different index count"]);continue
		for i in ix.size():
			largest=maxf(largest,v[ix[i]].distance_squared_to(d[di[i]]))
		corners+=ix.size()
	checked_corners+=corners
	var error:=sqrt(largest)
	worst_corner_m=maxf(worst_corner_m,error)
	if error>.001:failures.append([id,"corner displacement m",error])
	cells.append({"cell":id,"checked_corners":corners,"max_displacement_m":error})

func audit() -> void:
	if not ProjectSettings.load_resource_pack(Cells.archive_path(),false):quit(3);return
	var manifest:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Cells.ROOT+"manifest.json"))
	for c:Dictionary in manifest.cells:
		var near=load(Cells.ROOT+"near%d.res"%int(c.id))
		for mesh:ArrayMesh in near.meshes:
			if shapes.has(mesh.resource_path):continue
			shapes[mesh.resource_path]=true
			near_count+=1
			near_depth+=int(mesh.shadow_mesh!=null)
		if not c.far_slots.is_empty():check_distant(c.id,load(Cells.ROOT+"far%d.res"%int(c.id)) as ArrayMesh)
	var out:=OS.get_environment("CQ_QA_DIR")
	var report:={"unique_near":near_count,"near_with_dedicated_depth":near_depth,"far":far_count,"far_with_dedicated_depth":far_depth,
		"far_color_vertices":original_vertices,"far_depth_vertices":depth_vertices,"far_triangle_corners_checked":checked_corners,
		"max_corner_error_m":worst_corner_m,"far_cells":cells,"failures":failures}
	FileAccess.open(out.path_join("depth-audit.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("CELL_DEPTH ",near_depth,"/",near_count," near ",far_depth,"/",far_count," far ",checked_corners," corners. Errors ",failures)
	quit(2 if not failures.is_empty() else 0)
