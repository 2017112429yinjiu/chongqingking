extends SceneTree

var capture := AudioEffectCapture.new()
var events := []
var room
var report := {}
var out := ""


func _initialize() -> void:
	call_deferred("run")


func listen(seconds: float) -> float:
	capture.clear_buffer()
	var peak := 0.0
	var end := Time.get_ticks_msec()+ceili(seconds*1000)
	while Time.get_ticks_msec()<end:
		await process_frame
		for v: Vector2 in capture.get_buffer(capture.get_frames_available()):
			peak=maxf(peak,maxf(absf(v.x),absf(v.y)))
	return peak


func note_source(player: AudioStreamPlayer3D) -> void:
	if is_instance_valid(player) and player.stream:
		events.append({"stream":player.stream.resource_path,"position":str(player.global_position)})


func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(OS.get_cmdline_user_args()[1])
	room.create_room()
	room.add_bots()
	room.ui.practice_role.select(1)
	room.start_match()
	room.controllers.clear()
	room.set_phase("seek",180)
	room.music.volume_db=-80
	room.view.set_physics_process(false)
	room.view.child_entered_tree.connect(func(node):
		if node is AudioStreamPlayer3D: note_source.call_deferred(node))
	capture.buffer_length=.5
	AudioServer.add_bus_effect(0,capture)
	var actor=room.actors[1]
	actor.position=Vector3(-20,0,-1.6)
	room.view.yaw=-PI/2
	await listen(.35)
	room.accept_move(1,room.serial,Vector2.UP,-PI/2,0,false,true)
	var feet: float=await listen(.63)
	room.accept_move(1,room.serial,Vector2.ZERO,-PI/2,0,false)
	var step_files:=events.map(func(e): return e.stream.get_file())
	report["footsteps"]={"peak":feet,"events":events.duplicate(true),"both_feet":step_files.has("step_l.ogg") and step_files.has("step_r.ogg")}
	await listen(.40)
	room.action("shot",-PI/2,1.4)
	var shot: float=await listen(.5)
	report["shot"]={"peak":shot,"hp":actor.hp,"stream":events.back().stream if not events.is_empty() else ""}
	await listen(.60)
	var target=room.actors.values().filter(func(a): return not a.hunter)[0]
	target.dress("suitcase",target.tint)
	target.hp=60
	target.position=actor.position+Vector3.RIGHT*1.5
	await physics_frame
	await physics_frame
	var aim: Vector3=(target.position+Vector3.UP*target.extent.y*.5-actor.position-Vector3.UP*1.63).normalized()
	room.action("shot",atan2(-aim.x,-aim.z),asin(aim.y))
	var personal: bool=room.view.hit_chime.playing and room.view.feedback.hit_left>0
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join("hit.jpg"),.93)
	# Measure the bell tail after the short, separately measured shot transient.
	await listen(.22)
	var bell: float=await listen(.32)
	report["capture"]={"bell_and_marker":personal,"bell_tail_peak":bell,"victim_hp":target.hp,"hunter_hp":actor.hp}
	var ok: bool=report.footsteps.both_feet and feet>.005 and shot>.005 and report.shot.hp==100 and personal and bell>.001 and target.hp==0 and actor.hp==100
	report["pass"]=ok
	var file:=FileAccess.open(out.path_join("audio.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(report,"  "))
	AudioServer.remove_bus_effect(0,AudioServer.get_bus_effect_count(0)-1)
	room.leave_room("QA")
	await create_timer(.25).timeout
	quit(0 if ok else 1)
