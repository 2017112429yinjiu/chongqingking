extends RefCounted

# Sample the actual round's collision. A grid point needs both a floor and a
# clear walking envelope. Only the two authored staircases connect storeys.
const STEP := .8
const WIDTH := 79
const DEPTH := 29
var graph := AStar3D.new()
var vacancies := {}
var reserved := {}
var stock: Array[Dictionary] = []
var patrol: Array[Vector3] = []


func build(space: PhysicsDirectSpaceState3D, layout: Node3D) -> void:
	var box := BoxShape3D.new()
	box.size=Vector3(.98,1.57,.98)
	var clearance := PhysicsShapeQueryParameters3D.new()
	clearance.shape=box
	clearance.collision_mask=1
	var floor_ray := PhysicsRayQueryParameters3D.new()
	floor_ray.collision_mask=1
	for level in 3:
		for z in DEPTH:
			for x in WIDTH:
				var p := Vector3((x-39)*STEP,level*4.2,(z-14)*STEP)
				floor_ray.from=p+Vector3.UP*.12
				floor_ray.to=p-Vector3.UP*.20
				var floor_hit := space.intersect_ray(floor_ray)
				if floor_hit.is_empty() or floor_hit.normal.y<.93: continue
				clearance.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.82)
				if not space.intersect_shape(clearance,1).is_empty(): continue
				var id := (level*DEPTH+z)*WIDTH+x
				graph.add_point(id,p)
				if x>0 and graph.has_point(id-1): graph.connect_points(id,id-1)
				if z>0 and graph.has_point(id-WIDTH): graph.connect_points(id,id-WIDTH)
				if x>0 and z>0 and graph.has_point(id-1) and graph.has_point(id-WIDTH) and graph.has_point(id-WIDTH-1):
					graph.connect_points(id,id-WIDTH-1)
					graph.connect_points(id-1,id-WIDTH)
	# The duty booth door is 90 cm wide. Its centre falls between grid rows.
	var booth := graph.get_closest_point(Vector3(-26.4,0,8.28))
	var hall := graph.get_closest_point(Vector3(-23.2,0,8.28))
	for x: float in [-25.65,-23.85]:
		var door := graph.get_available_point_id()
		graph.add_point(door,Vector3(x,0,8.28))
		graph.connect_points(booth,door)
		booth=door
	graph.connect_points(booth,hall)
	for level in 2:
		for cx: float in [-25.0,24.0]:
			var y := level*4.2
			var lower := Vector3(cx-1.125,y,-1.6)
			var upper := Vector3(cx+1.125,y+4.2,-1.6)
			var start := graph.get_closest_point(lower)
			var end := graph.get_closest_point(upper)
			for p: Vector3 in [lower,Vector3(lower.x,y+2.1,-7.94),Vector3(upper.x,y+2.1,-7.94),upper]:
				var id := graph.get_available_point_id()
				graph.add_point(id,p)
				graph.connect_points(start,id)
				start=id
			graph.connect_points(start,end)
	var masks: Dictionary=layout.vacancy_masks(layout.placements)
	var displayed := {}
	for entry: Dictionary in layout.placements:
		if masks.has(entry.pool) and entry.active:
			displayed[layout.point(entry.position_m)]=layout.poses[entry.object]
	for pool_id: String in masks:
		var pool: Dictionary=layout.POOLS.data[pool_id]
		var side := Vector3(pool.approach[0],0,pool.approach[1])
		var floor_y := roundf(float(pool.slots[0][1])/4.2)*4.2
		var aisle := Vector3.ZERO
		for i in pool.slots.size():
			var p: Vector3=layout.point(pool.slots[i])
			var approach := p+side*1.65
			approach.y=floor_y
			aisle+=approach
			if int(masks[pool_id]) & (1<<i):
				stock.append({"point":p,"kind":pool.kind,"body":displayed[p]})
			elif int(masks[pool_id])!=0:
				if not vacancies.has(pool.kind): vacancies[pool.kind]=[]
				vacancies[pool.kind].append({"point":p,"aisle":approach,"step":pool_id.begins_with("counter_tops")})
		patrol.append(aisle/pool.slots.size())


func route(start: Vector3, end: Vector3) -> PackedVector3Array:
	var finish := graph.get_closest_point(end)
	if finish<0 or graph.get_point_position(finish).distance_to(end)>1.7: return []
	var raw := graph.get_point_path(graph.get_closest_point(start),finish)
	var path := PackedVector3Array()
	for p in raw:
		var n := path.size()
		if n>=2 and (path[n-1]-path[n-2]).normalized().dot((p-path[n-1]).normalized())>.999:
			path[n-1]=p
		else: path.append(p)
	return path
