extends "../north_lane/verify.gd"

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(16)
	var filename:String=get_script().resource_path.get_base_dir().path_join("protected-walks.json")
	var ways: Array=JSON.parse_string(FileAccess.get_file_as_string(filename)).ways
	var samples:Array=[]
	for way:Dictionary in ways:
		for points:Array in way.within_old_bank:
			var path:Array=[]
			for i in points.size():
				var xy:Array=points[i]
				var a:Array=points[mini(points.size()-1,i+1)] if i==0 else points[i-1]
				var tangent:=Vector2(xy[0]-a[0],xy[1]-a[1]).normalized()
				var normal:=Vector2(-tangent.y,tangent.x)
				var center_h:=0.
				for side:float in [-1.,0.,1.]:
					var en:=Vector2(xy[0],xy[1])+side*normal
					var ground:=column([en.x,en.y])
					if side==0.:
						for hit:Array in ground:
							if str(hit[0]).begins_with("COL_Outer500_Surface"):
								center_h=hit[1];break
					samples.append({"way":way.way,"index":i,"offset":side,"en":[en.x,en.y],"contacts":ground})
				path.append([xy[0],xy[1],center_h])
			await through(way.way,path,path[0][2])
	FileAccess.open(output.path_join("public-crossings.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"contacts":samples,"walks":walks,"checks":checks}," "))
	quit(2 if ever_failed else 0)
