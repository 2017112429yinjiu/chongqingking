extends SceneTree

const Actor = preload("res://shop_actor.gd")
var room
var actor: Actor
var camera: Camera3D
var out: String
var capture := false
var results := []
var success := true


func _initialize() -> void:
	call_deferred("run")


func step(axis: Vector3, jump_now: bool = false) -> void:
	actor.yaw=0
	actor.last_input=0
	actor.move_input=Vector2(axis.x,axis.z)
	actor.jump=jump_now
	actor.simulate(1.0/60.0,true)
	await physics_frame


func go(target: Vector3, jump_at: float) -> void:
	var jumped := false
	for tick in 95:
		var d := target-actor.position
		d.y=0
		var trigger := not jumped and jump_at>0 and d.length()<jump_at and actor.is_on_floor()
		if trigger: jumped=true
		await step(d.normalized() if d.length()>.045 else Vector3.ZERO,trigger)
		if d.length()<.05 and actor.is_on_floor(): break
	for tick in 8: await step(Vector3.ZERO)


func timed_trip(bay: Dictionary, via: Array, outwards: Vector3) -> Dictionary:
	actor.locked=false
	actor.dress(bay.kind,Color.WHITE)
	actor.position=Vector3(-21.6,.025,7.45)
	actor.velocity=Vector3.ZERO
	actor.facing=0
	var target:=Vector3.ZERO
	for slot: Array in bay.slots:
		var p:=Vector3(slot[0],bay.floor+bay.rise,slot[1])
		var occupied:=false
		for label: String in bay.members:
			if room.store.layout.poses[label].visible and room.store.layout.poses[label].position.distance_to(p)<.05: occupied=true
		if not occupied: target=p
	via.append(Vector3(target.x,bay.floor,target.z)+outwards*1.6)
	via.append(target)
	var ticks:=0
	var jumped:=false
	if target==Vector3.ZERO: return {"bay":bay.zone,"fully_stocked":true,"pass":true}
	for waypoint: Vector3 in via:
		for tick in 1200:
			var delta:=waypoint-actor.position
			delta.y=0
			if delta.length()<.095 and absf(waypoint.y-actor.position.y)<.16: break
			if ticks>=2100: return {"bay":bay.zone,"pass":false,"stopped":str(actor.position),"wanted":str(waypoint)}
			var trigger: bool=waypoint==target and bay.rise>0 and not jumped and delta.length()<1.40 and actor.is_on_floor()
			if trigger: jumped=true
			await step(delta.normalized() if delta.length()>.07 else Vector3.ZERO,trigger)
			ticks+=1
		if actor.position.distance_to(waypoint)>.21:
			return {"bay":bay.zone,"pass":false,"stopped":str(actor.position),"wanted":str(waypoint)}
	for tick in 5: await step(Vector3.ZERO)
	room.action("settle",0,0)
	return {"bay":bay.zone,"pass":actor.locked and actor.position.distance_to(target)<.18,
		"seconds_to_settle":(ticks+5)/60.0,"target":str(target)}


func inspect(bay: Dictionary, target: Vector3, approach: Vector3, index: int) -> Dictionary:
	var eye := Vector3.ZERO
	var result := {"bay":bay.zone,"kind":bay.kind,"target":[target.x,target.y,target.z],"pass":false}
	var arrival := target
	var access := target
	# Start on the aisle floor. Try the near and far lips of a shelf with
	# ordinary movement and the game's jump. Never place the actor in the bay.
	for distance: float in [1.95,1.66,1.36,1.04,2.45]:
		access=target+approach*distance
		access.y=bay.floor+.014
		for trigger: float in ([1.45,.91,1.92] if bay.rise>0 else [-1.0]):
			actor.position=access
			actor.velocity=Vector3.ZERO
			actor.facing=0
			actor.rotation=Vector3.ZERO
			for tick in 14: await step(Vector3.ZERO)
			if actor.position.distance_to(access)>.11 or not actor.is_on_floor(): continue
			if bay.has("footboard"):
				await go(target+Vector3(0,-.72,.99),1.0)
			await go(target,trigger)
			arrival=actor.position
			if arrival.distance_to(target)>.12: continue
			room.action("settle",0,0)
			if actor.locked: break
		if actor.locked: break
	result.arrival=[arrival.x,arrival.y,arrival.z]
	if not actor.locked: return result
	var aim := actor.position+Vector3.UP*actor.extent.y*.58
	var space := room.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D
	# Check first hit from standing eye height with the production tag mask.
	# A low shelf can require looking along the shelf from farther down the aisle.
	var side := Vector3(approach.z,0,-approach.x)
	var standing:=PhysicsShapeQueryParameters3D.new()
	var capsule:=CapsuleShape3D.new()
	capsule.height=1.72
	capsule.radius=.32
	standing.shape=capsule
	standing.collision_mask=1
	for dist: float in [3.1,4.3,2.0,5.2,1.14]:
		for dx: float in [.65,-.65,0.0,1.25,-1.25,2.25,-2.25]:
			var p := target+approach*dist+side*dx
			p.y=bay.floor+1.63
			var floor_hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p,p-Vector3.UP*1.9,1))
			if floor_hit.is_empty() or absf(floor_hit.position.y-bay.floor)>.06: continue
			standing.transform=Transform3D(Basis.IDENTITY,floor_hit.position+Vector3.UP*.87)
			if not space.intersect_shape(standing,1).is_empty(): continue
			var q:=PhysicsRayQueryParameters3D.create(p,aim,3)
			if space.intersect_ray(q).get("collider")==actor:
				eye=p
				break
		if eye!=Vector3.ZERO: break
	var sample: MeshInstance3D=room.library[bay.kind]
	var prop: MeshInstance3D=actor.visual.get_child(0)
	result.same_mesh=prop.mesh==sample.mesh
	result.visible_to_hunter=eye!=Vector3.ZERO
	if capture and eye!=Vector3.ZERO:
		camera.position=eye
		camera.look_at(aim+Vector3.UP*.06)
		camera.force_update_transform()
		if index in [0,4,10,12,15,19,27]:
			actor.visual.hide()
			for frame in 4: RenderingServer.force_draw()
			var empty_path:=out.path_join("%02d_%s_empty.jpg"%[index,bay.kind])
			if root.get_texture().get_image().save_jpg(empty_path,.91)!=OK: success=false
			actor.visual.show()
		for frame in 4: RenderingServer.force_draw()
		var path:=out.path_join("%02d_%s.jpg"%[index,bay.kind])
		if root.get_texture().get_image().save_jpg(path,.91)!=OK: success=false
	room.append_stroke(1,room.serial,PackedVector2Array([Vector2(.23,.45),Vector2(.75,.51)]),
		preload("res://paint_pad.gd").PALETTE[1])
	result.paint=actor.strokes.size()==1 and is_instance_valid(actor.paint_face)
	room.action("wipe",0,0)
	room.action("settle",0,0)
	await go(access,-1)
	result.exit=[actor.position.x,actor.position.y,actor.position.z]
	result.exit_ok=actor.position.distance_to(access)<.18 and not actor.locked
	result.pass=result.exit_ok and result.same_mesh and result.visible_to_hunter and result.paint
	return result


func article_slots(bays: Array) -> void:
	var needed: Dictionary={}
	for bay: Dictionary in bays:
		if bay.kind in ["suitcase","periodical","umbrella"]:
			needed[bay.zone]=range(bay.slots.size())
	var layout=room.store.layout
	var count:=0
	for seed_value in range(1205,1405):
		layout.start_round(seed_value)
		await physics_frame
		await physics_frame
		for bay: Dictionary in bays:
			if not needed.has(bay.zone): continue
			var real: Array=[]
			for member: String in bay.members:
				var body: StaticBody3D=layout.poses[member]
				if body.visible: real.append(body.position)
			if real.is_empty(): continue
			for slot: int in needed[bay.zone].duplicate():
				var coord: Array=bay.slots[slot]
				var target:=Vector3(coord[0],bay.floor+bay.rise,coord[1])
				if target in real: continue
				actor.locked=false
				actor.dress(bay.kind,Color.WHITE)
				var result:=await inspect(bay,target,Vector3(bay.approach[0],0,bay.approach[1]),count)
				result["seed"]=seed_value
				result["slot"]=slot
				result["real_neighbours"]=real.size()
				results.append(result)
				needed[bay.zone].erase(slot)
				count+=1
				if not result.pass: print("Blocked mixed bay ",result)
				success=success and result.pass
			if needed[bay.zone].is_empty(): needed.erase(bay.zone)
		if needed.is_empty(): break
	success=success and needed.is_empty() and count>0
	var f:=FileAccess.open(out.path_join("article_positions.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"checks":results,"unvisited":needed,"pass":success},"  "))
	print("New article positions beside real stock ",count," pass=",success)
	quit(0 if success else 1)


func audit_stairs() -> void:
	for kind: String in room.library:
		actor.dress(kind,Color.WHITE)
		for cx: float in [-25.0,24.0]:
			var path: Array[Vector3]=[Vector3(cx-1.125,0,-1.6)]
			for level: float in [0.0,4.2]:
				path.append_array([Vector3(cx-1.125,level,-1.6),Vector3(cx-1.125,level+2.1,-7.94),
					Vector3(cx+1.125,level+2.1,-7.94),Vector3(cx+1.125,level+4.2,-1.6)])
			var start:=path[0]
			actor.position=start+Vector3.UP*.015
			actor.velocity=Vector3.ZERO
			for direction: String in ["up","down"]:
				var ok:=true
				for point: Vector3 in path:
					for tick in 220:
						var delta:=point-actor.position
						delta.y=0
						if delta.length()<.10 and absf(actor.position.y-point.y)<.16: break
						await step(delta.normalized() if delta.length()>.07 else Vector3.ZERO)
					if actor.position.distance_to(point)>.21:
						ok=false
						print("Stair blocked ",kind," ",cx," ",direction," ",actor.position," -> ",point)
						break
				results.append({"kind":kind,"stair_x":cx,"direction":direction,"pass":ok})
				success=success and ok
				path.reverse()
	var f:=FileAccess.open(out.path_join("prop_stairs.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(results,"  "))
	print("Prop stairs ",results.size()," passed=",success)
	quit(0 if success else 1)


func run() -> void:
	var args:=OS.get_cmdline_user_args()
	out=args[0]
	DirAccess.make_dir_recursive_absolute(out)
	capture="--photos" in args
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(args[2])
	room.create_room()
	room.set_physics_process(false)
	room.view.set_process(false)
	room.ui.hide()
	room.phase="seek"
	actor=room.spawn_actor(1)
	camera=Camera3D.new()
	room.add_child(camera)
	camera.fov=66
	camera.current=true
	var bays: Array=JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var layout=room.store.layout
	if "--article-positions" in args:
		await article_slots(bays)
		return
	if "--prop-stairs" in args:
		await audit_stairs()
		return
	if "--from-entrance" in args:
		for bay: Dictionary in bays:
			var route: Array=[]
			if bay.zone=="Tea and bakery aisle":
				route=[Vector3(-21.65,0,6.55),Vector3(-21.65,0,-1.5),Vector3(-7.8,0,-1.5),Vector3(-7.8,0,-3.90)]
			elif bay.zone=="Upper delivery trucks":
				route=[Vector3(-21.65,0,6.55),Vector3(11,0,6.55),Vector3(11,0,-1.50),
					Vector3(22.875,0,-1.60),Vector3(22.875,2.10,-7.94),Vector3(25.125,2.10,-7.94),
					Vector3(25.125,4.20,-1.60),Vector3(26.72,4.2,.90)]
			elif bay.zone in ["Watch repair collection table","Reading stools west"]:
				route=[Vector3(-21.65,0,6.55),Vector3(-21.65,0,-1.6)]
				for floor_y: float in [0.0,4.2]:
					route.append_array([Vector3(-26.125,floor_y,-1.6),Vector3(-26.125,floor_y+2.1,-7.94),
						Vector3(-23.875,floor_y+2.1,-7.94),Vector3(-23.875,floor_y+4.2,-1.6)])
				if bay.zone=="Reading stools west":
					route.append_array([Vector3(-20.8,8.4,-1.6),Vector3(-20.8,8.4,4.25)])
				else: route.append(Vector3(-14.2,8.4,-1.6))
			else: continue
			var r:=await timed_trip(bay,route,Vector3.BACK)
			results.append(r)
			success=success and r.pass
		var trips:=FileAccess.open(out.path_join("from_entrance.json"),FileAccess.WRITE)
		trips.store_string(JSON.stringify(results,"  "))
		trips.close()
		print("Default spawn to shelf and upstairs ",results)
		quit(0 if success else 1)
		return
	for index in bays.size():
		var bay: Dictionary=bays[index]
		actor.locked=false
		actor.dress(bay.kind,Color.WHITE)
		var vacant: Array[Vector3]=[]
		for slot: Array in bay.slots:
			var point:=Vector3(slot[0],bay.floor+bay.rise,slot[1])
			var empty:=true
			for name: String in bay.members:
				if layout.poses[name].visible and layout.poses[name].position.distance_to(point)<.05: empty=false
			if empty: vacant.append(point)
		if vacant.is_empty(): results.append({"bay":bay.zone,"fully_stocked":true,"pass":true})
		for point in vacant:
			actor.locked=false
			var result:=await inspect(bay,point,Vector3(bay.approach[0],0,bay.approach[1]),results.size())
			results.append(result)
			if not result.pass:
				success=false
				print("BLOCKED ",result)
	var report:=FileAccess.open(out.path_join("landings.json"),FileAccess.WRITE)
	report.store_string(JSON.stringify({"seed":layout.round_seed,"forms":room.library.keys(),"checks":results},"  "))
	report.close()
	print("Hider routes ",results.size()," passed=",success)
	quit(0 if success else 1)
