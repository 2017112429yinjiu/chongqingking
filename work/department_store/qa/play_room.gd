extends SceneTree

var room
var output: String
var label_name: String
var mode: String
var stage_key := ""
var epoch := -1
var log_rows := []
var last_action := 0.0
var clock := 0.0
var captures := {}
var result_seen := 0
var hider_moved := false
var use_graphics := false
var ink_sent := false
var skill_sent := false
var start_position := Vector3.ZERO
var opening_cards := {}
var confirmed_pick := 0
var observed_fx := {}


func _initialize() -> void:
	call_deferred("run")


func save_log() -> void:
	var file := FileAccess.open(output.path_join(label_name+".json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(log_rows,"  "))


func record(kind: String, value: Variant) -> void:
	log_rows.append({"event":kind,"round":room.round_no,"data":value})
	save_log()


func photo(key: String) -> void:
	if not use_graphics or captures.has(key): return
	captures[key]=true
	for i in 4: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(output.path_join(label_name+"_"+key+".jpg"),.92)


func stick(world_direction: Vector3) -> void:
	var axis := world_direction.rotated(Vector3.UP,-room.view.yaw)
	for pair in [["walk_left",-axis.x],["walk_right",axis.x],["walk_forward",-axis.z],["walk_back",axis.z]]:
		if pair[1]>.005: Input.action_press(pair[0],pair[1])
		else: Input.action_release(pair[0])


func walk_toward(me, goal: Vector3) -> bool:
	var d: Vector3 = goal-me.position
	d.y = 0
	if d.length()<.22:
		stick(Vector3.ZERO)
		return true
	stick(d.normalized())
	return false


func aim(me,target: Vector3) -> void:
	var d: Vector3 = (target-me.position-Vector3.UP*1.63).normalized()
	room.view.yaw = atan2(-d.x,-d.z)
	room.view.pitch = asin(d.y)


func click_fire() -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = Vector2(600,360)
	e.pressed = true
	Input.parse_input_event(e)
	var release=e.duplicate()
	release.pressed=false
	Input.parse_input_event(release)


func press_key(code: Key) -> void:
	var event := InputEventKey.new()
	event.keycode=code
	event.physical_keycode=code
	event.pressed=true
	root.push_input(event,true)
	event=event.duplicate()
	event.pressed=false
	root.push_input(event,true)


func settled_articles() -> Dictionary:
	var found := {}
	for a in room.actors.values():
		if a.hunter or not a.locked: continue
		var p: Vector3=a.position if room.hosted else a.target_position
		found[str(a.peer_id)]=[a.form,snappedf(p.x,.01),snappedf(p.y,.01),snappedf(p.z,.01)]
	return found


func actual_layout(pool: String = "") -> String:
	var transforms := []
	for entry in room.store.layout.placements:
		if not pool.is_empty() and entry.pool!=pool and not str(entry.pool).begins_with(pool+"_"): continue
		var body: StaticBody3D = room.store.layout.poses[entry.object]
		transforms.append([entry.object,body.global_position,roundi(body.rotation_degrees.y),body.visible,body.collision_layer])
	return JSON.stringify(transforms).sha256_text()


func play(delta: float) -> void:
	clock+=delta
	for kind in ["sense","capture"]:
		var active: bool=room.view.feedback.sense_left>0 if kind=="sense" else room.view.feedback.hit_left>0 and room.view.hit_chime.playing
		if active: record_fx(kind)
	var key: String = str(room.serial)+"/"+room.phase
	if key!=stage_key:
		stage_key=key
		record("phase",[room.phase,room.remaining])
	if epoch!=room.serial and room.phase in ["sync","hide","seek"]:
		epoch=room.serial
		hider_moved=false
		ink_sent=false
		skill_sent=false
		last_action=-5
		record("deal",{"hunter":room.own_hunter,"job":room.job,"form":room.own_form,"body_paint_only":true,"hunt_feedback":true,
			"seed":room.store.layout.round_seed,"store_plan":room.store.layout.arrangement_index(room.store.layout.round_seed),
			"ground_stock":actual_layout("ground_stock"),"disguise_stock":actual_layout("disguise_stock"),"actual":actual_layout(),
			"manifest":JSON.stringify(room.store.layout.placements).sha256_text()})
	if room.phase=="result" and result_seen!=room.round_no:
		result_seen=room.round_no
		record("score",room.result_data)
		var skins: Dictionary={}
		for id in room.ink_cache:
			var figure=room.actors[id]
			skins[str(id)]=[figure.form,figure.strokes.size(),var_to_bytes(figure.strokes).hex_encode().sha256_text()]
		record("skins",skins)
		photo("score"+str(room.round_no))
	if room.phase not in ["hide","seek","frenzy"]: return
	if room.phase=="hide" and not room.own_cards.is_empty():
		if not opening_cards.has(room.serial):
			opening_cards[room.serial]=room.own_cards.cards.duplicate()
			room.request_pick(1,true)
		elif room.own_cards.spent[1] and confirmed_pick!=room.serial:
			confirmed_pick=room.serial
			record("pick",{"initial":opening_cards[room.serial],"after":room.own_cards.cards.duplicate(),"chosen":room.own_cards.cards[1]})
			room.request_pick(1,false)
		return
	var me=room.actors.get(room.multiplayer.get_unique_id())
	if not me: return
	if room.round_no==1 and room.phase=="hide" and me.locked:
		if room.remaining<23 and not captures.has("detach"):
			press_key(KEY_Q)
			press_key(KEY_V)
			captures.detach=true
		if room.remaining<17 and not captures.has("eyes"):
			captures.eyes=true
			record("eyes",{"id":str(me.peer_id),"detached":room.view.spirit.visible,
				"distance":me.position.distance_to(room.view.eye.position),"bodies":settled_articles()})
			press_key(KEY_Q)
	if room.round_no==1 and room.phase=="seek" and not captures.has("opened"):
		var bodies:=settled_articles()
		if bodies.size()==2:
			captures.opened=true
			record("opened",bodies)
	var ink_count := 0
	for stroke_set in room.ink_cache.values(): ink_count+=stroke_set.size()
	var ink_key := "ink_%d_%d" % [room.round_no,ink_count]
	if ink_count>0 and not captures.has(ink_key):
		captures[ink_key]=true
		record("ink",ink_count)
	if me.used and not captures.has("skill"+str(room.round_no)):
		captures["skill"+str(room.round_no)]=true
		record("skill",[room.job,me.form,str(start_position),str(me.position)])
	var hp_key := "hp%d_%d" % [room.round_no,me.hp]
	if not captures.has(hp_key):
		captures[hp_key]=true
		record("hp",me.hp)
	if not room.own_hunter:
		if not me.locked and room.phase=="hide" and not skill_sent:
			var ids: Array = room.names.keys()
			ids.sort()
			var n := ids.find(me.peer_id)
			if walk_toward(me,Vector3(-20.8+n*.85,0,8.05+n*.23)) and clock-last_action>.55:
				room.action("settle",room.view.yaw,room.view.pitch)
				last_action=clock
		elif me.locked and not hider_moved:
			hider_moved=true
			record("settled",str(me.position))
			photo("prop"+str(room.round_no))
		if me.locked and not ink_sent:
			room.paint(PackedVector2Array([Vector2(.18,.65),Vector2(.45,.44),Vector2(.80,.44)]),preload("res://paint_pad.gd").PALETTE[1])
			ink_sent=true
		if room.round_no in [2,3] and room.phase=="hide" and me.locked and ink_sent and not skill_sent:
			start_position=me.position
			room.action("skill",room.view.yaw,room.view.pitch)
			skill_sent=true
		var body_key: String="painted_body_%d"%room.serial
		if me.form=="mini" and me.locked and not captures.has(body_key):
			captures[body_key]=true
			room.paint(PackedVector2Array([Vector2(.16,.4),Vector2(.66,.55)]),Color("#388874"))
			record("body_ink",me.peer_id)
		return
	if room.phase=="hide":
		if not captures.has("locked_gun"+str(room.round_no)):
			captures["locked_gun"+str(room.round_no)]=true
			click_fire()
		if room.remaining<33: photo("booth"+str(room.round_no))
		return
	if me.hp<=0: return
	var ready := walk_toward(me,Vector3(-23.35,0,8.28))
	if not ready or clock-last_action<1.12: return
	if room.round_no==3:
		# A late miss must cost zero HP. Let the production clock expire.
		if room.phase=="frenzy" and not captures.has("late_miss"):
			captures["late_miss"]=true
			room.view.pitch=1.25
			click_fire()
			record("late_miss",me.hp)
		return
	if me.ammo+me.reserve==me.SHELLS or room.round_no==2:
		room.view.pitch=1.25
		click_fire()
	else:
		for a in room.actors.values():
			if not a.hunter and a.hp>0:
				aim(me,a.position+Vector3.UP*a.extent.y*.51)
				click_fire()
				photo("search"+str(room.round_no))
				break
	last_action=clock


func record_fx(kind: String) -> void:
	var key: String = "%d/%s" % [room.serial,kind]
	if observed_fx.has(key): return
	observed_fx[key]=true
	record("hunt_fx",kind)


func spatial_source(p: AudioStreamPlayer3D) -> void:
	if is_instance_valid(p) and p.stream: record_fx(p.stream.resource_path.get_file())


func run() -> void:
	var args := OS.get_cmdline_user_args()
	output=args[0]
	label_name=args[1]
	mode=args[3]
	use_graphics=DisplayServer.get_name()!="headless"
	DirAccess.make_dir_recursive_absolute(output)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.view.child_entered_tree.connect(func(n):
		if n is AudioStreamPlayer3D: spatial_source.call_deferred(n))
	room.room_port=int(args[2])
	room.ui.name_field.text={"host":"阿渝","two":"小林","three":"阿青"}[label_name]
	if label_name=="host": room.ui.host_button.pressed.emit()
	else: room.ui.join_button.pressed.emit()
	var started := false
	var dropped := false
	var saw_cancel := false
	var deadline := Time.get_ticks_msec()+int(args[4])*1000
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if mode=="drop":
			if room.phase=="lobby" and room.names.size()==2 and room_message_cancelled():
				if not saw_cancel:
					record("voided",room.ui.start_button.disabled)
					saw_cancel=true
					started=false
			if label_name=="three" and room.phase=="hide" and not dropped:
				dropped=true
				room.ui.leave_pressed.emit()
				await create_timer(1.0).timeout
				room.ui.join_button.pressed.emit()
				saw_cancel=true
			if saw_cancel and room.serial>=2 and room.phase=="hide":
				record("rejoined",actual_layout())
				await create_timer(1.0).timeout
				await stop_room()
				return
		if label_name=="host" and room.phase=="lobby" and room.names.size()==3 and not started:
			started=true
			await photo("lobby")
			room.ui.start_button.pressed.emit()
		play(root.get_physics_process_delta_time())
		var done: bool = (mode=="short" and room.round_no==2 and room.phase=="hide") or (mode=="full" and result_seen==4 and room.phase=="lobby")
		if done:
			record("complete",true)
			# Leave time for the other processes to receive the last transition.
			await create_timer(1.0).timeout
			await stop_room()
			return
	record("timeout",room.phase)
	quit(1)


func stop_room() -> void:
	room.queue_free()
	# Leave the mixer time to release the title music on the final lobby frame.
	await create_timer(.45,true,false,true).timeout
	quit()


func room_message_cancelled() -> bool:
	return room.room_message.contains("作废")
