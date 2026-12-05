extends SceneTree

var player: CharacterBody3D
var checks: Array = []
var failed := false
var samples := 0
var max_step := 0.0
var output: String

# Record the existing walking camera only after the controller reaches the
# waypoint. Positions below are look targets in the normal scene.
const WALK_VIEWS := {
	2:["01_duty",Vector3(-24.84,1.17,11.77)],
	7:["02_main_stair",Vector3(-23.875,4.3,-1.6)],
	16:["03_atrium",Vector3(-1,1.2,8.5)],
	17:["04_tea",Vector3(.8,4.94,-9)],
	21:["05_water",Vector3(18.65,5.19,10.65)],
	26:["06_service_stair",Vector3(22.875,.85,-1.6)],
	31:["07_receiving",Vector3(17.9,1.2,10.2)],
}


func _initialize() -> void:
	call_deferred("run")


func check(label: String, ok: bool, details: Variant) -> void:
	checks.append({"check": label, "ok": ok, "details": details})
	if not ok:
		failed = true
		print("FAILED ", label, " ", details)


func inside(p: Vector3) -> bool:
	return absf(p.x) < 31.85 and absf(p.z) < 11.85 and p.y > -0.1 and p.y < 4.5


func walk_to(target: Vector3) -> bool:
	var old := player.position
	var toward := Vector2(target.x-old.x, target.z-old.z)
	var budget := ceili(toward.length() * 26) + 70
	Input.action_press("walk_forward")
	for tick in range(budget):
		toward = Vector2(target.x-player.position.x, target.z-player.position.z)
		if toward.length() < 0.11:
			break
		player.rotation.y = atan2(-toward.x, -toward.y)
		await physics_frame
		samples += 1
		max_step = maxf(max_step, absf(player.position.y-old.y))
		if not inside(player.position):
			break
		old = player.position
	Input.action_release("walk_forward")
	await physics_frame
	return player.position.distance_to(target) < 0.23 and inside(player.position)


func photograph(index: int) -> void:
	var eye: Camera3D = player.get_node("Eye")
	var saved := eye.transform
	eye.look_at(WALK_VIEWS[index][1])
	# The evidence run disables the automatic render loop between stops.
	await process_frame
	eye.force_update_transform()
	for frame in range(5):
		RenderingServer.force_draw()
	var image := root.get_texture().get_image()
	if image.save_jpg(output.path_join(WALK_VIEWS[index][0]+".jpg"), .92) != OK:
		failed = true
	eye.transform = saved


func push_boundary(label: String, start: Vector3, direction: Vector3, plane: float) -> void:
	player.position = start
	player.velocity = Vector3.ZERO
	for i in range(5):
		await physics_frame
	player.rotation.y = atan2(-direction.x, -direction.z)
	Input.action_press("walk_forward")
	for i in range(85):
		await physics_frame
	Input.action_release("walk_forward")
	var reached := player.position.dot(direction)
	check(label, reached < plane and reached > plane-.68 and inside(player.position), str(player.position))


func ray(start: Vector3, end: Vector3) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(start,end)
	query.exclude = [player.get_rid()]
	return player.get_world_3d().direct_space_state.intersect_ray(query)


func audit_shell() -> void:
	var missing := []
	var rays := 0
	for h in [0.5, 2.0, 3.65, 4.7, 6.5, 7.85]:
		for sign_value in [-1.0,1.0]:
			for n in range(-63,64):
				var start := Vector3(n*.5,h,sign_value*11.64)
				if ray(start,start+Vector3.BACK*sign_value*.8).is_empty():
					missing.append(str(start))
				rays += 1
			for n in range(-23,24):
				var start := Vector3(sign_value*31.64,h,n*.5)
				if ray(start,start+Vector3.RIGHT*sign_value*.8).is_empty():
					missing.append(str(start))
				rays += 1
	check("facade enclosure at six heights", missing.is_empty(), {"rays":rays,"missing":missing})
	var left := Vector3(-28,1.7,-1.4)
	var right := Vector3(28,1.7,-1.4)
	var floor_a := ray(left,left+Vector3.DOWN*2.0)
	var floor_b := ray(right,right+Vector3.DOWN*2.0)
	check("indoor span for 50 m rule", not floor_a.is_empty() and not floor_b.is_empty()
			and absf(floor_a.position.y)<.05 and absf(floor_b.position.y)<.05, left.distance_to(right))
	check("gallery sightline to goods counter", ray(Vector3(6.65,5.83,1.22),Vector3(-1,1.3,8.5)).is_empty(),
			"upper gallery to the low counter over the atrium")


func run() -> void:
	output = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(output)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	player = current_scene.get_node("Walker")
	var take_photos := "--walk-photos" in OS.get_cmdline_user_args()
	if take_photos:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		current_scene.get_node("HUD").hide()
	for i in range(8):
		await physics_frame
	check("spawn indoors on ground", inside(player.position) and player.is_on_floor(), str(player.position))
	var route := [
		Vector3(-22,0,10.1), Vector3(-22,0,8.28), Vector3(-26.5,0,8.28),
		Vector3(-22,0,8.28), Vector3(-22,0,-1.5), Vector3(-26.125,0,-1.6),
		Vector3(-26.125,2.1,-7.94), Vector3(-23.875,2.1,-7.94), Vector3(-23.875,4.2,-1.6),
		Vector3(-29.35,4.2,-1.6), Vector3(-29.35,4.2,-10.55), Vector3(-25.8,4.2,-10.55),
		Vector3(-29.35,4.2,-10.55), Vector3(-29.35,4.2,-1.6), Vector3(-20.5,4.2,-1.3),
		Vector3(-18,4.2,.70), Vector3(-4,4.2,.70), Vector3(-4,4.2,-6.55),
		Vector3(-4,4.2,-1.3), Vector3(11.5,4.2,-1.3), Vector3(11.5,4.2,8.25),
		Vector3(17.2,4.2,8.25), Vector3(11.5,4.2,8.25), Vector3(11.5,4.2,-1.3),
		Vector3(25.125,4.2,-1.6), Vector3(25.125,2.1,-7.94), Vector3(22.875,2.1,-7.94),
		Vector3(22.875,0,-1.6), Vector3(25.3,0,-1.55), Vector3(25.3,0,8.9),
		Vector3(25.3,0,6.55), Vector3(17.2,0,6.55), Vector3(11,0,6.55),
		Vector3(-21.85,0,6.55), Vector3(-22,0,10.1)]
	for side in ["forward","reverse"]:
		var reached := 0
		for target: Vector3 in route:
			if not await walk_to(target):
				check(side + " continuous route", false, [reached, str(target), str(player.position)])
				break
			if take_photos and side == "forward" and WALK_VIEWS.has(reached):
				await photograph(reached)
			reached += 1
		if reached == route.size():
			check(side + " continuous route", true, reached)
		route.reverse()
	check("vertical movement continuous", max_step < .21, max_step)
	await push_boundary("low shutter", Vector3(-22,.02,10.0), Vector3.BACK,12)
	await push_boundary("high street glazed door", Vector3(-26,4.22,-10.25), Vector3.FORWARD,12)
	await push_boundary("loading double door", Vector3(26,.02,10.0), Vector3.BACK,12)
	await push_boundary("ground shop window", Vector3(-4,.02,10.0), Vector3.BACK,12)
	await push_boundary("upper tea window", Vector3(4,4.22,-10.20), Vector3.FORWARD,12)
	await push_boundary("upper end window", Vector3(30,4.22,5), Vector3.RIGHT,32)
	await push_boundary("atrium guard", Vector3(-4,4.22,.45), Vector3.BACK,2)
	audit_shell()
	var file := FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"physics_frames_on_route":samples,"checks":checks}, "  "))
	file.close()
	print("Store walk: ",checks.size()," checks; failed=",failed," frames=",samples)
	quit(1 if failed else 0)
