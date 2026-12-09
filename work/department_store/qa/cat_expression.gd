extends SceneTree

var room
var cat
var camera: Camera3D
var out: String
var frames: String
var baseline:=false

func _initialize() -> void: call_deferred("run")

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	out=args[0]
	frames=args[1]
	baseline="--before" in args
	DirAccess.make_dir_recursive_absolute(out)
	DirAccess.make_dir_recursive_absolute(frames)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=25298
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="躲猫猫专家": room.ui.practice_role.select(i)
	room.ui.start_button.pressed.emit()
	room.controllers.clear()
	room.view.set_physics_process(false)
	room.store.layout.start_round(1205)
	room.set_phase("seek",240)
	room.ui.hide()
	var a=room.actors[1]
	a.position=Vector3(-7.2,.01,6.35)
	a.facing=0
	cat=a.cat
	camera=Camera3D.new()
	room.add_child(camera)
	camera.near=.015
	camera.fov=32
	camera.current=true
	var look:=Vector3(-7.2,.315,6.35-.281)
	camera.position=look+Vector3(.135,.035,-.455)
	camera.look_at(look)
	var blink_seen:=false
	var reopened:=false
	var left:=0.0
	var right:=0.0
	for i in 360:
		var yaw:=0.0
		if i>=54 and i<146: yaw=.70
		elif i>=156 and i<258: yaw=-.65
		room.accept_move(1,room.serial,Vector2.ZERO,yaw,.06,false)
		await physics_frame
		await RenderingServer.frame_post_draw
		var shot: String={30:"portrait",100:"look-left",203:"look-right"}.get(i,"")
		if not baseline:
			var blink: float=cat.lids.get_blend_shape_value(cat.closed_shape)
			if blink>.88 and not blink_seen:
				shot="blink"
				blink_seen=true
			if blink_seen and blink<.015: reopened=true
			if i==100: left=cat.expression.gaze.x
			if i==203: right=cat.expression.gaze.x
		if shot!="" or i%2==0:
			var im:=root.get_texture().get_image()
			if shot!="": im.save_jpg(out.path_join(shot+".jpg"),.94)
			if i%2==0: im.save_jpg(frames.path_join("%04d.jpg"%(i/2)),.92)
	if not baseline:
		var ok: bool=left*right<0 and absf(left-right)>.10 and reopened
		var report:={"both_gaze_directions":[left,right],"closed_and_reopened":reopened,"ok":ok}
		FileAccess.open(out.path_join("eyes.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
		print(report)
		if not ok: quit(1); return
	room.leave_room("")
	room.queue_free()
	await create_timer(.25).timeout
	quit()
