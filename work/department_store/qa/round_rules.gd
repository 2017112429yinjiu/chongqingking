extends SceneTree

var room
var checks := {}


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=24759
	room.create_room()
	room.set_physics_process(false)
	room.phase="seek"
	var escaper=room.spawn_actor(1)
	var seeker=room.spawn_actor(2)
	var friend=room.spawn_actor(3)
	escaper.dress("cooler",Color.WHITE)
	escaper.job="逃生专家"
	seeker.hunter=true
	seeker.hp=100
	seeker.dress("hunter",Color.WHITE)
	friend.dress("stool",Color.WHITE)
	# The same teleport code and six authored pads used in the match. Occupy
	# the target with another hider, then move the only hunter by one metre.
	var pad: Vector3=room.SAFE_SPOTS[0]
	friend.position=pad
	seed(120621)
	for distance in [49,50,51]:
		seeker.position=pad+Vector3.RIGHT*distance
		var accepted := 0
		for sample in 120:
			escaper.position=Vector3.ZERO
			escaper.used=false
			room.use_skill(escaper)
			if escaper.used and escaper.position.is_equal_approx(pad): accepted+=1
		checks["pad_%d_m_with_teammate"%distance]={"landings":accepted,"pass":accepted>0 if distance==51 else accepted==0}
	seeker.position=Vector3.ZERO
	escaper.used=false
	room.use_skill(escaper)
	checks["no_far_pad_retains_charge"]={"pass":not escaper.used}
	escaper.position=Vector3(-21,0,8.28)
	seeker.position=Vector3(-26,0,8.28)
	escaper.peer_id=2
	seeker.peer_id=1
	room.sense(seeker)
	checks["nearest_direction_only"]={"text":room.hint_text,"pass":room.hint_text=="杀意感知　右方"}
	# The scale bench side of the green wall is within range but occluded.
	seeker.position=Vector3(11,0,3.1)
	escaper.position=Vector3(15,0,3.1)
	friend.position=Vector3(26,0,6)
	await physics_frame
	await physics_frame
	var origin: Vector3=seeker.position+Vector3.UP*1.63
	var direction: Vector3=(escaper.position+Vector3.UP*.25-origin).normalized()
	seeker.yaw=atan2(-direction.x,-direction.z)
	seeker.pitch=asin(direction.y)
	room.shoot(seeker)
	checks["wall_blocks_tag"]={"hunter_hp":seeker.hp,"hider_hp":escaper.hp,"pass":seeker.hp==90 and escaper.hp==60}
	room.shoot(seeker)
	checks["cooldown_spends_once"]={"pass":seeker.hp==90}
	room.phase="hide"
	seeker.cooldown=0
	room.shoot(seeker)
	checks["closed_booth_gun_locked"]={"pass":seeker.hp==90 and seeker.cooldown==0}
	var file:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	file.store_string(JSON.stringify(checks,"  "))
	file.close()
	var success:=true
	for entry in checks.values(): success=success and entry["pass"]
	print("Round rules: ",success)
	quit(0 if success else 1)
