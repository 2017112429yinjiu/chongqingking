extends SceneTree
## Compare the live scene with its shipped cells. No renderer settings or collision nodes are changed.
const Cells = preload("res://scripts/district_cells.gd")
var scene: Node3D
var camera: Camera3D
var cache
var stock := {}
var original := {}
var rows := []
var faults := []
var out: String

func _initialize() -> void:
	call_deferred("survey")

func vec(a: Array) -> Vector3:
	return Vector3(a[0],a[2],-float(a[1]))

func view_at(spec: Dictionary) -> void:
	camera.fov = spec.fov_deg
	camera.global_position = vec(spec.eye_enu)
	camera.look_at(vec(spec.target_enu))
	camera.force_update_transform()
	camera.reset_physics_interpolation()

func all_set() -> bool:
	var s: Dictionary = cache.snapshot()
	return s.high.size()==5 and s.pending.is_empty() and s.wanted.all(func(id):return id in s.high)

func inventory(label: String) -> Dictionary:
	var conflicts: Array = []
	var near_instances := 0
	var active_fars := 0
	var loaded_unshown := 0
	var shadows := 0
	var far_shadow_surfaces := 0
	var far_surfaces := 0
	var in_frustum := 0
	var casters_enabled_on_authored_disabled := 0
	var orig_shadows := 0
	var originals_alive := 0
	var visible_reusing_source := 0
	var per_cell: Array = []
	for cell: Dictionary in cache.cells:
		var visible_near := 0
		var original_shadow := 0
		var cached_shadow := 0
		for item: Array in cell.nodes:
			var part := item[0] as MeshInstance3D
			var src: Dictionary = original[scene.get_path_to(part)]
			var surviving: Resource = src.weak.get_ref()
			originals_alive += int(surviving != null)
			if part.mesh and part.is_visible_in_tree():
				visible_reusing_source += int(part.mesh == surviving)
				visible_near += 1
				original_shadow += int(src.shadow)
				cached_shadow += int((part.mesh as ArrayMesh).shadow_mesh != null)
			elif part.mesh:
				loaded_unshown += 1
		var far := cell.proxy as MeshInstance3D
		var fv := far.mesh != null and far.is_visible_in_tree()
		var cl := Cells.frustum_class(cell.bounds,camera.get_frustum())
		if fv:
			active_fars += 1
			in_frustum += int(cl!=2)
			far_surfaces += far.mesh.get_surface_count()
			if far.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				far_shadow_surfaces += far.mesh.get_surface_count()
				for item: Array in cell.nodes:
					var part := item[0] as MeshInstance3D
					var meta: Dictionary = original[scene.get_path_to(part)]
					if meta.large and part.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
						casters_enabled_on_authored_disabled += 1
		if fv and visible_near>0:conflicts.append(cell.id)
		near_instances += visible_near
		shadows += cached_shadow
		orig_shadows += original_shadow
		per_cell.append([cell.id,cl,visible_near,fv,cached_shadow,original_shadow])
	var guard: Dictionary = cache.snapshot()
	return {"at":label,"original_resource_alive_nodes":originals_alive,"visible_near_reusing_source_resource":visible_reusing_source,"high":guard.high,"active":guard.wanted,"pending":guard.pending,"retained_start_cells":cache.initial_authored.keys(),
		"renderable_source_nodes":near_instances,"resident_hidden":loaded_unshown,"source_and_proxy_simultaneously_displayed":conflicts,
		"visible_far_instances":active_fars,"far_cells_intersecting_camera":in_frustum,"far_surfaces":far_surfaces,
		"far_shadow_enabled_surfaces":far_shadow_surfaces,"source_noncasters_grouped_under_shadow_enabled_far":casters_enabled_on_authored_disabled,
		"in_view_near_meshes_with_authored_shadow":orig_shadows,"in_view_near_meshes_with_runtime_shadow":shadows,"cells":per_cell}

func survey() -> void:
	out=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for i in 8:await process_frame
	if scene.has_node("DistrictCells") or out.is_empty():
		push_error("Run the paired inventory with --qa-full-detail and a fresh CQ_QA_DIR.")
		quit(2);return
	var dir: String = get_script().resource_path.get_base_dir()
	var guide: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir+"/registered-guide.json"))
	camera=Camera3D.new()
	camera.cull_mask=scene.explorer.camera.cull_mask
	scene.add_child(camera)
	camera.current=true
	view_at(guide.views[17])
	cache=Cells.new()
	scene.add_child(cache)
	if not cache.install(scene):quit(3);return
	cache.set_process(false)
	var source_shadow := 0
	var no_shadow := 0
	var next_passes := 0
	var sources := 0
	var shadow_rules := {}
	var layers := {}
	var mats := {}
	for c: Dictionary in cache.cells:
		for item: Array in c.nodes:
			var m := item[0] as MeshInstance3D
			original[scene.get_path_to(m)] = {"weak":weakref(m.mesh),"shadow":(m.mesh as ArrayMesh).shadow_mesh!=null,"large":(m.global_transform*m.get_aabb()).size.length()>=2.5}
			sources+=1
			source_shadow+=int((m.mesh as ArrayMesh).shadow_mesh!=null)
			no_shadow+=int(m.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
			shadow_rules[str(m.cast_shadow)]=int(shadow_rules.get(str(m.cast_shadow),0))+1
			layers[str(m.layers)]=int(layers.get(str(m.layers),0))+1
			for i in m.mesh.get_surface_count():
				var material:=m.get_active_material(i)
				if material and not mats.has(material):
					mats[material]=true
					next_passes+=int(material.next_pass!=null)
	stock={"source_nodes":sources,"with_dedicated_shadow_mesh":source_shadow,"casting_disabled":no_shadow,"shadow_cast_modes":shadow_rules,
		"source_layer_masks":layers,"materials":mats.size(),"material_next_pass":next_passes}
	cache.begin_streaming(camera)
	rows.append(inventory("before_first_transfer"))
	cache.set_process(true)
	for index: int in [17,19,20,19,17]:
		var spec: Dictionary=guide.views[index]
		view_at(spec)
		for i in 5:await process_frame
		for frame in 2000:
			await process_frame
			if all_set():break
		if not all_set():faults.append(spec.id)
		rows.append(inventory(spec.id))
		if not rows[-1].source_and_proxy_simultaneously_displayed.is_empty():faults.append(spec.id+": retained near and far")
	var result:={"stock":stock,"scene":"res://first_shift.tscn","rows":rows,"failures":faults,"driver":RenderingServer.get_current_rendering_method(),
		"note":"Source references are weak. Counts are original mesh liveness per placed node, not measured VRAM."}
	FileAccess.open(out.path_join("render-inventory.json"),FileAccess.WRITE).store_string(JSON.stringify(result,"  "))
	print("RENDER_INVENTORY ",JSON.stringify(stock)," faults ",faults)
	quit(0 if faults.is_empty() else 2)
