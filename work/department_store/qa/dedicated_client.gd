extends SceneTree

# Run with the unmodified, released Windows client pack against a separate host.
func _initialize() -> void:
	call_deferred("play")

func play() -> void:
	var args:=OS.get_cmdline_user_args()
	var label:=args[0]
	var minimum_bots:=int(args[1])
	var out:=args[2]
	var port:=int(args[3])
	var target:=args[4] if args.size()>4 else "127.0.0.1"
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	var room=current_scene
	room.room_port=port
	room.ui.name_field.text=label
	room.ui.address.text=target
	room.view.set_physics_process(false)
	room.join_room()
	# The cloud server uses real time, the local smoke test accelerates rounds.
	var deadline:=Time.get_ticks_msec()+(380000 if args.size()>4 else 120000)
	var prepare:=false
	var hunt:=false
	var settled:=false
	var seed_used:=0
	var roles:=0
	var real_count:=0
	var bot_count:=0
	var score_delta:=false
	var whistled:=false
	var moved:=false
	var initial:=Vector3.ZERO
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if not room.online:
			print("%s disconnected: %s" % [label,room.room_message])
			break
		if room.phase=="hide":
			if not prepare: print("%s joined round %d, layout %d" % [label,room.serial,room.store.layout.round_seed])
			prepare=true
			seed_used=room.store.layout.round_seed
			roles=room.names.size()
			real_count=room.names.keys().filter(func(id): return id>1).size()
			bot_count=room.names.keys().filter(func(id): return id<0).size()
			if not room.own_cards.is_empty(): room.request_pick(0,false)
		if room.phase in ["seek","frenzy"]:
			if not hunt: print("%s started search" % label)
			hunt=true
			var actor=room.actors.get(room.multiplayer.get_unique_id())
			if actor and actor.hp>0:
				if initial==Vector3.ZERO: initial=actor.position
				var walk: Vector2=[Vector2.LEFT,Vector2.UP,Vector2.RIGHT,Vector2.DOWN][int((240-room.remaining)/3)%4]
				room.submit_move(walk,0,0,false,true)
				moved=moved or actor.position.distance_to(initial)>.15
				if not actor.hunter and not whistled:
					room.action("whistle",0,0)
					whistled=true
				score_delta=score_delta or actor.whistle_points>=5
		if room.phase=="result" and room.result_data.get("round")==1:
			settled=true
			break
	var ok: bool=prepare and hunt and settled and roles==3 and not room.names.has(1) and bot_count==minimum_bots and (not whistled or score_delta)
	var result:={"label":label,"ready":prepare,"in_search":hunt,"result":settled,"players":real_count,"bots":bot_count,"has_phantom_host":room.names.has(1),"seed":seed_used,"roster":roles,"whistled":whistled,"got_whistle_points":score_delta,"movement_seen":moved,"ok":ok}
	FileAccess.open(out.path_join(label+".json"),FileAccess.WRITE).store_string(JSON.stringify(result,"  "))
	room.leave_room("")
	room.queue_free()
	await create_timer(.6).timeout
	quit(0 if ok else 1)
