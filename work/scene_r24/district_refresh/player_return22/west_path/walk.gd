extends "../north_lane/verify.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(16)
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-garden-route.json"))
	var rows:Array=[]
	var errors:Array=[]
	for sample:Dictionary in plan.sections:
		var layers:=column(sample.enu)
		var surface:Variant=null
		var underlying:Variant=null
		for hit:Array in layers:
			if str(hit[0])=="COL_Player14_ContinuousGardenPaving":surface=hit[1]
			if str(hit[0]).begins_with("COL_Outer500_Surface") and (underlying==null or hit[1]>underlying):
				underlying=hit[1]
		var row:={"enu":sample.enu,"offset":sample.offset,"surface":surface,"terrain":underlying}
		if surface!=null and underlying!=null:
			row["exposure_m"]=float(surface)-float(underlying)
		rows.append(row)
		if surface==null or underlying==null or absf(float(surface)-sample.enu[2])>.065 or float(surface)<float(underlying)-.006:
			errors.append(row)
	check("continuous_support_and_outer_edges",errors.is_empty(),errors)
	for leg:String in plan.routes:
		check(leg+"_old_floating_lip_retired",scene.find_child("Western"+leg+"_SteppedMargins",true,false)==null)
		var path:Array=plan.routes[leg]
		await through(leg,path,path[0][2])
	var flags:=scene.find_child("Player14_FlagJointsGutterAndGrates",true,false) as MeshInstance3D
	var materials:Array=[]
	if flags and flags.mesh:
		for s in flags.mesh.get_surface_count():
			var m:=flags.get_active_material(s) as BaseMaterial3D
			var uv=flags.mesh.surface_get_arrays(s)[Mesh.ARRAY_TEX_UV]
			materials.append({"name":m.resource_name,"color":m.albedo_texture.resource_path,"normal":m.normal_texture.resource_path,
				"roughness":m.roughness_texture.resource_path,"uv_count":uv.size()})
	check("textured_stone_gutter_and_gullies",materials.size()==3 and materials.all(func(m):return m.uv_count>0 and m.normal!="" and m.color!="" and m.roughness!=""),materials)
	FileAccess.open(output.path_join("garden-return.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"sections":rows,"checks":checks,"walks":walks}," "))
	quit(2 if ever_failed else 0)
