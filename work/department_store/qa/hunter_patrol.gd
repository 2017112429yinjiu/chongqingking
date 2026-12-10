extends SceneTree

var room
var output: String
var peer_label: String
var bays: Array
const AISLE_BAYS := ["Soap and household paper aisle","Tea and bakery aisle","Enamel and sundries aisle"]
var articles := false
var prepared := 0
var answer := []
var sightings := []
var trace := []
var route := []
var step := 0
var last_round := 0
var next_trace := 0
var pause_until := 0
var last_shot := 0
var checked := {}
var hider_route: Array[Vector3]=[]
var hider_step:=0
var hider_zone:=""
var jumped_at:=-10000
var settle_at:=-10000

func _initialize() -> void:
	call_deferred("run")

func save(name: String, data: Variant) -> void:
	var f:=FileAccess.open(output.path_join(name),FileAccess.WRITE)
	f.store_string(JSON.stringify(data,"  "))

func station(x: float,y: float,z: float,bay := "",look := Vector3.ZERO) -> void:
	route.append([Vector3(x,y,z),bay,look])

func merchandise_patrol(n: int) -> void:
	# Both routes look at every new bay before consulting any player's location.
	var east:=n==2
	if east:
		station(11,0,6.55)
		station(11,0,-1.6)
	else: station(-21.65,0,-1.6)
	var cx:=24.0 if east else -25.0
	for level: float in [0.0,4.2]:
		station(cx-1.125,level,-1.6)
		station(cx-1.125,level+2.10,-7.94)
		station(cx+1.125,level+2.10,-7.94)
		station(cx+1.125,level+4.20,-1.6)
	var entrance:=route.size()
	var f:=8.4
	station(-20.8,f,-1.55)
	station(-20.8,f,3.75)
	station(-16.4,f,3.75,"Mantel clock showcase",Vector3(-16.2,f+1.17,.52))
	station(-20.8,f,3.75)
	station(-20.8,f,-1.55)
	station(-16.4,f,-1.55,"Watch repair collection table",Vector3(-16.9,f+1.16,-8.82))
	station(-6.1,f,-1.55,"Literary browsing bin",Vector3(-6.1,f+.53,-3.70))
	station(-10.65,f,-1.55)
	station(-10.65,f,9.83)
	station(-7.36,f,9.83,"Window periodicals bin",Vector3(-7.36,f+.53,7.70))
	station(16.68,f,9.83,"Window suitcase island",Vector3(16.68,f+.52,7.44))
	station(20.75,f,9.83)
	station(20.75,f,3.58)
	station(16.8,f,3.58,"Umbrella fitting rack",Vector3(16.8,f+.67,.73))
	station(20.75,f,3.58)
	station(20.75,f,-1.60)
	station(15.32,f,-1.60,"Stepped suitcase island",Vector3(15.32,f+.52,-4.52))
	station(20.75,f,-1.6)
	station(20.75,f,-6.75)
	station(13.52,f,-6.75,"Travel umbrella reserve",Vector3(13.52,f+.67,-9.05))
	station(20.75,f,-6.75)
	station(20.75,f,-1.60)
	if east:
		var floor_route:=route.slice(entrance)
		floor_route.reverse()
		route.resize(entrance)
		route.append_array(floor_route)

func patrol(n: int) -> void:
	route.clear()
	step=0
	pause_until=0
	station(-22.0,0,8.28)
	station(-21.65,0,6.55)
	if articles:
		merchandise_patrol(n)
		return
	if n==1:
		for i in 4:
			var x: float=-15+i*7
			for j in 2:
				station(x-.70,0,6.55,"Glass counter %02d" % (i+j*4),Vector3(x,1.03,[4.4,8.5][j]))
		station(11,0,6.55)
		station(11,0,-1.54)
		for i in [2,1,0]:
			var x: float=-14+i*8.5
			station(x+.3,0,-1.54,AISLE_BAYS[i],Vector3(x,.78,-5.5))
		return
	station(-21.65,0,-1.60)
	for floor_y: float in [0.0,4.2]:
		station(-26.125,floor_y,-1.60)
		station(-26.125,floor_y+2.10,-7.94)
		station(-23.875,floor_y+2.10,-7.94)
		station(-23.875,floor_y+4.20,-1.60)
	var f:=8.4
	station(-15.8,f,-1.6,"Watch repair collection table",Vector3(-15,f+1,-8.82))
	station(-2.25,f,-1.6)
	station(-2.25,f,4.25)
	for x: float in [-5.18,2.70]:
		station(x-.65,f,4.25,"Reading table "+("west" if x<0 else "east"),Vector3(x,f+.84,1.43))
	for x: float in [2.70,-5.18]:
		station(x-.4,f,4.45,"Reading stools "+("west" if x<0 else "east"),Vector3(x,f+.33,2.56))
	station(-10.6,f,4.45)
	station(-10.6,f,9.25)
	station(-3.6,f,8.45,"Bookshop window plants",Vector3(-3.6,f+.48,11))
	station(15.1,f,8.9,"Travel window plants",Vector3(15.1,f+.48,11))
	station(20.6,f,9.1)
	station(20.6,f,4.25)
	station(25.25,f,4.25)
	station(26.6,f,5.96,"Travel packing table",Vector3(27.6,f+.9,4.20))

func stage_hiders() -> void:
	var options: Array=[]
	var rng:=RandomNumberGenerator.new()
	rng.seed=room.store.layout.round_seed
	for bay: Dictionary in bays:
		if articles:
			if bay.kind not in (["suitcase","periodical"] if room.round_no==1 else ["umbrella","suitcase"]): continue
		elif room.round_no==1 and not bay.zone.begins_with("Glass counter") and bay.zone not in AISLE_BAYS: continue
		elif room.round_no==2 and bay.zone not in ["Watch repair collection table","Reading table west","Reading table east","Reading stools west","Reading stools east","Bookshop window plants","Travel window plants","Travel packing table"]: continue
		var empty: Array=[]
		for slot: Array in bay.slots:
			var target:=Vector3(slot[0],bay.floor+bay.rise,slot[1])
			var occupied:=false
			for member: String in bay.members:
				var body: StaticBody3D=room.store.layout.poses[member]
				if body.visible and body.position.distance_to(target)<.05: occupied=true
			if not occupied: empty.append(target)
		if empty.size()>0 and empty.size()<bay.slots.size():
			options.append([bay,empty[rng.randi_range(0,empty.size()-1)],bay.slots.size()-empty.size()])
	room.store.layout.shuffle_with(options,rng)
	var sectors: Array=[[],[]]
	for option: Array in options:
		var zone: String=option[0].zone
		var category:=int(zone in AISLE_BAYS if room.round_no==1 else zone.ends_with("window plants"))
		if articles: category=int(option[0].kind=="suitcase")
		sectors[category].append(option)
	if sectors[0].is_empty() or sectors[1].is_empty():
		push_error("No mixed shelf or window for patrol setup")
		quit(2)
		return
	var chosen: Array=[sectors[0][0],sectors[1][0]]
	for a in room.actors.values():
		if a.hunter: continue
		var choice: Array=chosen.pop_back()
		if room.offers.has(a.peer_id):
			# Close the card picker before placing this scripted disguise among its peers.
			room.finish_pick(a.peer_id,0)
		a.dress(choice[0].kind,a.tint)
		if articles:
			var slot: Vector3=choice[1]
			save("destination_%d_%d.json"%[room.round_no,a.peer_id],
				{"zone":choice[0].zone,"target":[slot.x,slot.y,slot.z]})
		else:
			a.position=choice[1]+Vector3.UP*.015
			a.velocity=Vector3.ZERO
		a.facing=0
		answer.append({"round":room.round_no,"zone":choice[0].zone,"form":a.form,"slot":str(choice[1]),"real_neighbours":choice[2],"id":a.peer_id})

func movement(d: Vector3) -> void:
	var axis:=d.rotated(Vector3.UP,-room.view.yaw)
	for pair in [["walk_left",-axis.x],["walk_right",axis.x],["walk_forward",-axis.z],["walk_back",axis.z]]:
		if pair[1]>.005: Input.action_press(pair[0],pair[1])
		else: Input.action_release(pair[0])

func enter_bay(me) -> void:
	if me.locked:
		movement(Vector3.ZERO)
		return
	if hider_route.is_empty():
		var file:=output.path_join("destination_%d_%d.json"%[room.round_no,me.peer_id])
		if not FileAccess.file_exists(file): return
		var task: Variant=JSON.parse_string(FileAccess.get_file_as_string(file))
		if not task is Dictionary: return
		hider_zone=task.zone
		var coords: Array=task.target
		var target:=Vector3(coords[0],coords[1],coords[2])
		hider_route=[Vector3(-21.65,0,6.55),Vector3(-21.65,0,-1.6)]
		for level: float in [0.0,4.2]:
			hider_route.append_array([Vector3(-26.125,level,-1.6),Vector3(-26.125,level+2.1,-7.94),
				Vector3(-23.875,level+2.1,-7.94),Vector3(-23.875,level+4.2,-1.6)])
		if hider_zone in ["Window periodicals bin","Window suitcase island"]:
			var cross_x:=-10.65 if hider_zone=="Window periodicals bin" else 10.3
			hider_route.append_array([Vector3(cross_x,8.4,-1.6),Vector3(cross_x,8.4,9.42),Vector3(target.x,8.4,9.42)])
		elif hider_zone in ["Umbrella fitting rack","Travel umbrella reserve"]:
			var cross_z:=3.42 if hider_zone=="Umbrella fitting rack" else -7.18
			hider_route.append_array([Vector3(10.3,8.4,-1.6),Vector3(10.3,8.4,cross_z),Vector3(target.x,8.4,cross_z)])
		else: hider_route.append(Vector3(target.x,8.4,-1.6))
		hider_route.append(Vector3(target.x,8.4,target.z+1.53))
		hider_route.append(target)
	var goal: Vector3=hider_route[hider_step]
	var d: Vector3=goal-me.position
	d.y=0
	var final_step:=hider_step==hider_route.size()-1
	var now:=Time.get_ticks_msec()
	if final_step and d.length()<1.38 and me.position.y<goal.y-.09 and now-jumped_at>800:
		jumped_at=now
		room.action("jump",room.view.yaw,room.view.pitch)
	if d.length()>(.075 if final_step else .24):
		room.view.yaw=atan2(-d.x,-d.z)
		var speed:=lerpf(InputMap.action_get_deadzone("walk_forward"),1.0,clampf(d.length()*1.8,.12,1.0)) if final_step else 1.0
		movement(d.normalized()*speed)
	elif absf(me.position.y-goal.y)<(.066 if final_step else .23):
		if not final_step:
			hider_step+=1
		else:
			movement(Vector3.ZERO)
			if now-settle_at>450:
				settle_at=now
				room.action("settle",room.view.yaw,0)
	else: movement(Vector3.ZERO)
	if now>=next_trace:
		next_trace=now+350
		trace.append([room.round_no,hider_step,snappedf(room.remaining,.1),str(me.position)])
		save(peer_label+"_path.json",trace)

func search(me) -> void:
	var now:=Time.get_ticks_msec()
	if now>=next_trace:
		next_trace=now+400
		trace.append([room.round_no,step, snappedf(room.remaining,.1),str(me.position)])
		save(peer_label+"_path.json",trace)
	if step==route.size():
		if now>=last_shot+1100:
			last_shot=now
			room.action("shot",room.view.yaw,1.35)
		return
	var goal: Vector3=route[step][0]
	var delta: Vector3=goal-me.position
	delta.y=0
	if delta.length()>.36:
		room.view.yaw=atan2(-delta.x,-delta.z)
		room.view.pitch=-.08
		movement(delta.normalized()*clampf(delta.length(),.32,1))
		pause_until=0
		return
	movement(Vector3.ZERO)
	if absf(me.position.y-goal.y)>.38: return
	var label: String=route[step][1]
	if label!="":
		var d: Vector3=(route[step][2]-me.position-Vector3.UP*1.61).normalized()
		room.view.yaw=atan2(-d.x,-d.z)
		room.view.pitch=asin(d.y)
		if pause_until==0: pause_until=now+360
		if now<pause_until: return
		var file: String="round%d_%02d.jpg"%[room.round_no,step]
		if DisplayServer.get_name()!="headless":
			if root.get_texture().get_image().save_jpg(output.path_join(file),.94)!=OK: push_error(file)
		var frame: Dictionary={"round":room.round_no,"zone":label,"photo":file,"eye":str(room.view.eye.global_position)}
		if articles:
			var visible_ids: Array=[]
			var eye: Camera3D=room.view.eye
			var space: PhysicsDirectSpaceState3D=room.get_world_3d().direct_space_state
			for actor in room.actors.values():
				if actor.hunter: continue
				var target: Vector3=actor.position+Vector3.UP*actor.extent.y*.5
				var ray:=PhysicsRayQueryParameters3D.create(eye.global_position,target,3,[me.get_rid()])
				if eye.is_position_in_frustum(target) and space.intersect_ray(ray).get("collider")==actor:
					visible_ids.append(actor.peer_id)
			frame["visible_ids"]=visible_ids
		sightings.append(frame)
		save(peer_label+"_views.json",sightings)
	pause_until=0
	step+=1

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	output=args[0]
	peer_label=args[1]
	articles=args[3]=="articles"
	bays=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("disguise_bays.json")))
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(args[2])
	room.ui.name_field.text=peer_label
	if peer_label=="host": room.ui.host_button.pressed.emit()
	else: room.ui.join_button.pressed.emit()
	var limit:=Time.get_ticks_msec()+int(args[4])*1000
	while Time.get_ticks_msec()<limit:
		await physics_frame
		if room.hosted and room.phase=="lobby" and room.names.size()==3 and prepared==0:
			seed(77183)
			room.ui.start_button.pressed.emit()
		if room.phase=="hide" and last_round!=room.round_no:
			last_round=room.round_no
			hider_route.clear()
			hider_step=0
			movement(Vector3.ZERO)
			patrol(last_round)
			var actual: Array=[]
			for entry in room.store.layout.placements:
				var body: StaticBody3D=room.store.layout.poses[entry.object]
				actual.append([entry.object,body.position,body.rotation.y,body.visible,body.collision_layer])
			checked[last_round]=JSON.stringify(actual).sha256_text()
			save(peer_label+"_layouts.json",checked)
		if room.hosted and room.phase=="hide":
			if prepared!=room.round_no:
				prepared=room.round_no
				stage_hiders()
			for a in room.actors.values():
				if articles:
					if a.locked:
						for subject: Dictionary in answer:
							if subject.round==room.round_no and subject.id==a.peer_id and not subject.has("settled_with_seconds_left"):
								subject["settled_with_seconds_left"]=room.remaining
								subject["settled_position"]=str(a.position)
					continue
				if not a.hunter and not a.locked and a.is_on_floor(): room.accept_action(a.peer_id,room.serial,"settle",0,0,Color.WHITE)
		if articles and room.phase=="hide" and not room.own_hunter:
			var me=room.actors.get(room.multiplayer.get_unique_id())
			if me: enter_bay(me)
		if room.phase in ["seek","frenzy"] and room.own_hunter:
			var me=room.actors.get(room.multiplayer.get_unique_id())
			if me: search(me)
		if room.hosted and room.phase=="seek":
			for a in room.actors.values():
				if not a.hunter and not a.locked:
					push_error("Unsettled participant")
					quit(2)
					return
		if room.phase=="result" and room.own_hunter and step!=route.size():
			push_error("Incomplete hunter circuit at waypoint %d of %d"%[step,route.size()])
			quit(3)
			return
		if room.round_no==2 and room.phase=="result":
			if room.hosted: save("answer.json",answer)
			await create_timer(1.2).timeout
			if not sightings.is_empty(): save(peer_label+"_views.json",sightings)
			room.leave_room("")
			await process_frame
			await process_frame
			quit()
			return
	push_error("Patrol timed out at %s %d" % [room.phase,step])
	quit(1)
