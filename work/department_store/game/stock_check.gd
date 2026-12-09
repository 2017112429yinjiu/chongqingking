extends RefCounted

# Compare one existing retail bay at a time. Only things a cashier could see
# from the muzzle enter the count. Keys keep the sample stable during the hold.
var bays: Array[Dictionary]=[]

func bind(layout) -> void:
	bays.clear()
	var by_pool: Dictionary={}
	for entry: Dictionary in layout.placements:
		var pool: Dictionary=layout.POOLS.data[entry.pool]
		if not pool.has("density"): continue
		if not by_pool.has(entry.pool):
			var slots:=PackedVector3Array()
			for coords: Array in pool.slots: slots.append(layout.point(coords))
			var bay:={"pool":entry.pool,"kind":pool.kind,"slots":slots,"stock":[]}
			by_pool[entry.pool]=bay
			bays.append(bay)
		if entry.active:
			by_pool[entry.pool].stock.append(layout.poses[entry.object])

func fits_bay(point: Vector3, slots: PackedVector3Array) -> bool:
	for slot in slots:
		if absf(point.y-slot.y)<.45 and Vector2(point.x-slot.x,point.z-slot.z).length()<.8:
			return true
	return false

func examine(room, seeker, yaw: float, pitch: float) -> Dictionary:
	if not seeker: return {}
	var eye: Vector3=seeker.position+Vector3.UP*1.63
	var aim:=Vector3.FORWARD.rotated(Vector3.RIGHT,pitch).rotated(Vector3.UP,yaw)
	var space: PhysicsDirectSpaceState3D=room.get_world_3d().direct_space_state
	var best:=.955
	var result: Dictionary={}
	for bay: Dictionary in bays:
		var near_bay:=false
		for slot: Vector3 in bay.slots:
			if eye.distance_squared_to(slot)<52.0:
				near_bay=true
				break
		if not near_bay: continue
		var objects: Array=bay.stock.duplicate()
		for other in room.actors.values()+room.copies.values():
			if other.hp>0 and other.form==bay.kind and fits_bay(other.position,bay.slots):
				objects.append(other)
		var keys:=PackedStringArray()
		var points:=PackedVector3Array()
		var suspicious:=false
		var closest:=-1.0
		var size_m: Vector3=room.article_sizes[bay.kind]
		for body: CollisionObject3D in objects:
			if not body.visible: continue
			var center:=body.position+Vector3.UP*size_m.y*.5
			var offset:=center-eye
			if offset.length()>6.0 or aim.dot(offset.normalized())<.82: continue
			var hit:=space.intersect_ray(PhysicsRayQueryParameters3D.create(eye,center,7,[seeker.get_rid()]))
			if not hit.is_empty() and hit.collider!=body: continue
			closest=maxf(closest,aim.dot(offset.normalized()))
			keys.append(str(body.get_path()))
			points.append(center)
			if body is CharacterBody3D: suspicious=true
		if points.size()>=2 and points.size()<=4 and closest>best:
			best=closest
			keys.sort()
			result={"keys":keys,"points":points,"size":size_m,"suspect":suspicious}
	return result
