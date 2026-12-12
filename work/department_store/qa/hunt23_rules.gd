extends SceneTree

var room
var out: String
var checks: Array=[]
var bad:=false
var photos:=false

func _initialize() -> void: call_deferred("run")

func check(label: String, passed: bool, value: Variant=null) -> void:
	checks.append({"check":label,"ok":passed,"observed":value})
	if not passed:
		bad=true
		print("FAILED ",label," ",value)
	FileAccess.open(out.path_join("rules.json"),FileAccess.WRITE).store_string(JSON.stringify(checks,"  "))

func wait_frames(n: int) -> void:
	for i in n: await physics_frame

func photo(label: String) -> void:
	if not photos: return
	for i in 4: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.92)

func fire(a, point: Vector3) -> void:
	var direction: Vector3=(point-a.position-Vector3.UP*1.63).normalized()
	a.cooldown=0
	room.accept_action(a.peer_id,room.serial,"shot",atan2(-direction.x,-direction.z),asin(direction.y))

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	photos="--photos" in OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=25233
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="火力大师": room.ui.practice_role.select(i)
	room.ui.start_button.pressed.emit()
	room.controllers.clear()
	room.view.set_physics_process(false)
	var h=room.actors[1]
	var rest=room.actors.values().filter(func(a): return not a.hunter)
	var c=rest[0]
	var v=rest[1]
	var pads: PackedVector3Array=room.store.landing_spots
	check("department store owns eight landing points on three floors",pads.size()==8 and pads[0].y<1 and pads[-1].y>8)
	var alternate_pad:=Vector3(-17,.03,7)
	room.store.landing_spots=PackedVector3Array([alternate_pad])
	v.position=alternate_pad
	c.job="逃生专家"
	c.used=false
	h.position=alternate_pad+Vector3.RIGHT*50
	room.use_skill(c)
	check("exactly fifty metres keeps the escape charge",not c.used)
	h.position+=Vector3.RIGHT
	room.use_skill(c)
	check("a building-supplied landing accepts another hider there",c.used and c.position==alternate_pad)
	room.store.landing_spots=pads
	c.used=false
	c.job="躲猫猫专家"
	c.dress("cat",c.tint)
	c.hp=120
	v.dress("suitcase",v.tint)
	var high_floor:=Vector3(10.30,8.41,4.25)
	h.position=high_floor
	c.position=high_floor+Vector3(-1.0,0,1.9)
	v.position=high_floor+Vector3.FORWARD*2.4
	check("45 seconds preparation and 36 shells in six-shot magazines",room.phase=="hide" and room.remaining==45 and h.ammo==6 and h.reserve==30,[room.remaining,h.ammo])
	check("opening score covers preparation",room.OPENING_MUSIC.get_length()>=45,room.OPENING_MUSIC.get_length())
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	check("whistle cannot score before search",c.whistle_points==0)
	check("cat artwork and collision are both seventy percent",c.cat.scale.is_equal_approx(Vector3.ONE*.7) and c.collider.shape.size.is_equal_approx(Vector3(.35,.62,.68)*.7),str(c.extent))
	room.remaining=.01
	await wait_frames(4)
	check("four minute search opens",room.phase=="seek" and room.remaining>239 and room.remaining<=240,room.remaining)
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	check("successive whistles score only once",c.whistle_points==5,c.whistle_points)
	room.accept_action(v.peer_id,room.serial,"whistle",0,0)
	check("another hider has an independent whistle award",v.whistle_points==5)
	room.remaining=c.whistle_score_at_remaining+.001
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	check("no early award immediately before five seconds",c.whistle_points==5)
	room.remaining=c.whistle_score_at_remaining
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	check("five seconds awards the next five points",c.whistle_points==10)
	await wait_frames(9)
	var initial: float=c.position.y
	room.accept_action(c.peer_id,room.serial,"jump",0,0)
	await wait_frames(20)
	var first: float=c.position.y-initial
	room.accept_action(c.peer_id,room.serial,"jump",0,0)
	await wait_frames(3)
	var available: bool=c.air_jump
	var second_speed: float=c.velocity.y
	room.accept_action(c.peer_id,room.serial,"jump",0,0)
	await wait_frames(2)
	var third_speed: float=c.velocity.y
	var peak:=first
	for i in 85:
		await physics_frame
		peak=maxf(peak,c.position.y-initial)
	check("air jump gains height; third press cannot boost; landing restores",not available and peak>first+.8 and third_speed<second_speed and c.air_jump and c.is_on_floor(),[first,peak,second_speed,third_speed])
	room.accept_move(1,room.serial,Vector2.RIGHT,0,0,false)
	await wait_frames(3)
	var walk: float=h.velocity.x
	room.accept_move(1,room.serial,Vector2.RIGHT,0,0,false,true)
	await wait_frames(3)
	check("hunter walks five and sprints seven and a half",is_equal_approx(walk,5) and is_equal_approx(h.velocity.x,7.5),[walk,h.velocity.x])
	room.accept_move(1,room.serial,Vector2.ZERO,0,0,false)
	h.position=high_floor
	c.position=high_floor+Vector3(-1.0,0,1.9)
	await wait_frames(4)
	room.view.yaw=PI*.48
	await photo("shotgun")
	var bands: Array=[]
	for ratio in [.15,.5,.85]: bands.append(room.pellet_damage(v,v.to_global(Vector3.UP*v.extent.y*ratio)))
	check("lower body and upper object damage per pellet",bands==[5,8,12],bands)
	var cat_head: int=room.pellet_damage(c,c.to_global(Vector3(0,c.extent.y*.8,-c.extent.z*.4)))
	check("cat forward head bonus",cat_head==12,cat_head)
	var damage: Array=[]
	for y in [.16,.52,.87]:
		v.hp=160
		fire(h,v.position+Vector3.UP*v.extent.y*y)
		damage.append(160-v.hp)
	check("physical spread deals different totals at three heights",damage.min()>0 and damage.max()>damage.min(),damage)
	v.hp=160
	fire(h,v.position+Vector3(v.extent.x*.5+.04,v.extent.y*.50,0))
	check("fringe lands fewer pellets than central shot",160-v.hp>0 and 160-v.hp<damage[1],160-v.hp)
	var before: int=h.ammo
	var initial_reserve: int=h.reserve
	room.accept_action(1,room.serial,"reload",0,0)
	fire(h,h.position+Vector3.UP*8)
	check("reload blocks firing without consuming reserve",h.ammo==before and h.reserve==initial_reserve and h.reload_left>0)
	await wait_frames(126)
	check("manual partial reload conserves total",h.ammo==6 and h.reserve==initial_reserve-(6-before))
	for mag in 7:
		while h.ammo>0: fire(h,h.position+Vector3(0,10,-3))
		if h.reserve==0: break
		await wait_frames(126)
	check("empty shells switch to fist and misses cost no health",h.hp==100 and not h.gun_out and before==2,[h.hp,before])
	await photo("fist")
	v.hp=60
	fire(h,v.position+Vector3.UP*v.extent.y*.6)
	check("fist cannot reach a distant target",v.hp==60)
	v.position=high_floor+Vector3.FORWARD
	await wait_frames(4)
	fire(h,v.position+Vector3.UP*v.extent.y*.6)
	check("nearby fist deals twenty damage",v.hp==40,v.hp)
	h.ammo=0
	room.remaining=45.02
	await wait_frames(5)
	check("master switches straight from fists to infinite at 45",room.phase=="seek" and room.early_started and h.gun_out and room.in_frenzy(h.job) and not room.in_frenzy("杀意感知"),room.remaining)
	fire(h,h.position+Vector3(0,10,-3))
	check("master keeps infinite shells and quarter-second cadence",h.ammo==0 and h.cooldown==.25,[h.ammo,h.cooldown])
	await photo("frenzy")
	room.remaining=30.02
	await wait_frames(5)
	check("global frenzy starts inside search",room.phase=="frenzy" and room.in_frenzy("杀意感知") and room.remaining>29.8,room.remaining)
	room.accept_action(c.peer_id,room.serial,"whistle",0,0)
	room.remaining=.01
	await wait_frames(4)
	var row: Dictionary={}
	for entry in room.result_data.lines:
		if entry.id==c.peer_id: row=entry
	check("timeout and whistle bonus survive settlement",room.phase=="result" and not room.result_data.hunter_win and row.whistle==15 and row.points==row.performance+row.bonus+row.nearby+15,row)
	room.leave_room("")
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="模型专家": room.ui.practice_role.select(i)
	room.ui.start_button.pressed.emit()
	room.controllers.clear()
	room.request_pick(0,false)
	var book=room.actors[1]
	book.dress("periodical",book.tint)
	room.set_phase("seek",180)
	book.position=Vector3(18.85,4.22,-4.02)
	await wait_frames(10)
	var start_y: float=book.position.y
	room.action("jump",0,0)
	for i in 92:
		if i==20: room.action("jump",0,0)
		room.accept_move(1,room.serial,Vector2.DOWN if i>=32 and book.position.z< -3.13 else Vector2.ZERO,0,0,false)
		await physics_frame
	room.action("settle",0,0)
	check("ordinary hider double jumps onto tea display and locks there",book.is_on_floor() and book.locked and book.position.y-start_y>1.65,str(book.position))
	var key:=InputEventKey.new()
	key.physical_keycode=KEY_T
	key.pressed=true
	room.view._unhandled_input(key)
	room.view.yaw=PI*.80
	check("T taunts from settled body",book.whistle_points==5 and book.locked)
	await photo("hider-perch")
	room.leave_room("")
	room.queue_free()
	await create_timer(.25).timeout
	quit(1 if bad else 0)
