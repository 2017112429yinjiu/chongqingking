extends SceneTree
## Open the shipped ZIP without the loose bake directory and audit every near-cell mesh reference.

func _initialize() -> void:
	var root_path := "res://.cq_district_cells/"
	var pack := preload("res://scripts/district_cells.gd").archive_path()
	var output := OS.get_environment("CQ_QA_DIR")
	if not ProjectSettings.load_resource_pack(pack, false):
		push_error("Could not open " + pack)
		quit(2)
		return
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(root_path + "manifest.json"))
	var unique := {}
	var cells: Array = []
	var failures: Array = []
	for spec: Dictionary in manifest.cells:
		var id := int(spec.id)
		var group_path := root_path + "near%d.res" % id
		var definition: Resource = load(group_path)
		var declared := ResourceLoader.get_dependencies(group_path)
		var mesh_paths: Array[String] = []
		for mesh: ArrayMesh in definition.meshes:
			var path := mesh.resource_path
			if not path.begins_with(root_path + "g") or not path.ends_with(".res") or path not in declared:
				failures.append({"cell":id, "embedded_or_missing":path})
			unique[path] = true
			mesh_paths.append(path)
		cells.append({"id":id, "mesh_count":mesh_paths.size(), "paths":mesh_paths})
	if unique.size() != int(manifest.unique_near_meshes):
		failures.append({"expected_unique":manifest.unique_near_meshes, "found":unique.size()})
	var result := {"cells":cells, "unique_mesh_paths":unique.size(), "static_instances":manifest.static_instances,
		"failures":failures, "engine":Engine.get_version_info().string}
	var report := FileAccess.open(output.path_join("mesh-dependencies.json"), FileAccess.WRITE)
	report.store_string(JSON.stringify(result, "  "))
	print("NEAR_GEOMETRY_REFERENCES ", cells.size(), " ", unique.size(), " failures ", failures.size())
	quit(0 if failures.is_empty() else 2)
