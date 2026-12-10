extends SceneTree

# Native camera take from the playable room. The second shot begins at a
# vacant seeded counter position; the jump and landing use real collisions.
var room
var actor
var camera: Camera3D
var skeleton: Skeleton3D
var output: String
var frames: String
var tick := 0
var stages := {}
var rows: Array = []
var checks := {}
var filmed := false
var closeup := false
var counter_camera := Vector3.ZERO
var showcase:=false

func _initialize() -> void: call_deferred("run")

func step(axis: Vector2, sprint: bool=false) -> void:
	room.accept_move(1,room.serial,axis,0,0,false,sprint)
	await physics_frame
	update_camera()
	await RenderingServer.frame_post_draw
	var clip: String=actor.cat.player.assigned_animation
	stages[clip]=stages.get(clip,0)+1
	var foot_y: Array=[]
	for bone in ["paw3_L","paw3_R","feet_L","feet_R"]:
		var world: Vector3=skeleton.to_global(skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin)
		foot_y.append(snappedf(world.y-actor.position.y,.0001))
	rows.append([tick,clip,snappedf(actor.position.y,.001),actor.is_on_floor(),foot_y])
	if tick%2==0 and filmed:
		root.get_texture().get_image().save_jpg(frames.path_join("%04d.jpg"%(tick/2)),.94)
	tick+=1

func update_camera() -> void:
	if counter_camera!=Vector3.ZERO and not closeup:
		camera.position=counter_camera+(Vector3(2.95,1.53,1.37) if showcase else Vector3(2.45,1.16,1.0))
		camera.look_at(counter_camera+Vector3(0,1.51 if showcase else 1.01,.82))
		camera.fov=56 if showcase else 46
		return
	var focus: Vector3=actor.position+Vector3.UP*.29
	camera.position=actor.position+(Vector3(.40,.51,-1.14).rotated(Vector3.UP,actor.facing) if closeup else Vector3(.69,.47,1.12))
	camera.look_at(focus)
	camera.fov=38 if closeup else 47

func still(name_: String) -> void:
	root.get_texture().get_image().save_jpg(output.path_join(name_+".jpg"),.95)

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	output=args[0]
	showcase="--showcase" in args
	frames=args[1]
	DirAccess.make_dir_recursive_absolute(output)
	DirAccess.make_dir_recursive_absolute(frames)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=25128
	room.ui.host_button.pressed.emit()
	room.ui.add_bot_button.pressed.emit()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="躲猫猫专家": room.ui.practice_role.select(i)
	room.ui.start_button.pressed.emit()
	room.controllers.clear()
	room.view.set_physics_process(false)
	actor=room.actors[1]
	room.store.layout.start_round(1205)
	room.set_phase("seek",180)
	room.ui.hide()
	camera=Camera3D.new()
	room.add_child(camera)
	camera.near=.035
	camera.current=true
	skeleton=actor.cat.find_child("Skeleton3D",true,false)
	checks["weighted skeleton"]=skeleton!=null and skeleton.get_bone_count()>=24
	var coat := actor.cat.find_child("Coat",true,false) as MeshInstance3D
	checks["Fripouille coat and skin loaded"]=coat!=null and coat.skin!=null and coat.mesh.surface_get_material(0).resource_name=="SHD_frip"
	checks["actual practice role"]=actor.job=="躲猫猫专家" and actor.form=="cat" and actor.hp==120
	var land_at:=Vector3.ZERO
	var area: String="counter_tops_02"
	var layout=room.store.layout
	var slots: Array=layout.POOLS.data[area].slots
	var mask: int=layout.vacancy_masks(layout.placements)[area]
	for i in slots.size():
		if (mask & (1<<i))==0:
			land_at=layout.point(slots[i])
			break
	if land_at==Vector3.ZERO:
		push_error("Expected one empty counter position for fixture seed 1205")
		quit(1)
		return
	actor.position=Vector3(land_at.x-7.7,.02,6.35)
	actor.facing=-PI/2
	for i in 16: await step(Vector2.ZERO)
	filmed=true
	tick=0
	rows.clear()
	stages.clear()
	for i in 48: await step(Vector2.ZERO)
	for i in 55: await step(Vector2.RIGHT*.25)
	var start_x: float=actor.position.x
	for i in 40: await step(Vector2.RIGHT)
	var walk_speed: float=(actor.position.x-start_x)*Engine.physics_ticks_per_second/40
	var trot_rate: float=actor.cat.player.speed_scale
	start_x=actor.position.x
	for i in 34: await step(Vector2.RIGHT,true)
	var sprint_speed: float=(actor.position.x-start_x)*Engine.physics_ticks_per_second/34
	checks["normal cat travel 5.538 m/s"]=absf(walk_speed-5.538)<.01
	checks["sprinting cat travel 8.307 m/s"]=absf(sprint_speed-8.307)<.01
	var speeds:={"normal_mps":walk_speed,"sprint_mps":sprint_speed,"trot_playback":trot_rate,"run_playback":actor.cat.player.speed_scale}
	checks["floor locomotion travelled metres"]=actor.position.x>land_at.x-.8
	if showcase:
		var peak_bank:=0.0
		for i in 60:
			var axis:=Vector2.RIGHT.rotated(PI*clampf(float(i)/34,0,1))
			await step(axis,true)
			peak_bank=maxf(peak_bank,absf(actor.cat.expression.bank))
		checks["bank and tail react to a running turn"]=peak_bank>.055
		for i in 24: await step(Vector2.ZERO)
	filmed=false
	actor.position=Vector3(land_at.x,.01,6.35)
	actor.facing=PI*.71
	closeup=true
	for i in 18: await step(Vector2.ZERO)
	update_camera()
	still("portrait")
	actor.facing=0
	closeup=false
	counter_camera=Vector3(land_at.x,0,land_at.z)
	filmed=true
	# Look across the counter instead of placing the lens inside its carcass.
	for i in 14: await step(Vector2.ZERO)
	room.action("jump",0,0)
	var peak:=0.0
	for i in (120 if showcase else 82):
		if showcase and i==19: room.action("jump",0,0)
		var toward_counter:=Vector2.UP if actor.position.z>land_at.z+.04 else Vector2.ZERO
		await step(toward_counter)
		peak=maxf(peak,actor.position.y)
		if i==17: still("airborne")
		if i==(110 if showcase else 65): still("counter")
	checks["cleared counter and landed"]=actor.is_on_floor() and absf(actor.position.y-land_at.y)<.035 and absf(actor.position.z-land_at.z)<.18
	checks["jump above 1.3m"]=peak>1.3
	if showcase: checks["second jump cleared 2.4 metres"]=peak>2.4
	for clip in ["Idle","Walk","Trot","Run","Launch","Flight","Reach","Land"]:
		checks[clip]=stages.has(clip)
	var file:=FileAccess.open(output.path_join("motion.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"checks":checks,"measured":speeds,"bone_count":skeleton.get_bone_count(),"peak":peak,
		"counter_target":str(land_at),"landing":str(actor.position),"ticks_by_clip":stages,
		"samples_tick_clip_floor_y_grounded_ankle_heights":rows},"  "))
	file.close()
	print("Cat rig ",checks," landing ",actor.position," target ",land_at)
	quit(1 if false in checks.values() else 0)
