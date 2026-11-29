extends SceneTree
## Boot the ordinary player entry using only the same CLI option available in play.sh.
func _initialize() -> void:
	call_deferred("check_entry")


func check_entry() -> void:
	var id := ""
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--refresh-plot="):
			id = argument.trim_prefix("--refresh-plot=")
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(
		get_script().resource_path.get_base_dir().path_join("public-entries.json")))
	if not plan.has(id):
		push_error("Expected a registered public entry")
		quit(2)
		return
	var scene := load("res://first_shift.tscn").instantiate() as Node3D
	root.add_child(scene)
	current_scene = scene
	while not scene.get("gameplay"):
		await physics_frame
	for i in 48:
		await physics_frame
	var foot: Vector3 = scene.explorer.body.global_position
	var eye: Vector3 = scene.explorer.camera.global_position
	var registered := Vector3(float(plan[id][0][0]), float(plan[id][0][2]), -float(plan[id][0][1]))
	var support := preload("res://scripts/build_collisions.gd").raycast_ground(scene, foot+Vector3.UP*.2, .8)
	var row := {"entry":id, "expected_foot_enu":plan[id][0], "settled_foot_enu":[foot.x,-foot.z,foot.y],
		"eye_enu":[eye.x,-eye.z,eye.y], "foot_distance_m":foot.distance_to(registered),
		"on_floor":scene.explorer.body.is_on_floor(), "walking":scene.explorer.walking,
		"support":str(support.collider.get_parent().name) if not support.is_empty() else "",
		"engine":Engine.get_version_info().string, "scene":scene.scene_file_path}
	FileAccess.open(OS.get_environment("CQ_QA_DIR").path_join("normal-entry.json"), FileAccess.WRITE).store_string(JSON.stringify(row," "))
	print("CQ_CHECK_NORMAL_ENTRY ",JSON.stringify(row))
	quit(0 if row.foot_distance_m < .4 and row.on_floor and row.walking and not support.is_empty() else 2)
