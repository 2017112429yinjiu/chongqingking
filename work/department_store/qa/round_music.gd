extends SceneTree

# Two players start with an AI. A third joins during preparation and rejoins during the finale.
var room
var label: String
var out: String
var rows := []
var first_dash := -1
var loop_test := false
var late_opening_heard := false
var opening_completed := false
var failed := false

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(label+" "+message)

func marker(name_: String) -> String:
	return out.path_join(name_+".txt")

func mark(name_: String) -> void:
	FileAccess.open(marker(name_),FileAccess.WRITE).store_line(label)

func sample() -> void:
	var player: AudioStreamPlayer = room.music
	var track := player.stream.resource_path.get_file() if player.stream else ""
	var pos := player.get_playback_position()
	var stage: String = room.phase
	rows.append({"round":room.round_no,"phase":stage,"track":track,"position":pos,
		"remaining":room.remaining,"master_peak_db":AudioServer.get_bus_peak_volume_left_db(0,0)})
	match stage:
		"hide":
			check(track=="door_almost_open.mp3" and player.playing,"opening track")
			if label=="three" and room.round_no==1:
				check(pos>5.0 and absf(pos-(room.HIDING-room.remaining))<.7,"mid-preparation join position")
				late_opening_heard=true
			else: check(pos<2.0,"new round starts the opening from its beginning")
		"seek":
			check(track=="silent_step.mp3" and player.playing and pos<2.0,"new search track starts from zero")
			if room.round_no==1: player.seek(player.stream.get_length()-.25)
		"frenzy":
			var variant: int = room.dash_variant
			var expected_track := ["final_four_note_dash.mp3","final_four_note_dash_alt.mp3"]
			var window: float=room.MASTER_FRENZY if room.early_started and room.job=="火力大师" else room.FRENZY
			var expected_pos: float = room.DASH_STARTS[variant] + window-room.remaining
			check(track==expected_track[variant] and absf(pos-expected_pos)<.6,"finale track and source position")
			if first_dash<0: first_dash=variant
			else: check(variant!=first_dash,"the two played finales must differ")
			if label=="three" and room.round_no==1:
				check(room.remaining<28,"mid-finale join")
				mark("third_heard_finale")
		"result":
			if room.result_data.hunter_win: check(track=="victory_shop_motif.mp3" and player.playing,"hunter result plays shop motif")
			else: check(track=="victory_wink.mp3" and player.playing,"hider result plays victory")
		"lobby","offline":
			check(track=="department_store_hunt.mp3" and player.playing,"menu theme in title and lobby")
	FileAccess.open(out.path_join(label+".json"),FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))

func direct_host(age: float) -> void:
	match room.phase:
		"lobby":
			if room.round_no==0 and room.names.size()==2:
				room.add_bots()
				room.start_match()
				room.controllers.clear()
		"hide":
			if room.round_no==1:
				if age>6.0 and not FileAccess.file_exists(marker("opening")): mark("opening")
			elif age>2.2:
				room.controllers.clear()
				room.remaining=.01
		"seek":
			if age>2.0:
				if room.round_no==2: room.finish_round(false,"抓捕者全部出局")
				else: room.remaining=room.FRENZY+.01
		"frenzy":
			if room.round_no==1 and age>3:
				if not FileAccess.file_exists(marker("admit_third")): mark("admit_third")
				if FileAccess.file_exists(marker("third_heard_finale")): room.finish_round(true,"全部藏方已被抓获")
			elif room.round_no==3 and age>1.3: room.remaining=.01
		"result":
			if room.round_no==1 and age>1: room.remaining=.01
			if room.round_no==3 and age>1.3: room.lobby_all("音乐走查结束")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	out=args[0]
	label=args[1]
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(args[2])
	await create_timer(.4).timeout
	sample()
	room.music.seek(room.music.stream.get_length()-.25)
	await create_timer(.85).timeout
	check(room.music.playing and room.music.get_playback_position()<2,"title loops at the end")
	var menu_playback: AudioStreamPlayback=room.music.get_stream_playback()
	if label=="host": room.create_room()
	if label=="two": room.join_room()
	check(room.music.get_stream_playback()==menu_playback,"entering lobby preserves menu playback")
	var key := ""
	var since := 0
	var sampled := false
	var victory_finished := false
	var deadline := Time.get_ticks_msec()+100000
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if label=="three" and not room.online:
			var invite: String="admit_third" if late_opening_heard else "opening"
			if FileAccess.file_exists(marker(invite)): room.join_room()
		var now := Time.get_ticks_msec()
		var current := "%d/%s"%[room.round_no,room.phase]
		if current!=key:
			key=current
			since=now
			sampled=false
		var age := (now-since)/1000.0
		if not sampled and age>.32:
			sample()
			sampled=true
		if room.round_no==1 and room.phase=="hide":
			if label=="three" and late_opening_heard and age>1:
				room.leave_room("重连测试")
			elif age>34.0 and not opening_completed:
				check(room.music.playing and room.music.stream.resource_path.ends_with("door_almost_open.mp3") and room.remaining<1.3,"opening holds until the door opens")
				rows.append({"phase":"opening_end","round":1,"remaining":room.remaining,"position":room.music.get_playback_position()})
				opening_completed=true
		if room.round_no==1 and room.phase=="seek" and age>1.4 and not loop_test:
			check(room.music.playing and room.music.get_playback_position()<3,"natural loop across the MP3 end")
			loop_test=true
		if room.round_no==2 and room.phase=="result" and age>9.5 and not victory_finished:
			check(not room.music.playing,"victory jingle finishes once")
			victory_finished=true
		if room.round_no==3 and room.phase=="lobby" and age>(1.5 if label=="host" else .7):
			check(first_dash>=0 and victory_finished and (loop_test or label=="three"),"completed music sequence")
			check(late_opening_heard if label=="three" else opening_completed,"opening reached its checkpoint")
			var summary := {"passed":not failed,"search_loop_checked":loop_test,"victory_finished_once":victory_finished,
				"full_preparation":opening_completed,"late_preparation_join":late_opening_heard}
			FileAccess.open(out.path_join(label+"_checks.json"),FileAccess.WRITE).store_string(JSON.stringify(summary,"  "))
			# Close from the host after both clients finish their lobby sample.
			if label=="host":
				while not (FileAccess.file_exists(out.path_join("two_checks.json")) and FileAccess.file_exists(out.path_join("three_checks.json"))):
					if Time.get_ticks_msec()>deadline: quit(1); return
					await physics_frame
				room.leave_room("走查结束")
			else:
				while room.online:
					if Time.get_ticks_msec()>deadline: quit(1); return
					await physics_frame
			quit(1 if failed else 0)
			return
		if label=="host": direct_host(age)
	push_error(label+" music test timed out at "+key)
	quit(1)
