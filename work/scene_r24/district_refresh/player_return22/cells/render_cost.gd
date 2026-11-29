extends SceneTree
## Run both with the shipped pager and with --qa-full-detail at exactly the registered player cameras.
var scene: Node3D
var camera: Camera3D
var cache
var output: String
var samples := 72
var warm := 12
var diagnostic := false
var report := {}
var rows: Array = []
var old_flags: Array = []

func _initialize() -> void:
	call_deferred("survey")

func enu(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -float(a[1]))

func projection_values(m: Projection) -> Array:
	return [[m.x.x,m.x.y,m.x.z,m.x.w],[m.y.x,m.y.y,m.y.z,m.y.w],[m.z.x,m.z.y,m.z.z,m.z.w],[m.w.x,m.w.y,m.w.z,m.w.w]]

func counts(kind: RenderingServer.ViewportRenderInfoType) -> Array:
	var rid := root.get_viewport_rid()
	return [RenderingServer.viewport_get_render_info(rid,kind,RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
		RenderingServer.viewport_get_render_info(rid,kind,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
		RenderingServer.viewport_get_render_info(rid,kind,RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)]

func measure(site: String, variant: String) -> void:
	var rid := root.get_viewport_rid()
	RenderingServer.render_loop_enabled=true
	for i in warm:await RenderingServer.frame_post_draw
	var gpu: Array=[]
	var wall: Array=[]
	var submitted: Array=[]
	var last:=Time.get_ticks_usec()
	for i in samples:
		await RenderingServer.frame_post_draw
		var now:=Time.get_ticks_usec()
		wall.append((now-last)*.001)
		last=now
		gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
		submitted.append([counts(RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE),counts(RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW)])
	RenderingServer.render_loop_enabled=false
	var snap: Dictionary={} if not cache else cache.snapshot()
	var all_gpu:=gpu.duplicate()
	var all_wall:=wall.duplicate()
	all_gpu.sort();all_wall.sort()
	rows.append({"site":site,"variant":variant,"gpu_samples_ms":gpu,"wall_samples_ms":wall,
		"viewport_gpu_median_ms":all_gpu[all_gpu.size()/2],"wall_median_ms":all_wall[all_wall.size()/2],"visible_shadow_per_frame":submitted,
		"viewport":[root.get_texture().get_width(),root.get_texture().get_height()],"view_matrix":projection_values(Projection(camera.get_camera_transform().affine_inverse())),
		"projection":projection_values(camera.get_camera_projection()),"wanted":snap.get("wanted",[]),"resident_high":snap.get("high",[]),"pending":snap.get("pending",[]),
		"process_render_objects":Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
		"texture_memory_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED),
		"buffer_memory_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED),
		"video_memory_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)})
	var image_path:=output.path_join(site+".png")
	if variant==report.native_mode and not FileAccess.file_exists(image_path):
		root.get_texture().get_image().save_png(image_path)
	report["views"]=rows
	FileAccess.open(output.path_join("render-cost.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("CELL_RENDER_COST ",site," ",variant," draws ",submitted[-1]," ms ",all_gpu[all_gpu.size()/2]," wall ",all_wall[all_wall.size()/2])

func survey() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--cost-frames="):samples=maxi(2,int(arg.get_slice("=",1)))
		if arg.begins_with("--cost-warm="):warm=maxi(2,int(arg.get_slice("=",1)))
		if arg=="--cost-diagnose-far":diagnostic=true
	if output.is_empty() or DisplayServer.get_name()=="headless":quit(3);return
	RenderingServer.render_loop_enabled=false
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for i in 12:await process_frame
	cache=scene.get_node_or_null("DistrictCells")
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	root.size=Vector2i(1280,720)
	scene.hud.hide()
	for layer in ["HUD","Hud","UI"]:
		var overlay:=scene.get_node_or_null(layer)
		if overlay is CanvasItem:overlay.hide()
	camera=Camera3D.new()
	camera.keep_aspect=Camera3D.KEEP_HEIGHT
	camera.cull_mask=scene.explorer.camera.cull_mask
	scene.add_child(camera);camera.current=true
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	var dir: String=get_script().resource_path.get_base_dir()
	var guide: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(dir+"/registered-guide.json"))
	var mode: String="paged" if cache else "full"
	report={"scene":"res://first_shift.tscn","native_mode":mode,"adapter":RenderingServer.get_video_adapter_name(),"driver":RenderingServer.get_current_rendering_method(),
		"engine":Engine.get_version_info().string,"frames":samples,"warm_frames":warm,"gpu_counter":"viewport measured render time; 0 means unavailable",
		"column_order":["objects","triangles_or_primitives","draw_calls"],"passes":["visible","shadow"],"sun_shadow_enabled":scene.get_node("Sun").shadow_enabled,
		"note":"The two diagnostic variants change only distant proxy shadow participation or visibility for the duration of that sample."}
	var subviews: Array=[]
	for sub: SubViewport in root.find_children("*","SubViewport",true,false):
		subviews.append({"node":str(root.get_path_to(sub)),"update_mode":sub.render_target_update_mode,"size":[sub.size.x,sub.size.y]})
	report["subviewports"]=subviews
	for n: int in [17,19,20,19,17]:
		var spec: Dictionary=guide.views[n]
		camera.fov=spec.fov_deg
		camera.global_position=enu(spec.eye_enu)
		camera.look_at(enu(spec.target_enu))
		camera.force_update_transform();camera.reset_physics_interpolation()
		for f in 6:await process_frame
		if cache:
			var ready:=false
			for i in 2400:
				await process_frame
				var snap: Dictionary=cache.snapshot()
				if snap.high.size()==5 and snap.pending.is_empty() and snap.wanted.all(func(id):return id in snap.high):
					ready=true;break
			if not ready:push_error("Five requested cells failed to settle");quit(2);return
		await measure(spec.id,mode)
		if cache and diagnostic and rows.filter(func(row):return row.site==spec.id and row.variant=="far-hidden").is_empty():
			old_flags.clear()
			for c: Dictionary in cache.cells:
				var p:=c.proxy as MeshInstance3D
				old_flags.append([p.visible,p.cast_shadow])
				p.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			await measure(spec.id,"far-no-shadow")
			for c: Dictionary in cache.cells:c.proxy.hide()
			await measure(spec.id,"far-hidden")
			for c: Dictionary in cache.cells:
				c.proxy.cast_shadow=old_flags[c.id][1]
				c.proxy.visible=old_flags[c.id][0]
			await measure(spec.id,mode+"-restored")
	quit(0)
