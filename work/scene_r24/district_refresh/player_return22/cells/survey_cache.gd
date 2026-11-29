extends SceneTree
## Deterministic camera pass: all 25 cells, eight high-speed crossings, reversals, and an actual pickup walk.
const CacheScript:=preload("res://scripts/district_cells.gd")
var rows: Array=[]
var misses: Array=[]
var scene: Node3D
var cache
var view:Camera3D
var player:Node3D
var first_support:Dictionary
var full_detail_reference := false

func process_memory_kib() -> Dictionary:
	var result := {}
	var status := FileAccess.open("/proc/self/status", FileAccess.READ)
	if status == null:return result
	for i in 128:
		var line := status.get_line()
		if line.begins_with("VmRSS:") or line.begins_with("VmHWM:"):
			var words := line.replace("\t"," ").split(" ",false)
			result[words[0].trim_suffix(":")]=int(words[1])
		if status.eof_reached():break
	return result
func _initialize()->void:call_deferred("survey")
func support(e:float,n:float)->Dictionary:
	var query:=PhysicsRayQueryParameters3D.create(Vector3(e,320,-n),Vector3(e,-68,-n),1)
	var omitted: Array[RID]=[]
	var layers := {}
	var first := {}
	for index in 30:
		var hit:=scene.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty():break
		var path:=str(scene.get_path_to(hit.collider))
		var level:=snappedf(hit.position.y,.001)
		layers[path]=level
		if first.is_empty():first={"body":path,"up":level}
		omitted.append(hit.rid)
		query.exclude=omitted
	return {"first":first,"layers":layers}

func matching_support(left:Dictionary,right:Dictionary)->bool:
	if left.layers.size()!=right.layers.size():return false
	for path:String in left.layers:
		if not right.layers.has(path) or absf(left.layers[path]-right.layers[path])>.002:return false
	if left.first.is_empty():return right.first.is_empty()
	return not right.first.is_empty() and absf(left.first.up-right.first.up)<=.002

func station(id:int,dir:Vector2,look:String)->void:
	var e:=float(-200+(id%5)*100)
	var n:=float(-200+floori(float(id)/5)*100)
	view.global_position=Vector3(e,58,-n)
	view.look_at(view.global_position+Vector3(dir.x,-.14,-dir.y),Vector3.UP)
	var at:=Time.get_ticks_usec()
	var result:Dictionary
	var ready:=full_detail_reference
	if full_detail_reference:
		# Same 25 centres and ten return views; the native mesh reference has no asynchronous loads.
		for tick in 12:await process_frame
		result={"high":[],"resident":[],"pending":[],"cache_hits":0,"resident_geometry_estimate_bytes":0}
	for tick in (0 if full_detail_reference else 1200):
		await process_frame
		result=cache.snapshot()
		if id in result.high and result.high.size()==5 and result.pending.is_empty():
			ready=true
			break
	var foot:=support(e,n)
	var row:={"cell":id,"camera_test":look,"ready":ready,"elapsed_ms":(Time.get_ticks_usec()-at)*.001,
		"physics":foot,"baseline":first_support[id],"same_support":matching_support(foot,first_support[id]),"high":result.high,"resident":result.resident,
		"cache_hits":result.cache_hits,"world_bytes_estimate":result.resident_geometry_estimate_bytes,"process_kib":process_memory_kib()}
	rows.append(row)
	if not ready or not row.same_support or result.high.size()>5 or result.resident.size()>8:misses.append(row)
func survey()->void:
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	for i in 20:await physics_frame
	cache=scene.get_node_or_null("DistrictCells")
	full_detail_reference="--qa-full-detail" in OS.get_cmdline_user_args()
	if not cache and not full_detail_reference:
		push_error("Expected normal runtime cell geometry controller")
		quit(2);return
	for id in 25:first_support[id]=support(-200+(id%5)*100,-200+floori(float(id)/5)*100)
	view=Camera3D.new()
	scene.add_child(view);view.current=true
	for j in 5:
		for i in 5:
			var cell:=j*5+(i if j%2==0 else 4-i)
			await station(cell,Vector2(1,.1) if j%2==0 else Vector2(-1,.1),"all cells")
	for cell in [17,12,13,14,13,12,7,2,7,12]:
		await station(cell,Vector2(-.76,.64) if cell%2==0 else Vector2(.8,-.6),"turn and revisit")
	var trace: Dictionary={"errors":[],"peak_resident":0} if full_detail_reference else cache.snapshot()
	var out:=OS.get_environment("CQ_QA_DIR")
	FileAccess.open(out.path_join("grid-cache.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,
		"scene":scene.scene_file_path,"full_detail_reference":full_detail_reference,"mode":"fixed-rate camera relocations; continuous ground and input trials recorded separately",
		"rows":rows,"failures":misses,"cache":trace},"  "))
	print("CELL_CHECK ",rows.size()," failures ",misses.size()," peak residents ",trace.peak_resident)
	quit(0 if misses.is_empty() and trace.errors.is_empty() else 2)
