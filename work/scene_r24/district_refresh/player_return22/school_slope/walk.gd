extends "../north_lane/verify.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(16)
	var ctrl:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-slope-route.json"))
	var path:Array=ctrl.walking_enu
	var sections:Array=[]
	for row:Array in path:
		var hit:=column(row)
		sections.append({"en":row,"seated":hit.any(func(q):return str(q[0])=="COL_Player11_PublicCourtToMatiStreet" and absf(q[1]-row[2])<.10)})
	check("tiled_house_retained",scene.find_child("COL_B_1413081560_old_tile_tile",true,false)!=null)
	check("supported_slope_path",sections.all(func(q):return q.seated),sections)
	await through("drainpipe_corner_to_mati_street",path,path[0][2])
	for tree:Dictionary in ctrl.trees:
		check(str(tree.name),scene.find_child(tree.name,true,false)!=null)
	FileAccess.open(output.path_join("mati-court-walk.json"),FileAccess.WRITE).store_string(JSON.stringify({"sections":sections,"walks":walks,"checks":checks,"engine":Engine.get_version_info().string},"  "))
	quit(2 if ever_failed else 0)
