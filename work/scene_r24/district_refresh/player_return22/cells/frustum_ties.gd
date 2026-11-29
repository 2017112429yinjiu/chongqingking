extends "frustum_turns.gd"
## Two near-distance ties in the assembled scene, then independent landscape and portrait projections.
func survey()->void:
	scene=load("res://first_shift.tscn").instantiate();root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await physics_frame
	cache=scene.get_node("DistrictCells")
	for cell:Dictionary in cache.cells:regions.append(cell.bounds)
	view=Camera3D.new();scene.add_child(view);view.current=true
	await observe(["descending_tie",-2.,-149.5,105,-67,65,960,540,600])
	await observe(["horizontal_tie",100.5,147.,330,0.,90,960,540,145])
	# Normal first_shift letterboxes its 16:9 content. Disable that presentation
	# policy only for this second pair, to exercise two actual optical aspects.
	var old_mode:=root.content_scale_mode
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	await observe(["uncropped_landscape",100.5,147.,330,0.,65,960,540,145])
	await observe(["uncropped_portrait",100.5,147.,330,0.,65,540,960,145])
	root.content_scale_mode=old_mode
	var moves:Array=[]
	for idx in 2:
		var row:Dictionary=rows[idx];var good:=false
		for a:int in row.wanted:
			if a in row.former_dot_wanted:continue
			for b:int in row.former_dot_wanted:
				if b in row.wanted:continue
				var upgraded:Array=row.eight_corner_ranking.filter(func(k):return k[3]==a)[0]
				var discarded:Array=row.eight_corner_ranking.filter(func(k):return k[3]==b)[0]
				if upgraded[0]==discarded[0] and upgraded[1]<2 and discarded[1]==2:
					moves.append({"pose":row.pose[0],"upgraded":upgraded,"discarded":discarded});good=true
		if not good:misses.append("No visible over outside tie at "+str(row.pose[0]))
	if rows[2].world_planes==rows[3].world_planes:misses.append("Identical optical planes")
	FileAccess.open(OS.get_environment("CQ_QA_DIR").path_join("visible-ties.json"),FileAccess.WRITE).store_string(JSON.stringify({"poses":rows,"failures":misses,"visible_over_outside_ties":moves},"  "))
	quit(2 if not misses.is_empty() else 0)
