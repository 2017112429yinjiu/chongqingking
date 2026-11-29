extends "../../riverside/survey.gd"

func verify()->void:
	var dest:=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(12)
	var file:String=get_script().resource_path.get_base_dir().path_join("../../street_groups/western_public_30_31_33_49/field.json")
	var lane := "31-garden" if "--second-garden-leg" in OS.get_cmdline_user_args() else "30-garden"
	var path:Array=JSON.parse_string(FileAccess.get_file_as_string(file)).public_lines[lane]
	var stations:Array=[]
	for i in range(1,path.size()):
		var a:=Vector2(path[i-1][0],path[i-1][1]);var b:=Vector2(path[i][0],path[i][1])
		var count:=ceili(a.distance_to(b)/.42)
		for j in range(0 if i==1 else 1,count+1):stations.append(a.lerp(b,float(j)/count))
	var rows:Array=[]
	for i in stations.size():
		var a:Vector2=stations[i]
		var d:Vector2=(stations[mini(i+1,stations.size()-1)]-stations[maxi(i-1,0)]).normalized()
		var left:=Vector2(-d.y,d.x);var samples:Array=[]
		for distance:float in [-2.1,-1.52,-1.17,-.84,-.66,-.3,0,.3,.66,.85,1.08,1.34,1.72,2.1]:
			var en:=a+left*distance
			samples.append({"offset":distance,"en":[en.x,en.y],"contact":column([en.x,en.y])})
		rows.append({"en":[a.x,a.y],"samples":samples})
	FileAccess.open(dest.path_join("garden-edge-profile.json"),FileAccess.WRITE).store_string(JSON.stringify(rows," "))
	quit()
