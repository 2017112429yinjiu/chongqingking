extends SceneTree

# Run against a source project or an extracted Windows PCK. The same test
# can drive one host, or a host and a separately connected real ENet client.
var room
var mode: String
var out: String
var rows := []
var last_round := 0
var rounds_to_play := 1
var initial := {}
var max_walk := {}
var settled := {}
var tagged := false
var blind_moved := false
var seen_frames := false
var bot_damage := 0
var limit := 0


func _initialize() -> void:
	call_deferred("run")


func fail(message: String) -> void:
	push_error(message)
	quit(1)


func finish_test() -> void:
	# A fixed-fps simulation can reach the exit before the audio mixing thread
	# has released its final footsteps and victory music.
	room.queue_free()
	await process_frame
	await process_frame
	var deadline:=Time.get_ticks_msec()+350
	while Time.get_ticks_msec()<deadline:
		OS.delay_msec(8)
		await process_frame
	quit(0)


func run() -> void:
	var args := OS.get_cmdline_user_args()
	out=args[0]
	mode=args[1]
	room=load("res://private_room.tscn").instantiate()
	root.add_child(room)
	await physics_frame
	room.room_port=int(args[2])
	limit=Time.get_ticks_msec()+210000
	if mode=="guest":
		room.ui.join_button.pressed.emit()
	else:
		room.ui.host_button.pressed.emit()
		if not room.hosted: return fail("Host could not open")
		if mode=="menu":
			room.ui.add_bot_button.pressed.emit()
			for i in 5: await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(out.path_join("lobby.jpg"),.9)
			await finish_test()
			return
		if mode!="mixed":
			room.ui.add_bot_button.pressed.emit()
			if room.names.size()!=3: return fail("Single-host fill did not make three")
			for i in 15: room.add_bots()
			if room.names.size()!=16 or not room.ui.add_bot_button.disabled: return fail("Room capacity")
			if mode!="full":
				for i in 14: room.remove_bot()
				room.ui.add_bot_button.pressed.emit()
			room.ui.practice_role.select(1 if mode=="hunt" else 2)
			rounds_to_play=4 if mode=="hunt" else 1
			room.store.layout.start_round(1205)
			seed(7309 if mode=="hunt" else 8162)
			room.ui.start_button.pressed.emit()
	while true:
		await physics_frame
		if Time.get_ticks_msec()>limit: return fail("Timed out in "+room.phase)
		if mode=="mixed" and room.phase=="lobby" and room.names.size()==2:
			room.ui.add_bot_button.pressed.emit()
			if room.ui.practice_role.visible: return fail("Practice override available to multiplayer")
			room.ui.start_button.pressed.emit()
		if room.phase not in ["hide","seek","frenzy","result"]: continue
		if room.round_no!=last_round:
			last_round=room.round_no
			initial.clear()
			max_walk.clear()
			settled.clear()
			tagged=false
			bot_damage=0
			rows.append({"round":last_round,"seed":room.store.layout.round_seed,
				"layout":JSON.stringify(room.store.layout.placements).sha256_text(),"human_hunter":room.own_hunter})
		if mode!="guest" and room.phase!="result":
			for id: int in room.controllers:
				var a=room.actors[id]
				if not initial.has(id): initial[id]=a.position
				var distance: float=initial[id].distance_to(a.position)
				max_walk[id]=maxf(max_walk.get(id,0),distance)
				if a.hunter and room.phase=="hide" and distance>.12: blind_moved=true
				if a.locked and not settled.has(id):
					var bay: Dictionary=room.controllers[id].bay
					settled[id]={"form":a.form,"position":str(a.position),
						"matching_slot":not bay.is_empty() and a.position.distance_to(bay.point)<.18,"phase":room.phase}
				if a.hunter:
					tagged=tagged or a.points>0 or a.hp<100 or a.cooldown>.01
					bot_damage=maxi(bot_damage,int(a.points))
		elif mode=="guest" and room.phase in ["seek","frenzy"] and room.actors.has(-1):
			seen_frames=true
		if room.phase!="result": continue
		if rows.back().has("scores"): continue
		var scores: Array=room.result_data.lines
		var count := 16 if mode=="full" else 3
		if scores.size()!=count or scores.filter(func(s): return s.hunter).size()!=maxi(1,count/4): return fail("Incorrect round roster")
		rows.back().merge({"scores":scores,"max_walk":max_walk.duplicate(),"settled":settled.duplicate(true),
			"tagged":tagged,"bot_hit_points":bot_damage,"guest_bot_frames":seen_frames,"reason":room.result_data.reason})
		print(mode," round ",last_round,": ",rows.back())
		var f:=FileAccess.open(out.path_join(mode+".json"),FileAccess.WRITE)
		f.store_string(JSON.stringify(rows,"  "))
		f.close()
		if blind_moved: return fail("Hunter left before search")
		if mode=="guest" and not seen_frames: return fail("Client did not receive bot frames")
		if mode in ["hunt","hide"] and last_round==1:
			if room.own_hunter!=(mode=="hunt"): return fail("Practice role override")
			if max_walk.values().min()<3: return fail("Bot did not move")
			if mode=="hunt":
				for id: int in room.controllers:
					if room.actors[id].job=="躲猫猫专家": continue
					if not settled.has(id) or not settled[id].matching_slot or settled[id].phase!="hide":
						return fail("First-round prop hider did not reach matching stock within preparation")
			if mode=="hide" and not tagged: return fail("AI hunter never searched with the tagger")
		if last_round>=rounds_to_play:
			if mode=="mixed":
				while not FileAccess.file_exists(out.path_join("guest.json")) and Time.get_ticks_msec()<limit:
					await physics_frame
			if mode=="hunt":
				while room.phase=="result": await physics_frame
				if room.phase!="lobby" or room.names.size()!=3: return fail("Four-round return to room")
			await finish_test()
			return
