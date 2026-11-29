extends SceneTree

const District := preload("res://scripts/district_500.gd")

func _initialize() -> void:
	call_deferred("survey")

func survey() -> void:
	var scene:=load("res://first_shift.tscn").instantiate() as Node3D
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	var views:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/return22-views.json"))
	var entries:Array=[]
	var failures:Array=[]
	for id:int in range(1,23):
		var label:="%02d"%id
		var v:Dictionary=views.get(label,{})
		var row:={"id":label,"placed":District.start_player_return(scene,label)}
		if row.placed:
			var start:Vector3=scene.explorer.body.global_position
			for tick in 48:await physics_frame
			var settled:Vector3=scene.explorer.body.global_position
			row["requested_eye"]=v.eye_enu
			row["settled_feet_enu"]=[settled.x,-settled.z,settled.y]
			var camera:Vector3=scene.explorer.camera.global_position
			row["actual_eye_enu"]=[camera.x,-camera.z,camera.y]
			var reference:Vector3=(District.enu(v.target_enu)-District.enu(v.eye_enu)).normalized()
			var actual:Vector3=-scene.explorer.camera.global_basis.z
			row["bearing_error_deg"]=rad_to_deg(reference.angle_to(actual))
			row["eye_elevation_difference_m"]=camera.y-float(v.eye_enu[2])
			var contact:=preload("res://scripts/build_collisions.gd").raycast_ground(scene,settled+Vector3.UP*.16,.83)
			if not contact.is_empty():row["support"]=str(contact.collider.get_parent().name)
			row["shift_after_settling_m"]=start.distance_to(settled)
			row["grounded"]=scene.explorer.body.is_on_floor()
			row["close_to_reference_en_m"]=Vector2(settled.x,-settled.z).distance_to(Vector2(v.eye_enu[0],v.eye_enu[1]))
		if not row.placed or not row.get("grounded",false) or row.get("shift_after_settling_m",100.)>1.:failures.append(row)
		entries.append(row)
	var dest:=OS.get_environment("CQ_QA_DIR")
	FileAccess.open(dest.path_join("player-entries.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"rows":entries,"failures":failures}," "))
	quit(0 if failures.is_empty() else 2)
