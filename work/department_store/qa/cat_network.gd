extends SceneTree

# Three ENet processes watch the guest's real jump, including the host and hunter.
var room
var label: String
var out: String
var observed := {}
var peak := 0.0
var jumped := false
var sampled := false
var previous := ""
var sequence: Array=[]

func _initialize() -> void: call_deferred("run")

func fixture() -> void:
	room.start_match()
	room.offers.clear()
	for id: int in room.actors:
		var who: String=room.names[id]
		var a=room.actors[id]
		a.hunter=who=="three"
		a.job={"two":"躲猫猫专家","host":"复制专家","three":"验货员"}[who]
		a.hp=100 if a.hunter else (120 if who=="two" else 60)
		a.dress({"two":"cat","host":"stool","three":"hunter"}[who],a.tint)
		a.position=Vector3(-7.2,.01,6.35) if who=="two" else Vector3(-11 if a.hunter else -14,.01,6.35)
	for id: int in room.actors: room.send_setup(id)

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	out=args[0]
	label=args[1]
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.view.set_physics_process(false)
	room.ui.name_field.text=label
	room.room_port=int(args[2])
	if label=="host": room.create_room()
	else: room.join_room()
	var deadline:=Time.get_ticks_msec()+35000
	var started:=0
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if label=="host" and room.phase=="lobby" and room.names.size()==3: fixture()
		if label=="host" and room.phase=="hide" and room.remaining<34.25: room.set_phase("seek",180)
		if room.phase!="seek": continue
		if not started: started=Time.get_ticks_msec()
		var age: float=(Time.get_ticks_msec()-started)*.001
		var id=room.names.find_key("two")
		var a=room.actors.get(id)
		if not a or not a.cat: continue
		if label=="two":
			room.submit_move(Vector2.RIGHT if age>.65 and age<1.75 else Vector2.ZERO,0,0,false,true)
			if age>1.19 and not jumped:
				room.action("jump",0,0)
				jumped=true
		var state: String=a.cat.player.assigned_animation
		observed[state]=true
		if state!=previous:
			sequence.append(state)
			previous=state
		peak=maxf(peak,a.position.y)
		if age>3 and not sampled:
			var ok: bool=peak>1.30 and a.cat.rig.get_bone_count()==32 and a.hp==120
			for key in ["Run","Launch","Flight","Reach","Land","Idle"]: ok=ok and observed.has(key)
			var report={"ok":ok,"observer":label,"peer_cat":id,"sequence":sequence,"peak":peak,"health":a.hp}
			FileAccess.open(out.path_join(label+".json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
			sampled=true
			if not ok: push_error(str(report)); quit(1); return
		if sampled:
			if not (FileAccess.file_exists(out.path_join("host.json")) and FileAccess.file_exists(out.path_join("two.json")) and FileAccess.file_exists(out.path_join("three.json"))): continue
			# Give every process time to sample before closing its network peer.
			await create_timer(.5).timeout
			room.leave_room("")
			room.queue_free()
			await create_timer(.35).timeout
			quit()
			return
	push_error("No complete ENet cat jump for "+label)
	quit(1)
