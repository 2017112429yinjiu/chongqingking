extends Node3D

const PREVIEW_A := 1205
const PREVIEW_B := 1210
const POOLS = preload("res://layout_slots.json")
var poses := {}
var placements: Array[Dictionary] = []
var round_seed: int


func arrangement_index(value: int) -> int:
	return 1 - posmod(value,2)


func point(coords: Array) -> Vector3:
	return Vector3(coords[0],coords[1],coords[2])


func bind(model: Node3D) -> void:
	for pool: Dictionary in POOLS.data.values():
		for entry: Dictionary in pool.members:
			var model_part: Node3D = model.find_child(entry.name,true,false)
			assert(model_part != null, "Missing layout object " + str(entry.name))
			var body := StaticBody3D.new()
			add_child(body)
			body.position = point(entry.home)
			model_part.reparent(body,true)
			poses[entry.name] = body


func deal(value: int) -> Array[Dictionary]:
	var rng := RandomNumberGenerator.new()
	rng.seed = value
	var items: Array[Dictionary] = []
	for pool_id: String in POOLS.data:
		var pool: Dictionary = POOLS.data[pool_id]
		if pool.has("arrangements"):
			var arrangement: Array = pool.arrangements[arrangement_index(value)]
			for i in range(pool.members.size()):
				var slot := int(arrangement[i][0])
				items.append({"pool":pool_id, "object":pool.members[i].name, "slot":slot,
					"position_m":pool.slots[slot], "yaw_degrees":int(arrangement[i][1])})
			continue
		var order := range(pool.slots.size())
		for i in range(order.size()-1,0,-1):
			var j := rng.randi_range(0,i)
			var old: int = order[i]
			order[i] = order[j]
			order[j] = old
		for i in range(pool.members.size()):
			var slot: int = order[i]
			var half_turn: bool = pool.half_turn and rng.randi_range(0,1)==1
			items.append({"pool":pool_id, "object":pool.members[i].name, "slot":slot,
				"position_m":pool.slots[slot], "yaw_degrees":180 if half_turn else 0})
	return items


func changed_pools(next: Array[Dictionary]) -> int:
	var changed := {}
	for i in range(next.size()):
		if next[i].slot != placements[i].slot or next[i].yaw_degrees != placements[i].yaw_degrees:
			changed[next[i].pool] = true
	return changed.size()


func start_round(value: int) -> void:
	apply_placements(value,deal(value))


func apply_placements(value: int, authoritative: Array) -> void:
	placements = []
	placements.assign(authoritative)
	round_seed = value
	for entry in placements:
		var body: StaticBody3D = poses[entry.object]
		body.position = point(entry.position_m)
		body.rotation.y = deg_to_rad(entry.yaw_degrees)
		body.reset_physics_interpolation()


func next_round() -> void:
	var next := randi()
	while arrangement_index(next)==arrangement_index(round_seed) or changed_pools(deal(next)) < 2:
		next = randi()
	start_round(next)


func manifest() -> Dictionary:
	return {"map":"department_store_lan_01","seed":round_seed,"items":placements}


func overlaps_walker(walker_shape: CollisionShape3D) -> bool:
	var capsule: CapsuleShape3D = walker_shape.shape
	var half_segment := capsule.height*.5-capsule.radius
	# Every movable collider is an upright box. Use its new transform directly
	# so a preview key can keep the camera in place before the next physics tick.
	for body: StaticBody3D in poses.values():
		for child in body.get_children():
			if child is CollisionShape3D:
				var half: Vector3 = child.shape.size*.5
				var local: Vector3 = child.to_local(walker_shape.global_position).abs()
				var gap := (local-half-Vector3.UP*half_segment).max(Vector3.ZERO)
				if gap.length_squared() < capsule.radius*capsule.radius-.0001:
					return true
	return false
