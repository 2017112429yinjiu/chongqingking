extends "survey_cache.gd"
## Independently check the streaming classifier against all eight geometry-box corners.
var regions: Array[AABB]=[]

func corner_class(box:AABB, planes:Array[Plane])->int:
	var clipped:=false
	for plane:Plane in planes:
		var outside:=0
		for i in 8:
			outside+=int(plane.distance_to(box.get_endpoint(i))>.0001)
		if outside==8:return 2
		clipped=clipped or outside>0
	return 1 if clipped else 0

func observe(args:Array)->void:
	var en:=Vector2(args[1],args[2]);var yaw:=deg_to_rad(float(args[3]));var pitch:=deg_to_rad(float(args[4]))
	view.fov=args[5];root.size=Vector2i(args[6],args[7]);view.far=float(args[8]);view.near=.12
	view.global_position=Vector3(en.x,41.5,-en.y)
	view.look_at(view.global_position+Vector3(sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch)))
	view.force_update_transform();view.reset_physics_interpolation()
	for i in 4: await process_frame
	var prediction:Array=[];var legacy:Array=[];var mismatches:Array=[]
	var planes:=view.get_frustum()
	var recorded:Array=[]
	for plane:Plane in planes:recorded.append([plane.normal.x,plane.normal.y,plane.normal.z,plane.d])
	if planes.size()!=6:mismatches.append("camera plane count")
	for i in regions.size():
		var c:=Vector2(-200+(i%5)*100,-200+floori(float(i)/5)*100)
		var diff:=c-en;var dist:float=(diff.abs()-Vector2(50,50)).max(Vector2.ZERO).length()
		var band:=-1 if dist<.001 else floori(dist/12.0)
		var vis:=corner_class(regions[i],planes)
		prediction.append([band,vis,dist,i]);legacy.append([dist-maxf(0.,diff.normalized().dot(Vector2(sin(yaw),cos(yaw))))*minf(.26*dist,23.),i])
	prediction.sort_custom(func(a:Array,b:Array)->bool:
		for k in 4:
			if a[k]!=b[k]:return a[k]<b[k]
		return false)
	legacy.sort_custom(func(a:Array,b:Array)->bool:return a[1]<b[1] if is_equal_approx(a[0],b[0]) else a[0]<b[0])
	var wanted:Array=[];var old:Array=[]
	for i in 5:wanted.append(prediction[i][3]);old.append(legacy[i][1])
	var actual:Dictionary={};var ready:=full_detail_reference
	if not full_detail_reference:
		for tick in 1800:
			await process_frame
			actual=cache.snapshot()
			if actual.high.size()==5 and actual.pending.is_empty() and actual.wanted.all(func(id):return id in actual.high):ready=true;break
		for row:Dictionary in actual.ranking:
			if row.visibility!=corner_class(regions[row.id],planes):mismatches.append(row.id)
		if actual.wanted!=wanted:mismatches.append("ranking")
	var row:={"pose":args,"measured_viewport":[root.size.x,root.size.y],"world_planes":recorded,"eight_corner_ranking":prediction,"wanted":wanted,"former_dot_wanted":old,
		"actual_high":actual.get("high",[]),"ready":ready,"errors":mismatches,"physics":support(en.x,en.y)}
	rows.append(row)
	if not ready or not mismatches.is_empty():misses.append(row)

func survey()->void:
	scene=load("res://first_shift.tscn").instantiate();root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await physics_frame
	full_detail_reference="--qa-full-detail" in OS.get_cmdline_user_args();cache=scene.get_node_or_null("DistrictCells")
	if full_detail_reference:
		assert(not cache);assert(ProjectSettings.load_resource_pack(CacheScript.archive_path(),false))
		var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(CacheScript.ROOT+"manifest.json"))
		for cell:Dictionary in spec.cells:
			var bounds:=AABB();var start:=true
			for link:Array in cell.instances:
				var m:=scene.get_node(link[0]) as MeshInstance3D
				var b:=m.global_transform*m.get_aabb();bounds=b if start else bounds.merge(b);start=false
			regions.append(bounds)
	else:
		assert(cache)
		for cell:Dictionary in cache.cells:regions.append(cell.bounds)
	view=Camera3D.new();scene.add_child(view);view.current=true
	for args:Array in [["north",48.5,47.,0,0,65,960,540,600],["reverse",48.5,47.,180,0,65,960,540,600],
		["cross_x",50.5,47.,180,0,65,960,540,600],["cross_n",50.5,50.5,180,0,65,960,540,600],
		["look_up",50.5,50.5,180,67,65,960,540,600],["look_down",50.5,50.5,180,-67,65,960,540,600],
		["narrow",0.,0.,42.,0,38,960,540,145],["wide",0.,0.,42.,0,90,960,540,145],
		["portrait",0.,0.,42.,0.,90,540,960,145],["short_far",0.,0.,42.,0.,90,540,960,44],
		["western_edge",-148.5,-49.,270,6,70,960,540,400],["western_reverse",-148.5,-49.,90,6,70,960,540,400]]:
		await observe(args)
	var output:=OS.get_environment("CQ_QA_DIR")
	FileAccess.open(output.path_join("frustum-turns.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"engine":Engine.get_version_info().string,"full_detail":full_detail_reference,"actual_world_aabbs":regions.map(func(b:AABB):return [b.position.x,b.position.y,b.position.z,b.end.x,b.end.y,b.end.z]),
		"poses":rows,"failures":misses,"cache":{} if full_detail_reference else cache.snapshot()},"  "))
	quit(2 if not misses.is_empty() else 0)
