extends SceneTree

# Two matches of the same three clients. The early listener is the host in round
# one and a guest in round two. Only the wait before the 45-second cue is skipped.
var room
var out: String
var label: String
var failed := false
var rows := []
var last_round := 0
var ready := false
var issued := false
var copied := false
var early := false
var global := false
var result := false
var early_playback: AudioStreamPlayback
var first_variant := -1

func _initialize() -> void: call_deferred("run")

func report(key: String, ok: bool, details: Variant=null) -> void:
	rows.append({"round":room.round_no,"check":key,"passed":ok,"detail":details})
	if not ok:
		failed=true
		push_error(label+" "+key+" "+str(details))
	FileAccess.open(out.path_join(label+".json"),FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))

func marker(key: String, who: String) -> String:
	return out.path_join("%d-%s-%s.txt"%[room.round_no,key,who])

func mark(key: String) -> void:
	FileAccess.open(marker(key,label),FileAccess.WRITE).store_line("ok")

func everyone(key: String) -> bool:
	for who in ["host","two","three"]:
		if not FileAccess.file_exists(marker(key,who)): return false
	return true

func role_for(who: String) -> String:
	var master := "host" if room.round_no==1 else "two"
	if who==master: return "火力大师"
	return "复制专家" if who=="three" else "模型专家"

func configure() -> void:
	room.offers.clear()
	for id: int in room.actors:
		var actor=room.actors[id]
		actor.job=role_for(room.names[id])
		actor.hunter=actor.job=="火力大师"
		actor.hp=100 if actor.hunter else 60
		actor.dress("hunter" if actor.hunter else "stool",actor.tint)
		actor.position=Vector3(10.3,8.41,.65) if actor.hunter else Vector3(10.3 if actor.job=="复制专家" else 12.1,8.41,4.25)
	for id: int in room.actors: room.send_setup(id)

func music_check(at_global: bool) -> void:
	var master: bool=room.job=="火力大师"
	var dash: bool=at_global or master
	var track: AudioStream=room.DASH_TRACKS[room.dash_variant] if dash else room.SILENT_STEP
	var position: float=room.music.get_playback_position()
	var base: float=room.DASH_STARTS[room.dash_variant]
	var expected: float=base+(45.0 if master else 30.0)-room.remaining
	var info:={"remaining":room.remaining,"track":room.music.stream.resource_path.get_file(),"position":position,"variant":room.dash_variant}
	report("global cue" if at_global else "personal cue",room.music.playing and room.music.stream==track and (not dash or absf(position-expected)<.85),info)
	if at_global:
		report("playhead continuity at 30", (room.music.get_stream_playback()==early_playback)==master)
		if room.round_no==1: first_variant=room.dash_variant
		else: report("other arrangement in round two",room.dash_variant!=first_variant)
	else: early_playback=room.music.get_stream_playback()

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	out=args[0]
	label=args[1]
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(args[2])
	room.ui.name_field.text=label
	if label=="host": room.create_room()
	else: room.join_room()
	var deadline:=Time.get_ticks_msec()+102000
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if label=="host" and room.phase=="lobby" and room.names.size()==3 and room.round_no==0:
			room.start_match()
			configure()
		if last_round!=room.round_no:
			last_round=room.round_no
			ready=false
			issued=false
			early=false
			global=false
			result=false
			copied=false
		if room.phase=="hide" and room.remaining<34.5 and room.job==role_for(label):
			if not ready:
				report("private assignment",room.job==role_for(label),room.job)
				report("clean start",room.copies.is_empty())
				ready=true
				mark("ready")
			if not issued and everyone("ready"):
				if room.job!="火力大师": room.action("skill",0,0)
				issued=true
			if issued and not copied and room.copies.size()==1:
				var own=room.actors.get(room.multiplayer.get_unique_id())
				if own and (room.job!="模型专家" or own.form!="stool"):
					var node=room.copies.values()[0]
					report("replicated prop copy",node.form=="stool",[node.form,str(node.position),room.store.layout.round_seed])
					if room.job=="模型专家": report("remote transformation",own.used and own.form!="stool",own.form)
					copied=true
					mark("copy")
			if label=="host" and everyone("copy"): room.remaining=.001
		if room.phase=="seek":
			if label=="host" and room.remaining>46: room.remaining=45.7
			if not early and room.early_started and room.remaining<44.4:
				music_check(false)
				early=true
		if room.phase=="frenzy" and not global and room.remaining<29.35:
			music_check(true)
			report("personal cue observed before global",early)
			global=true
			mark("finale")
		if label=="host" and room.phase=="frenzy" and everyone("finale"): room.remaining=.002
		if room.phase=="result":
			if not result and room.remaining<9.7:
				report("result reset and victory music",room.copies.is_empty() and room.music.stream.resource_path.ends_with("victory_wink.mp3"))
				mark("done")
				result=true
			if everyone("done"):
				if last_round==1 and label=="host":
					room.begin_round()
					configure()
				elif last_round==2:
					if label=="host": await create_timer(.6).timeout
					quit(1 if failed else 0)
					return
	report("test timed out",false,room.phase)
	quit(1)
