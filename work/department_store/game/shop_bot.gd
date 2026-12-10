extends RefCounted

const Actor = preload("res://shop_actor.gd")
const ShopMap = preload("res://bot_map.gd")
var path := PackedVector3Array()
var step := 0
var bay := {}
var rejected := {}
var last_distance := INF
var stalled := 0.0
var jump_delay := 0.0
var scan_delay := .45
var inspect_delay := 4.0
var linger := 0.0
var last_seen := {}
var tagged_stock := {}
var audited_stock := PackedVector3Array()
var patrol_count := 0
var sense_direction := Vector3.ZERO
var whistle_target := Vector3.INF
var next_reaction := 0.0


func choose_bay(a: Actor, map: ShopMap) -> void:
	var options: Array=map.vacancies.get(a.form,[]).duplicate()
	# Prefer nearby matching stock but vary the destination between rounds.
	var weights := {}
	for option: Dictionary in options:
		var offset: Vector3=option.aisle-a.position
		weights[option.point]=Vector2(offset.x,offset.z).length()+absf(offset.y)*4+randf_range(0,15)
	options.sort_custom(func(left,right): return weights[left.point]<weights[right.point])
	for option: Dictionary in options:
		if map.reserved.has(option.point) or rejected.has(option.point): continue
		var walk := map.route(a.position,option.aisle)
		if walk.is_empty(): continue
		bay=option
		map.reserved[bay.point]=a.peer_id
		path=walk
		path.append(bay.aisle)
		if bay.step: path.append(bay.point+Vector3(0,-.72,.99))
		path.append(bay.point)
		return


func choose_patrol(a: Actor, map: ShopMap) -> void:
	var floor_no := clampi(roundi(a.position.y/4.2),0,2)
	if patrol_count%3==2: floor_no=(floor_no+randi_range(1,2))%3
	patrol_count+=1
	if whistle_target!=Vector3.INF:
		path=map.route(a.position,whistle_target)
		whistle_target=Vector3.INF
		if not path.is_empty(): return
	var options := map.patrol.duplicate()
	options.shuffle()
	if sense_direction!=Vector3.ZERO:
		# Only the cardinal direction from the normal ten-second sense pulse.
		options.sort_custom(func(left,right):
			return (left-a.position).dot(sense_direction)>0 and (right-a.position).dot(sense_direction)<=0)
		sense_direction=Vector3.ZERO
	for target in options:
		if roundi(target.y/4.2)!=floor_no or target.distance_to(a.position)<5: continue
		path=map.route(a.position,target)
		if not path.is_empty(): return


func reset_route() -> void:
	path.clear()
	step=0
	stalled=0
	last_distance=INF


func walk(room, a: Actor, map: ShopMap, delta: float) -> void:
	a.move_input=Vector2.ZERO
	a.last_input=0
	if a.locked: return
	if path.is_empty():
		if a.hunter or a.form=="cat": choose_patrol(a,map)
		else: choose_bay(a,map)
		if path.is_empty():
			if not a.hunter and a.is_on_floor():
				room.accept_action(a.peer_id,room.serial,"settle",a.yaw,0)
			return
	var goal := path[step]
	var d := goal-a.position
	var distance := Vector2(d.x,d.z).length()
	var merch_step := not a.hunter and not bay.is_empty() and step>=path.size()-(2 if bay.step else 1)
	var final := step==path.size()-1
	var tolerance := .075 if merch_step else .20
	if distance<tolerance and absf(d.y)<(.10 if merch_step else .36):
		if final:
			if a.hunter:
				linger=randf_range(.65,1.4)
				a.yaw+=randf_range(-1.6,1.6)
			elif a.is_on_floor():
				room.accept_action(a.peer_id,room.serial,"settle",a.yaw,0)
				if not a.locked and not bay.is_empty():
					rejected[bay.point]=true
					map.reserved.erase(bay.point)
					bay={}
			else: return
			reset_route()
		else:
			step+=1
			last_distance=INF
			stalled=0
		return
	if distance+.035<last_distance:
		last_distance=distance
		stalled=0
	else: stalled+=delta
	if stalled>2.4:
		if not bay.is_empty():
			rejected[bay.point]=true
			map.reserved.erase(bay.point)
			bay={}
		reset_route()
		return
	if merch_step and d.y>.08 and distance<1.40 and a.is_on_floor() and jump_delay<=0:
		room.accept_action(a.peer_id,room.serial,"jump",a.yaw,0)
		jump_delay=.40
	if distance>tolerance:
		a.yaw=atan2(-d.x,-d.z)
		a.move_input=Vector2.UP*clampf(distance*3,.16,1)
		a.sprinting=a.form=="cat" and next_reaction>0


func visible(room, a: Actor, point: Vector3, body: Object=null) -> bool:
	var eye := a.position+Vector3.UP*1.63
	var d := point-eye
	if d.length_squared()>14.5*14.5: return false
	if Vector3.FORWARD.rotated(Vector3.UP,a.yaw).dot(Vector3(d.x,0,d.z).normalized())<.5: return false
	var ray := PhysicsRayQueryParameters3D.create(eye,point,7,[a.get_rid()])
	var hit: Dictionary=room.get_world_3d().direct_space_state.intersect_ray(ray)
	return hit.is_empty() or hit.collider==body


func inspect(room, a: Actor, map: ShopMap) -> void:
	var observed := {}
	var suspects: Array[Vector3]=[]
	var moving: Array[Vector3]=[]
	for other: Actor in room.actors.values():
		if other.hunter or other.hp<=0: continue
		var point := other.position+Vector3.UP*other.extent.y*.53
		if not visible(room,a,point,other): continue
		observed[other.peer_id]=point
		if last_seen.has(other.peer_id) and last_seen[other.peer_id].distance_to(point)>.22:
			moving.append(point)
		else: suspects.append(point)
	last_seen=observed
	if a.cooldown>0 or (moving.is_empty() and inspect_delay>0): return
	var target: Vector3
	if moving.is_empty():
		for copy: Actor in room.copies.values():
			var look:=copy.position+Vector3.UP*copy.extent.y*.5
			if visible(room,a,look,copy): suspects.append(look)
		for item in map.stock:
			var p: Vector3=item.point
			if tagged_stock.has(p) or a.position.distance_squared_to(p)>200: continue
			var sample: MeshInstance3D=room.library[item.kind]
			var extent: AABB=Transform3D(sample.basis.orthonormalized(),Vector3.ZERO)*sample.mesh.get_aabb()
			var point := p+Vector3.UP*extent.size.y*.53
			if visible(room,a,point,item.body): suspects.append(point)
		if suspects.is_empty(): return
		target=suspects.pick_random()
		if not audited_stock.is_empty():
			var group:=suspects.filter(func(p):
				for center in audited_stock:
					if center.distance_squared_to(p)<.04: return true
				return false)
			if not group.is_empty(): target=group.pick_random()
			audited_stock.clear()
	else: target=moving.pick_random()
	var d := (target-a.position-Vector3.UP*1.63).normalized()
	if a.ammo+a.reserve==0 and not room.in_frenzy(a.job) and (a.position+Vector3.UP*1.63).distance_to(target)>2:
		var approach:=map.route(a.position,target)
		if not approach.is_empty():
			reset_route()
			path=approach
			inspect_delay=clampf(a.position.distance_to(target)/5.0,1.0,3.0)
		return
	var previous_points := a.points
	room.accept_action(a.peer_id,room.serial,"shot",atan2(-d.x,-d.z),asin(clampf(d.y,-1,1)))
	if a.points==previous_points:
		for item in map.stock:
			if Vector2(item.point.x-target.x,item.point.z-target.z).length()<.12: tagged_stock[item.point]=true
	inspect_delay=randf_range(9,17) if not room.in_frenzy(a.job) else randf_range(.5,1.5)
	linger=.55


func heard_whistle(a: Actor,at: Vector3) -> void:
	reset_route()
	whistle_target=Vector3(at.x,a.position.y,at.z) if absf(at.y-a.position.y)<2 else at
	linger=0


func hear_footstep(room, a: Actor, at: Vector3) -> void:
	if a.hunter or a.hp<=0 or a.used or next_reaction>0: return
	if absf(a.position.y-at.y)>2 or a.position.distance_squared_to(at)>36: return
	next_reaction=3
	if a.form=="cat":
		a.locked=false
		reset_route()
		a.jump=a.is_on_floor()
		return
	var before:=a.copy_count
	room.accept_action(a.peer_id,room.serial,"skill",a.yaw,0)
	if a.used or a.copy_count>before:
		if room.bot_map and not bay.is_empty():
			rejected[bay.point]=true
			room.bot_map.reserved.erase(bay.point)
		bay={}
		reset_route()


func tick(room, a: Actor, map: ShopMap, delta: float) -> void:
	if a.hunter and room.phase=="hide": return
	if a.job=="火力大师" and a.ammo<=2: room.use_skill(a)
	if a.audit_left>0:
		a.move_input=Vector2.ZERO
		a.last_input=0
		return
	next_reaction=maxf(0,next_reaction-delta)
	jump_delay-=delta
	linger-=delta
	if linger<=0: walk(room,a,map,delta)
	else: a.move_input=Vector2.ZERO
	if not a.hunter: return
	scan_delay-=delta
	inspect_delay-=delta
	if scan_delay<=0:
		scan_delay=.45
		if a.job=="验货员" and a.skill_left<=0 and not room.stock_check.examine(room,a,a.yaw,a.pitch).is_empty():
			room.use_skill(a)
			return
		inspect(room,a,map)
