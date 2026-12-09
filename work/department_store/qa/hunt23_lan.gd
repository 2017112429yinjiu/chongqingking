extends SceneTree

# Drive three actual room clients for a full 45+240 game seconds.
var room
var label: String
var out: String
var prep:=false
var opening:=false
var heard:=false
var spent:=false
var empty:=false
var early:=false
var global:=false
var cat_peak:=0.0
var pressed:=0
var calls:=0
var shots:=0
var shot_at:=0.0
var gap_at_master:=false
var job_at_start: String

func _initialize() -> void: call_deferred("run")

func fixture() -> void:
	room.start_match()
	room.offers.clear()
	for id: int in room.actors:
		var who: String=room.names[id]
		var a=room.actors[id]
		a.hunter=who=="three"
		a.job={"two":"躲猫猫专家","host":"复制专家","three":"火力大师"}[who]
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
	room.room_port=int(args[2])
	room.ui.name_field.text=label
	if label=="host": room.create_room()
	else: room.join_room()
	var deadline:=Time.get_ticks_msec()+int(args[4])*1000
	while Time.get_ticks_msec()<deadline:
		await physics_frame
		if label=="host" and room.phase=="lobby" and room.names.size()==3: fixture()
		if room.phase=="hide":
			prep=prep or room.remaining>43
			continue
		if room.phase=="result": break
		if room.phase not in ["seek","frenzy"]: continue
		var c=room.actors.get(room.names.find_key("two"))
		var h=room.actors.get(room.names.find_key("three"))
		if not c or not h: continue
		job_at_start=room.job
		opening=opening or room.remaining>238
		var age: float=240-room.remaining
		if label=="two":
			if (calls==0 and age>1) or (calls==1 and age>23):
				room.action("whistle",0,0)
				room.action("whistle",0,0)
				calls+=1
			if (pressed==0 and age>4) or (pressed==1 and age>4.32):
				room.action("jump",0,0)
				pressed+=1
		if label=="three" and age>shot_at+1.5 and shots<12:
			room.action("shot",0,1.3)
			shots+=1
			shot_at=age
		for node in room.view.get_children():
			if node is AudioStreamPlayer3D and node.stream==room.view.SOUNDS[3] and node.max_distance==28: heard=true
		spent=spent or (h.ammo>0 and h.ammo<12 and h.hp==100)
		empty=empty or (h.ammo==0 and not h.gun_out and room.remaining>46)
		if room.phase=="seek" and room.remaining<44 and room.remaining>31:
			early=early or (h.ammo==0 and h.gun_out)
			gap_at_master=gap_at_master or room.ui.reticle.frenzy==(label=="three")
		if room.phase=="frenzy" and room.remaining>27:
			global=global or (h.gun_out and h.hp==100)
		cat_peak=maxf(cat_peak,c.position.y)
	var row: Dictionary={}
	for item in room.last_summary.get("lines",[]):
		if item.name=="two": row=item
	var layout=room.store.layout
	var transforms: Array=[]
	for item in layout.placements:
		var body: StaticBody3D=layout.poses[item.object]
		transforms.append([item.object,body.global_position,roundi(body.rotation_degrees.y),body.visible,body.collision_layer])
	var result:={"layout_sha256":JSON.stringify(transforms).sha256_text(),"observer":label,"role":job_at_start,"layout_seed":room.store.layout.round_seed,
		"preparation":prep,"four_minute_search":opening,"positional_whistle":heard,"shells_used":spent,
		"fists":empty,"master_recovers_weapon_at_45":early,"personal_speed_lines":gap_at_master,
		"global_frenzy":global,"observed_double_jump_height":cat_peak,"whistle_bonus":row.get("whistle",-1),
		"total":row.get("points",-1),"timeout_hiders_win":room.last_summary.get("reason","")=="时间到"}
	var ok: bool=prep and opening and heard and spent and empty and early and gap_at_master and global and cat_peak>2.1 and result.whistle_bonus==10 and result.total==110 and result.timeout_hiders_win
	result["ok"]=ok
	FileAccess.open(out.path_join(label+".json"),FileAccess.WRITE).store_string(JSON.stringify(result,"  "))
	if not ok: print("FAILED ",result)
	for i in 300:
		if FileAccess.file_exists(out.path_join("host.json")) and FileAccess.file_exists(out.path_join("two.json")) and FileAccess.file_exists(out.path_join("three.json")): break
		await physics_frame
	if label=="host":
		await create_timer(.55,true,false,true).timeout
		room.leave_room("")
	else:
		for i in 240:
			if room.phase=="offline": break
			await physics_frame
		if room.phase!="offline": room.leave_room("")
	room.queue_free()
	await create_timer(.35).timeout
	quit(0 if ok else 1)
