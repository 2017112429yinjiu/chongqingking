extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	var room=current_scene
	room.room_port=25812
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	room.ui.practice_role.select(1)
	room.ui.start_button.pressed.emit()
	for frame in 6: await physics_frame
	var me=room.actors[1]
	# The host's actual hunter body and camera on a straight, clear aisle.
	assert(me.hunter)
	room.set_phase("seek",150)
	me.position=Vector3(18.8,8.41,3.03)
	room.view.yaw=PI/2
	Input.action_press("walk_forward")
	for frame in 15: await physics_frame
	var last: Vector3=room.view.eye.position
	var sample=[]
	for frame in 120:
		await RenderingServer.frame_post_draw
		var now: Vector3=room.view.eye.position
		sample.append(last.x-now.x)
		last=now
	Input.action_release("walk_forward")
	var stationary:=0
	var travel:=0.
	for dx: float in sample:
		if absf(dx)<.0001: stationary+=1
		travel+=dx
	var note={"stationary":stationary,"travel_metres":travel,"frames":sample.size(),"metres_per_frame":sample}
	var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	f.store_string(JSON.stringify(note))
	f.close()
	quit(0 if stationary<8 and travel>2.8 else 1)
