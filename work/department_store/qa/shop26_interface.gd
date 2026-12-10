extends SceneTree
var room
var out: String
var checks: Dictionary={}
var cam:=Camera3D.new()

func _initialize() -> void: call_deferred("run")

func frames(n: int) -> void:
	for i in n: await physics_frame

func photo(label: String) -> void:
	for i in 4: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.93)

func key(code: Key,pressed: bool) -> void:
	var k:=InputEventKey.new()
	k.physical_keycode=code
	k.pressed=pressed
	Input.parse_input_event(k)
	await frames(2)

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=25486
	room.create_room()
	room.add_bots()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="火力大师": room.ui.practice_role.select(i)
	room.start_match()
	room.controllers.clear()
	var actor=room.actors[1]
	var other=room.actors.values().filter(func(a): return not a.hunter)[0]
	room.view.set_physics_process(false)
	await frames(8)
	checks["automatic role card"]=room.view.desk.guide.visible and room.view.desk.binding.text.contains("F")
	await photo("assignment")
	await key(KEY_H,true)
	await key(KEY_H,false)
	checks["H dismisses"]=not room.view.desk.guide.visible
	room.set_phase("seek",228)
	actor.position=Vector3(-9.5,.015,6.35)
	other.position=actor.position+Vector3.RIGHT*1.7
	await frames(4)
	for i in 90:
		room.accept_move(1,room.serial,Vector2.RIGHT if i<45 else Vector2.LEFT,0,0,false)
		await physics_frame
	checks["moving hunter earns nearby points"]=actor.close_points>0
	for i in 2: room.accept_action(other.peer_id,room.serial,"whistle",0,0)
	await frames(18)
	await key(KEY_TAB,true)
	checks["tab shows every participant"]=room.view.desk.board.visible and room.view.desk.shown_rows.size()==3
	checks["whistle changes live leader"]=room.view.desk.shown_rows[0][0]==other.peer_id
	await photo("ranking")
	await key(KEY_TAB,false)
	checks["release tab closes board"]=not room.view.desk.board.visible
	room.accept_action(1,room.serial,"shot",0,1.1)
	room.accept_action(1,room.serial,"skill",0,0)
	checks["master reload uses one reserve and enters cooldown"]=actor.ammo==6 and actor.reserve==29 and actor.skill_left>17
	actor.cooldown=0
	room.accept_action(1,room.serial,"shot",0,1.1)
	room.accept_action(1,room.serial,"skill",0,0)
	checks["master cannot repeat inside cooldown"]=actor.ammo==5
	room.accept_action(1,room.serial,"reload",0,0)
	await frames(54)
	await photo("reload")
	await frames(90)
	room.add_child(cam)
	cam.current=true
	cam.fov=34
	room.view.set_process(false)
	room.view.marker_tool.hide()
	room.ui.hide()
	actor.visual.show()
	actor.yaw=0
	actor.pitch=.07
	cam.position=actor.position+Vector3(2.35,1.20,-2.52)
	cam.look_at(actor.position+Vector3.UP*.91)
	await photo("hunter-ready")
	room.accept_action(1,room.serial,"shot",0,.12)
	await photo("hunter-fire")
	cam.current=false
	room.view.eye.current=true
	room.view.set_process(true)
	room.ui.show()
	await frames(5)
	other.job="伪装师"
	other.dress("mini",Color.WHITE)
	other.locked=true
	other.position=Vector3(-8,.9,6.35)
	room.accept_action(other.peer_id,room.serial,"pose",0,0)
	room.accept_action(other.peer_id,room.serial,"pose",0,0)
	checks["prone hitbox matches horizontal silhouette"]=other.pose==2 and other.extent.z>other.extent.y*3
	var h: float=other.position.y
	await frames(36)
	checks["air lock holds height"]=absf(other.position.y-h)<.001
	room.accept_action(other.peer_id,room.serial,"settle",0,0)
	await frames(12)
	checks["release resumes fall"]=other.position.y<h-.05
	room.leave_room("")
	room.create_room()
	room.add_bots()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="伪装师": room.ui.practice_role.select(i)
	room.start_match()
	room.controllers.clear()
	room.view.set_physics_process(false)
	await frames(3)
	await photo("hider-assignment")
	room.request_pick(0,false)
	room.set_phase("seek",201)
	var painter=room.actors[1]
	painter.position=Vector3(-8,.02,6.35)
	await frames(8)
	room.action("skill",0,0)
	room.action("settle",0,0)
	await key(KEY_P,true)
	await key(KEY_P,false)
	checks["P opens painter workbench"]=room.view.paused and room.view.paint_tools.visible and room.view.swatch_view.texture!=null
	room.view.pose_button.pressed.emit()
	await frames(2)
	checks["workbench button changes pose"]=painter.pose==1
	var sample:=InputEventMouseButton.new()
	sample.pressed=true
	sample.button_index=MOUSE_BUTTON_LEFT
	sample.position=room.view.swatch_view.size*Vector2(.42,.54)
	room.view.swatch_view.gui_input.emit(sample)
	var expected: Color=room.view.swatch_image.get_pixelv(Vector2i(Vector2(.42,.54)*Vector2(room.view.swatch_image.get_size())))
	checks["scene sampling selects visible pixel"]=room.view.pad.pen.is_equal_approx(expected)
	room.view.pad.completed.emit(PackedVector2Array([Vector2(.15,.52),Vector2(.75,.56)]))
	checks["sampled ink appears on body"]=not painter.strokes.is_empty() and painter.strokes[-1][0].is_equal_approx(expected)
	room.view.desk.guide.hide()
	await photo("painter")
	FileAccess.open(out.path_join("interface.json"),FileAccess.WRITE).store_string(JSON.stringify(checks,"  "))
	room.leave_room("")
	quit(1 if false in checks.values() else 0)

