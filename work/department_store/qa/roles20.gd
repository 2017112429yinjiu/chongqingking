extends SceneTree

var room
var out: String
var checks: Array=[]
var failed:=false
var visuals:=false

func _initialize() -> void: call_deferred("run")

func check(label: String, ok: bool, data: Variant=null) -> void:
	checks.append({"check":label,"ok":ok,"detail":data})
	if not ok:
		failed=true
		print("FAILED ",label," ",data)
	var file:=FileAccess.open(out.path_join("roles.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(checks,"  "))

func role(name_: String):
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	for i in range(3,room.ui.practice_role.item_count):
		if room.ui.practice_role.get_item_metadata(i)==name_: room.ui.practice_role.select(i)
	room.ui.start_button.pressed.emit()
	room.controllers.clear()
	var me=room.actors[1]
	check(name_+" from practice lobby",me.job==name_ and room.job==name_)
	return me

func photo(label: String) -> void:
	if not visuals: return
	for i in 4: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.94)

func aim(shooter, point: Vector3) -> void:
	var d=(point-shooter.position-Vector3.UP*1.63).normalized()
	shooter.yaw=atan2(-d.x,-d.z)
	shooter.pitch=asin(d.y)
	if shooter.peer_id==1:
		room.view.yaw=shooter.yaw
		room.view.pitch=shooter.pitch

func hit(shooter, target) -> void:
	aim(shooter,target.position+Vector3.UP*target.extent.y*.55)
	shooter.cooldown=0
	room.accept_action(shooter.peer_id,room.serial,"shot",shooter.yaw,shooter.pitch)

func others(me, hunter: bool):
	for a in room.actors.values():
		if a!=me and a.hunter==hunter: return a
	return null

func position_test(me, other) -> void:
	me.position=Vector3(10.3,8.41,4.25)
	other.position=Vector3(10.3,8.41,2.6)
	for i in 12: await physics_frame

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	visuals="--photos" in OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=24992
	room.view.set_physics_process(false)
	var cat=role("躲猫猫专家")
	check("cat skips all cards",cat.form=="cat" and room.own_cards.is_empty() and cat.hp==120)
	var hunter=others(cat,true)
	await position_test(cat,hunter)
	room.set_phase("seek",180)
	var start: Vector3=cat.position
	for i in 12:
		room.accept_move(1,room.serial,Vector2.UP,0,0,false,true)
		await physics_frame
	check("cat sprint",start.distance_to(cat.position)>.99,start.distance_to(cat.position))
	room.accept_move(1,room.serial,Vector2.ZERO,0,0,false)
	room.action("jump",0,0)
	var high:=0.0
	for i in 72:
		await physics_frame
		high=maxf(high,cat.position.y-start.y)
	check("cat jump height",high>1.30,high)
	cat.position=Vector3(10.3,8.41,4.25)
	cat.facing=PI*.24
	room.view.yaw=PI*.88
	await photo("cat-player")
	if visuals:
		var cam:=Camera3D.new()
		room.add_child(cam)
		cam.near=.03
		cam.position=cat.position+Vector3(-.70,.62,-1.24)
		cam.look_at(cat.position+Vector3.UP*.34)
		cam.current=true
		room.ui.hide()
		await photo("cat-shop")
		room.ui.show()
		room.view.eye.current=true
		cam.queue_free()
	await position_test(cat,hunter)
	hit(hunter,cat)
	check("first cat hit resists and awards zero",cat.hp>=60 and cat.hp<120 and hunter.hp==100 and hunter.points==0)
	var finisher=others(cat,false)
	finisher.hunter=true
	finisher.dress("hunter",finisher.tint)
	finisher.position=hunter.position+Vector3.RIGHT*.8
	await physics_frame
	for shot in 6:
		if cat.hp==0: break
		hit(finisher,cat)
	check("only second shooter scores",cat.hp==0 and finisher.points==30 and hunter.points==0)
	room.leave_room("")
	var copyist=role("复制专家")
	room.request_pick(0,false)
	copyist.dress("suitcase",copyist.tint)
	hunter=others(copyist,true)
	await position_test(copyist,hunter)
	room.action("skill",0,0)
	check("first exact copy",room.copies.size()==1 and room.copies.values()[0].form==copyist.form and copyist.copy_count==1)
	copyist.position.x+=1.45
	for i in 6: await physics_frame
	room.action("skill",0,0)
	check("two copies and original",room.copies.size()==2 and copyist.used)
	room.action("skill",0,0)
	check("third use rejected",room.copies.size()==2)
	room.set_phase("seek",180)
	if room.copies.size()==2:
		var clone=room.copies.values()[0]
		hit(hunter,clone)
		check("duplicate consumes one shell; second survives",hunter.hp==100 and room.copies.size()==1 and hunter.ammo==5 and copyist.hp==60 and hunter.points==0)
		hit(hunter,copyist)
		check("original wins coincident ray and its copies clear",copyist.hp==0 and room.copies.is_empty() and hunter.points==30)
	room.leave_room("")
	copyist=role("复制专家")
	room.request_pick(0,false)
	copyist.dress("suitcase",copyist.tint)
	hunter=others(copyist,true)
	var ordinary=others(copyist,false)
	ordinary.hunter=true
	ordinary.job="杀意感知"
	ordinary.hp=100
	ordinary.dress("hunter",ordinary.tint)
	hunter.job="火力大师"
	await position_test(copyist,hunter)
	ordinary.position=hunter.position+Vector3.RIGHT*.8
	for i in 2:
		room.action("skill",0,0)
		copyist.position.x+=1.2
		for frame in 6: await physics_frame
	room.set_phase("seek",45.01)
	for i in 6: await physics_frame
	room.remaining=40
	if room.copies.size()==2:
		hit(hunter,room.copies.values()[0])
		hit(ordinary,room.copies.values()[0])
	check("same round decoy misses at forty seconds",room.copies.is_empty() and ordinary.hp==100 and ordinary.ammo==5 and hunter.hp==100 and ordinary.points==0 and hunter.points==0)
	room.leave_room("")
	var swap=role("模型专家")
	room.request_pick(0,false)
	var original: String=swap.form
	room.action("skill",0,0)
	check("random different stock once",room.library.has(swap.form) and swap.form!=original and swap.used,swap.form)
	var second: String=swap.form
	room.action("skill",0,0)
	check("cannot reroll twice",swap.form==second)
	room.leave_room("")
	var auditor=role("验货员")
	room.set_phase("seek",180)
	# Use two original biscuit tins and the third real shelf position for the
	# mixed-stock repeat. Other tests continue to draw a new store every round.
	var layout=room.store.layout
	for layout_seed in range(1205,1305):
		var mask: int=layout.vacancy_masks(layout.deal(layout_seed))["disguise_stock_04"]
		if mask==5:
			layout.start_round(layout_seed)
			room.stock_check.bind(layout)
			break
	var sample: Dictionary={}
	var inspected_bay: Dictionary={}
	var axis:=0.0
	for bay in room.stock_check.bays:
		if bay.pool!="disguise_stock_04": continue
		if bay.stock.size()<2 or bay.stock.size()>3 or bay.stock.size()==bay.slots.size(): continue
		var b=bay.stock[0]
		var pool: Dictionary=room.store.layout.POOLS.data[bay.pool]
		var side:=Vector3(pool.approach[0],0,pool.approach[1])
		auditor.position=b.position+side*2.4
		auditor.position.y=roundf(b.position.y/4.2)*4.2+.009
		for i in 15: await physics_frame
		aim(auditor,b.position+Vector3.UP*room.article_sizes[bay.kind].y*.5)
		sample=room.stock_check.examine(room,auditor,auditor.yaw,auditor.pitch)
		if not sample.is_empty() and not sample.suspect:
			axis=auditor.yaw
			inspected_bay=bay
			break
	check("eligible genuine batch",not sample.is_empty(),str(sample.get("points",[])))
	if not sample.is_empty():
		room.action("skill",axis,auditor.pitch)
		check("hold starts without spending",auditor.audit_left>0 and not auditor.used)
		room.action("release_skill",axis,auditor.pitch)
		check("release cancels",auditor.audit_left==0 and not auditor.used)
		room.action("skill",axis,auditor.pitch)
		room.action("release_skill",axis,auditor.pitch)
		room.action("skill",axis,auditor.pitch)
		room.tick_audit(auditor,.4)
		auditor.yaw+=PI
		room.tick_audit(auditor,.1)
		check("turn cancels",auditor.audit_left==0 and not auditor.used)
		auditor.yaw=axis
		room.action("skill",axis,auditor.pitch)
		for frame in 12: await physics_frame
		await photo("inspection")
		for i in 100: await physics_frame
		check("full hold certifies genuine group",auditor.skill_left>0 and room.hint_text.contains("全是真货"),room.hint_text)
		var intruder=others(auditor,false)
		intruder.dress(inspected_bay.kind,intruder.tint)
		for slot: Vector3 in inspected_bay.slots:
			if inspected_bay.stock.any(func(item): return item.position.distance_to(slot)<.12): continue
			intruder.position=slot
			intruder.locked=true
			aim(auditor,slot+Vector3.UP*intruder.extent.y*.5)
			await physics_frame
			sample=room.stock_check.examine(room,auditor,auditor.yaw,auditor.pitch)
			if sample.get("suspect",false): break
		room.action("skill",axis,auditor.pitch)
		check("cooldown prevents immediate repeat",auditor.audit_left==0 and auditor.skill_left>0)
		for frame in 750: await physics_frame
		room.action("skill",auditor.yaw,auditor.pitch)
		room.tick_audit(auditor,1.6)
		check("mixed batch flagged without identifying the intruder",auditor.skill_left>0 and room.hint_text=="抽检完成　有货对不上",room.hint_text)
	room.leave_room("")
	var rapid=role("火力大师")
	room.set_phase("seek",48)
	room.accept_action(1,room.serial,"shot",0,1.25)
	check("master expends a shell at double rate",rapid.hp==100 and rapid.ammo==5 and is_equal_approx(rapid.cooldown,.5))
	for frame in 145: await physics_frame
	room.remaining=45.002
	for i in 5: await physics_frame
	rapid.cooldown=0
	room.action("shot",0,1.2)
	check("master free at forty-five four shots per second",room.phase=="seek" and rapid.hp==100 and rapid.ammo==5 and is_equal_approx(rapid.cooldown,.25))
	await photo("personal-frenzy")
	var music: AudioStreamPlayback=room.music.get_stream_playback()
	room.set_phase("frenzy",30)
	check("master keeps playback when global finale starts",room.music.get_stream_playback()==music)
	var target=others(rapid,false)
	target.hp=120
	target.dress("cat",target.tint)
	await position_test(target,rapid)
	hit(rapid,target)
	check("cat resist plays soft impact",target.hp==60 and room.view.hit_chime.playing and room.view.hit_chime.stream.resource_path.ends_with("/resist.ogg"))
	hit(rapid,target)
	check("cat capture plays shop bell",target.hp==0 and room.view.hit_chime.playing and room.view.hit_chime.stream.resource_path.ends_with("/hit.ogg"))
	room.leave_room("")
	await process_frame
	quit(1 if failed else 0)
