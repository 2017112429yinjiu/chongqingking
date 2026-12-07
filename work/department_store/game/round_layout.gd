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
	var counts := density_counts(rng)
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
		shuffle_with(order,rng)
		var available := range(pool.members.size())
		if counts.has(pool_id):
			shuffle_with(available,rng)
			available.resize(counts[pool_id])
		for i in range(pool.members.size()):
			var slot: int = order[i]
			var half_turn: bool = pool.half_turn and rng.randi_range(0,1)==1
			items.append({"pool":pool_id, "object":pool.members[i].name, "slot":slot,
				"position_m":pool.slots[slot], "yaw_degrees":180 if half_turn else 0,"active":i in available})
	return items


func shuffle_with(list: Array, rng: RandomNumberGenerator) -> void:
	for i in range(list.size()-1,0,-1):
		var j := rng.randi_range(0,i)
		var swap: Variant=list[i]
		list[i]=list[j]
		list[j]=swap


func density_counts(rng: RandomNumberGenerator) -> Dictionary:
	var counts := {}
	var by_kind := {}
	var by_area := {}
	var reserved := {}
	for id: String in POOLS.data:
		var pool: Dictionary=POOLS.data[id]
		if not pool.has("density"): continue
		if not by_kind.has(pool.kind): by_kind[pool.kind]=[]
		if not by_area.has(pool.density): by_area[pool.density]=[]
		by_kind[pool.kind].append(id)
		by_area[pool.density].append(id)
		counts[id]=rng.randi_range(1 if pool.slots.size()>=4 else 0,pool.members.size())
	# Every draw still has a genuine article and a place for a second one nearby.
	for choices: Array in by_kind.values():
		var id: String=choices[rng.randi_range(0,choices.size()-1)]
		counts[id]=rng.randi_range(1,POOLS.data[id].members.size()-1)
		reserved[id]=true
	for choices: Array in by_area.values():
		var free: Array=choices.filter(func(id): return not reserved.has(id))
		shuffle_with(free,rng)
		if free.size()>=2:
			counts[free[0]]=POOLS.data[free[0]].members.size()
			var cap: int=POOLS.data[free[1]].slots.size()
			counts[free[1]]=maxi(0,cap-rng.randi_range(2,mini(3,cap)))
	return counts


func vacancy_masks(items: Array[Dictionary]) -> Dictionary:
	var masks := {}
	for entry in items:
		if not POOLS.data[entry.pool].has("density"): continue
		var mask: int=masks.get(entry.pool,0)
		if entry.active: mask |= 1 << int(entry.slot)
		masks[entry.pool]=mask
	return masks


func new_vacancies(old: Dictionary, fresh: Dictionary) -> bool:
	var changed := {}
	var types := {}
	var total := {}
	for key: String in old:
		var area: String=POOLS.data[key].density
		total[area]=int(total.get(area,0))+1
		var kind: String=POOLS.data[key].kind
		if not types.has(kind): types[kind]=false
		if old[key]!=fresh[key]:
			changed[area]=int(changed.get(area,0))+1
			types[kind]=true
	if false in types.values(): return false
	for area: String in total:
		if int(changed.get(area,0))*2<total[area]: return false
	return true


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
		var active: bool=entry.get("active",true)
		body.visible=active
		body.collision_layer=1 if active else 0
		body.collision_mask=body.collision_layer
		body.position = point(entry.position_m)
		body.rotation.y = deg_to_rad(entry.yaw_degrees)
		body.reset_physics_interpolation()


func next_round() -> void:
	var old:=vacancy_masks(placements)
	while true:
		var next:=randi()
		if arrangement_index(next)==arrangement_index(round_seed): continue
		var items:=deal(next)
		if new_vacancies(old,vacancy_masks(items)):
			apply_placements(next,items)
			return


func manifest() -> Dictionary:
	return {"map":"department_store_lan_01","seed":round_seed,"items":placements}


func overlaps_walker(walker_shape: CollisionShape3D) -> bool:
	var capsule: CapsuleShape3D = walker_shape.shape
	var half_segment := capsule.height*.5-capsule.radius
	# Every movable collider is an upright box. Use its new transform directly
	# so a preview key can keep the camera in place before the next physics tick.
	for body: StaticBody3D in poses.values():
		if not body.visible: continue
		for child in body.get_children():
			if child is CollisionShape3D:
				var half: Vector3 = child.shape.size*.5
				var local: Vector3 = child.to_local(walker_shape.global_position).abs()
				var gap := (local-half-Vector3.UP*half_segment).max(Vector3.ZERO)
				if gap.length_squared() < capsule.radius*capsule.radius-.0001:
					return true
	return false
