extends SceneTree

var player: CharacterBody3D
var checks: Array = []
var failed := false
var samples := 0
var max_step := 0.0
var largest_step_path := []
var output: String

# Record the existing walking camera only after the controller reaches the
# waypoint. Positions below are look targets in the normal scene.
const WALK_VIEWS := {
	2:["01_duty",Vector3(-24.84,1.17,11.77)],
	7:["02_main_stair",Vector3(-23.875,4.3,-1.6)],
	16:["03_atrium",Vector3(-1,1.2,8.5)],
	17:["04_tea",Vector3(.8,4.94,-9)],
	21:["05_water",Vector3(18.65,5.19,10.65)],
	26:["06_service_stair",Vector3(22.875,.85,-1.6)],
	31:["07_receiving",Vector3(17.9,1.2,10.2)],
}


func _initialize() -> void:
	call_deferred("run")


func check(label: String, ok: bool, details: Variant) -> void:
	checks.append({"check": label, "ok": ok, "details": details})
	if not ok:
		failed = true
		print("FAILED ", label, " ", details)


func inside(p: Vector3) -> bool:
	return absf(p.x) < 31.85 and absf(p.z) < 11.85 and p.y > -0.1 and p.y < 8.7


func walk_to(target: Vector3) -> bool:
	var old := player.position
	var toward := Vector2(target.x-old.x, target.z-old.z)
	var budget := ceili(toward.length() * 26) + 70
	Input.action_press("walk_forward")
	for tick in range(budget):
		toward = Vector2(target.x-player.position.x, target.z-player.position.z)
		if toward.length() < 0.11:
			break
		player.rotation.y = atan2(-toward.x, -toward.y)
		await physics_frame
		samples += 1
		var step_height:=absf(player.position.y-old.y)
		if step_height>max_step:
			max_step=step_height
			largest_step_path=[str(old),str(player.position),str(target)]
		if not inside(player.position):
			break
		old = player.position
	Input.action_release("walk_forward")
	await physics_frame
	return player.position.distance_to(target) < 0.23 and inside(player.position)


func photograph(index: int) -> void:
	var eye: Camera3D = player.get_node("Eye")
	var saved := eye.transform
	eye.look_at(WALK_VIEWS[index][1])
	# The evidence run disables the automatic render loop between stops.
	await process_frame
	eye.force_update_transform()
	for frame in range(5):
		RenderingServer.force_draw()
	var image := root.get_texture().get_image()
	if image.save_jpg(output.path_join(WALK_VIEWS[index][0]+".jpg"), .92) != OK:
		failed = true
	eye.transform = saved


func push_boundary(label: String, start: Vector3, direction: Vector3, plane: float) -> void:
	player.position = start
	player.velocity = Vector3.ZERO
	for i in range(5):
		await physics_frame
	player.rotation.y = atan2(-direction.x, -direction.z)
	Input.action_press("walk_forward")
	for i in range(85):
		await physics_frame
	Input.action_release("walk_forward")
	var reached := player.position.dot(direction)
	check(label, reached < plane and reached > plane-.68 and inside(player.position), str(player.position))


func ray(start: Vector3, end: Vector3) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(start,end)
	query.exclude = [player.get_rid()]
	return player.get_world_3d().direct_space_state.intersect_ray(query)


func audit_shell() -> void:
	var missing := []
	var rays := 0
	for h in [0.5, 2.0, 3.65, 4.7, 6.5, 7.85,8.90,10.40,12.05]:
		for sign_value in [-1.0,1.0]:
			for n in range(-63,64):
				var start := Vector3(n*.5,h,sign_value*11.64)
				if ray(start,start+Vector3.BACK*sign_value*.8).is_empty():
					missing.append(str(start))
				rays += 1
			for n in range(-23,24):
				var start := Vector3(sign_value*31.64,h,n*.5)
				if ray(start,start+Vector3.RIGHT*sign_value*.8).is_empty():
					missing.append(str(start))
				rays += 1
	check("facade enclosure across three storeys", missing.is_empty(), {"rays":rays,"missing":missing})
	var left := Vector3(-28,1.7,-1.4)
	var right := Vector3(28,1.7,-1.4)
	var floor_a := ray(left,left+Vector3.DOWN*2.0)
	var floor_b := ray(right,right+Vector3.DOWN*2.0)
	check("indoor span for 50 m rule", not floor_a.is_empty() and not floor_b.is_empty()
			and absf(floor_a.position.y)<.05 and absf(floor_b.position.y)<.05, left.distance_to(right))
	var counter_hit := ray(Vector3(6.65,5.83,1.22),Vector3(-1,1.3,8.5))
	var sees_counter := counter_hit.is_empty()
	if not sees_counter:
		# A taller stack of goods can be the first visible surface of this counter.
		var body: StaticBody3D = counter_hit.collider
		var p: Vector3 = counter_hit.position
		sees_counter = body.get_parent()==current_scene.layout and absf(p.x+1)<2 and absf(p.z-8.5)<.58
	check("gallery sightline to goods counter",sees_counter,
		"unobstructed" if counter_hit.is_empty() else str(counter_hit.position))


func traverse(label: String, points: Array) -> void:
	for p: Vector3 in points:
		if not await walk_to(p):
			check(label,false,{"wanted":str(p),"stopped":str(player.position)})
			return
	check(label,true,points.size())


func gauge_shop_aisles() -> void:
	for x: float in [-14.0,.90]:
		var p := Vector3(x,.50,2.80)
		var merchandise := ray(p,p+Vector3.FORWARD*2.4)
		var glass_counter := ray(p,p+Vector3.BACK*2.4)
		var width := 0.0
		if not merchandise.is_empty() and not glass_counter.is_empty():
			width = glass_counter.position.z-merchandise.position.z
		check("counter clearance at half a metre high",width>1.2,{"x_m":x,"width_m":width})


func walk_to_cages(origin: Vector3) -> void:
	var layout = current_scene.layout
	for n in [1,2]:
		var cage: Vector3 = layout.poses["Store fitting - Goods lift roll cage "+str(n)].position
		var approach := cage+Vector3.BACK*.96
		if cage.x>26:
			# The pallet stands on the right of this cage in the east bay.
			approach.x-=.43
		var lane := Vector3(approach.x,0,-1.50)
		var waypoints := [origin,lane,approach,lane,origin]
		await traverse("service stair to open face of cage "+str(n)+" and back",waypoints)


func inspect_tea_seats() -> void:
	var layout = current_scene.layout
	var gap := []
	var facing := {}
	for pair in [["Counter","West booth"],["Window west","Window east"]]:
		var first: Vector3 = layout.poses["Tea service - "+pair[0]+" tea table"].position
		var second: Vector3 = layout.poses["Tea service - "+pair[1]+" tea table"].position
		gap.append(first.distance_to(second))
		for title: String in pair:
			var table: Vector3 = layout.poses["Tea service - "+title+" tea table"].position
			for number in [1,2]:
				var label := "Tea service - "+title+" chair "+str(number)
				var chair: StaticBody3D = layout.poses[label]
				for child in chair.get_children():
					if child is CollisionShape3D and is_equal_approx(child.shape.size.y,.41):
						var front: Vector3 = chair.global_position-child.global_position
						front.y = 0
						facing[label] = front.normalized().dot((table-chair.position).normalized())
	var together: bool = layout.arrangement_index(layout.round_seed)==1
	var spacing_ok: bool = (absf(gap[0]-1.17)<.01 and absf(gap[1]-1.17)<.01) if together else minf(gap[0],gap[1])>3.0
	check("tea tables joined or dispersed",spacing_ok,{"joined":together,"centres_m":gap})
	check("eight bamboo chairs face their tea table",facing.size()==8 and facing.values().min()>.95,facing)


func walk_tea_service(west: bool, origin: Vector3) -> void:
	var joined: bool = current_scene.layout.arrangement_index(current_scene.layout.round_seed)==1
	var route: Array
	if west:
		route=[Vector3(-21.15,4.2,1.1),Vector3(-21.82,4.2,-1.42),Vector3(-25.55,4.2,-1.42),
			Vector3(-25.55,4.2,4.08),Vector3(-29.25,4.2,4.08),Vector3(-31.10,4.2,4.08),
			Vector3(-21.72,4.2,4.08),Vector3(-21.72,4.2,8.30),Vector3(-31.10,4.2,8.30),
			Vector3(-21.72,4.2,8.30),Vector3(-21.72,4.2,4.08),Vector3(-21.72,4.2,1.10),
			Vector3(-21.82,4.2,-1.42),Vector3(-21.15,4.2,1.1)]
	else:
		route=[Vector3(11.5,4.2,-2.12),Vector3(16.15,4.2,-2.12),Vector3(19.99,4.2,-2.12),
			Vector3(19.99,4.2,-4.43)]
		if joined:
			route.append_array([Vector3(19.99,4.2,-5.19),Vector3(17.79,4.2,-5.19),Vector3(19.99,4.2,-5.19)])
		else:
			route.append_array([Vector3(18.18,4.2,-4.43),Vector3(19.99,4.2,-4.43)])
		route.append_array([Vector3(20.49,4.2,-6.60),Vector3(20.49,4.2,-10.94),
			Vector3(16.0,4.2,-10.94),Vector3(16.0,4.2,-6.60),Vector3(11.5,4.2,-6.60)])
	route.push_front(origin)
	route.append(origin)
	var label := "counter to kettle and west seats" if west else "pastry service to window seats"
	await traverse(label+" outbound",route)
	route.reverse()
	await traverse(label+" return",route)


func verify_placement() -> void:
	var layout = current_scene.layout
	var supports := StaticBody3D.new()
	supports.collision_layer = 1024
	supports.collision_mask = 0
	current_scene.add_child(supports)
	for node in current_scene.get_node("Whitebox").find_children("*","MeshInstance3D",true,false):
		var is_shelf := str(node.name).begins_with("Wall shelves ") or str(node.name).begins_with("Store fitting - High pallet rack") or str(node.name).begins_with("Disguise display - ") or str(node.name).begins_with("Market - ") or node.name=="Third floor with stair wells"
		if is_shelf or str(node.name).begins_with("Display counter") or str(node.name).begins_with("Tea table ") or node.name in ["Ground floor","Upper slab with atrium and stair wells","Soap and household paper aisle","Tea and bakery aisle","Enamel and sundries aisle","Receiving sorted dispatch","Upper tea service sideboard","Tea room spare linen","High entrance gift counter","Reading room newspaper desk","Travel room sample plinth"]:
			var shape := CollisionShape3D.new()
			shape.shape = node.mesh.create_trimesh_shape()
			supports.add_child(shape)
			shape.global_transform = node.global_transform
	await physics_frame
	await physics_frame
	var unsupported := []
	var collisions := []
	var checked := 0
	var space := player.get_world_3d().direct_space_state
	for entry in layout.placements:
		var body: StaticBody3D = layout.poses[entry.object]
		if not body.visible: continue
		var p := body.global_position
		# Probe the GLB shelf, glass counter top, table top or floor directly.
		var support_query := PhysicsRayQueryParameters3D.create(p+Vector3.UP*.013,p-Vector3.UP*.013,1024)
		if space.intersect_ray(support_query).is_empty():
			unsupported.append(entry.object)
		for collider in body.get_children():
			if not collider is CollisionShape3D:
				continue
			var query := PhysicsShapeQueryParameters3D.new()
			var smaller := BoxShape3D.new()
			smaller.size = collider.shape.size-Vector3.ONE*.014
			query.shape = smaller
			query.transform = collider.global_transform
			query.exclude = [body.get_rid(),player.get_rid()]
			query.collision_mask = 1
			var hits := space.intersect_shape(query)
			if not hits.is_empty():
				collisions.append([entry.object, str(hits[0].collider.get_path()),hits[0].shape])
			checked += 1
	check("movable objects on physical render surfaces",unsupported.is_empty(),{"count":layout.placements.size(),"missing":unsupported})
	check("movable boxes clear other solids",collisions.is_empty(),{"boxes":checked,"intersections":collisions})
	check("repeat seed reproduces full manifest",layout.placements==layout.deal(layout.round_seed),layout.round_seed)
	var manifest := FileAccess.open(output.path_join("layout.json"),FileAccess.WRITE)
	manifest.store_string(JSON.stringify(layout.manifest(),"  "))
	manifest.close()
	supports.queue_free()


func preview_keys() -> void:
	var layout = current_scene.layout
	player.position = Vector3(-11.5,0,6.55)
	for scenario in [[KEY_1,false],[KEY_2,false],[KEY_N,false],[KEY_1,true]]:
		var key: Key = scenario[0]
		var before: Array = layout.placements
		var occupied: bool = scenario[1]
		if occupied:
			# The cutting table occupies this point in A. Switching must recover safely.
			player.position = Vector3(-13.46,0,1.92)
		var previous := player.position
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.pressed = true
		Input.parse_input_event(event)
		await process_frame
		await physics_frame
		event = event.duplicate()
		event.pressed = false
		Input.parse_input_event(event)
		var valid: bool = layout.changed_pools(before)>=2 if key==KEY_N else layout.round_seed==(layout.PREVIEW_A if key==KEY_1 else layout.PREVIEW_B)
		check("preview key "+OS.get_keycode_string(key),valid,layout.round_seed)
		var expected := Vector3(-22,0,10.1) if key==KEY_N or occupied else previous
		check("preview eye position "+OS.get_keycode_string(key),player.position.distance_to(expected)<.09,str(player.position))


func service_rooms(photos: bool) -> void:
	# Begin on the public side. Cross each opening with the real walker and return.
	for door: Array in [
		["alterations",Vector3(-30.08,0,-3.48),-1,Vector3(-30.4,.95,-8.75)],
		["tea",Vector3(-7.15,4.2,-7.12),-1,Vector3(-7,4.97,-9)],
		["reading",Vector3(-26,8.4,1.20),1,Vector3(-28.0,9.64,5.91)],
		["travel",Vector3(29.51,8.4,-3.20),-1,Vector3(30.03,9.02,-9.68)],
		["clock",Vector3(-17.72,8.4,-3.72),-1,Vector3(-15.7,9.84,-10.92)]]:
		var opening: Vector3 = door[1]
		var inside_dir := Vector3.BACK*float(door[2])
		var outside := opening-inside_dir*1.15
		var approach := outside
		if door[0]=="tea":
			outside.z=-6.65
			approach=Vector3(-12,4.2,-6.65)
		player.position = approach+Vector3.UP*.02
		player.velocity = Vector3.ZERO
		player.reset_physics_interpolation()
		for tick in 6: await physics_frame
		var entered_aisle: bool = await walk_to(outside)
		var inward: bool = await walk_to(opening+inside_dir*.79)
		var eye: Camera3D = player.get_node("Eye")
		if photos:
			eye.look_at(door[3])
			for frame in 5: RenderingServer.force_draw()
			root.get_texture().get_image().save_jpg(output.path_join(door[0]+".jpg"),.93)
			eye.rotation=Vector3.ZERO
		var outward: bool = await walk_to(outside)
		var left_aisle: bool = await walk_to(approach)
		check(door[0]+" doorway both ways",entered_aisle and inward and outward and left_aisle,{"in":inward,"out":outward,"end":str(player.position)})
		var wall_start:=opening+Vector3.LEFT*1.37-inside_dir*.75+Vector3.UP*1.5
		check(door[0]+" wall blocks eye-level sight",not ray(wall_start,wall_start+inside_dir*1.4).is_empty(),str(wall_start))
	if photos:
		# Look across the retail floor at the freestanding magazine display.
		player.position=Vector3(10.3,8.43,3.95)
		player.velocity=Vector3.ZERO
		for i in 8: await physics_frame
		var eye: Camera3D=player.get_node("Eye")
		eye.look_at(Vector3(8.04,9.53,5.93))
		await process_frame
		eye.force_update_transform()
		for frame in 5: RenderingServer.force_draw()
		root.get_texture().get_image().save_jpg(output.path_join("stationery.jpg"),.93)


func shop_photo(label: String, target: Vector3) -> void:
	var eye: Camera3D=player.get_node("Eye")
	var saved:=eye.transform
	eye.look_at(target)
	await process_frame
	eye.force_update_transform()
	for i in 4: RenderingServer.force_draw()
	if root.get_texture().get_image().save_jpg(output.path_join(label+".jpg"),.93) != OK:
		failed=true
	eye.transform=saved


func sales_floor(photos: bool, reference: bool) -> void:
	var f:=8.4
	for west in [true,false]:
		var x: float=-25 if west else 24
		player.position=Vector3(x-1.125,4.225,-1.6)
		player.velocity=Vector3.ZERO
		player.reset_physics_interpolation()
		for tick in 6: await physics_frame
		await traverse("ascend "+("main" if west else "service")+" stair",[
			Vector3(x-1.125,6.3,-7.94),Vector3(x+1.125,6.3,-7.94),Vector3(x+1.125,f,-1.6)])
		if photos:
			await shop_photo("west-landing" if west else "east-landing",
				Vector3(-17.1,10.30,1.1) if west else Vector3(17.5,10.30,.2))
		if west:
			await traverse("clock shop from main stair",[
				Vector3(-20.72,f,-1.6),Vector3(-20.72,f,2.38),Vector3(-20.72,f,4.25),Vector3(-16.80,f,4.25)])
			if photos: await shop_photo("clock-counter",Vector3(-12.26,10.03,6.80))
			await traverse("clock shop side exit",[Vector3(-10.75,f,4.25),Vector3(-10.75,f,-1.69)])
			if photos: await shop_photo("bookshop-front",Vector3(-2.55,10.35,.9))
			await traverse("bookshop entrance and side exit",[Vector3(-2.25,f,-1.69),
				Vector3(-2.25,f,2.54),Vector3(-2.25,f,4.25),Vector3(10.32,f,4.25)])
			if photos: await shop_photo("retail-cross-aisle",Vector3(3.2,9.8,4.67))
			await traverse("stationery entrance and drafting counter",[Vector3(10.32,f,-1.69),
				Vector3(.95,f,-1.69),Vector3(.95,f,-6.99),Vector3(.95,f,-7.25),Vector3(4.20,f,-7.25)])
			if photos: await shop_photo("drafting-counter",Vector3(5.60,9.36,-8.86))
			await traverse("stationery side exit",[Vector3(10.32,f,-7.25)])
		else:
			await traverse("travel shop from service stair",[
				Vector3(20.30,f,-1.60),Vector3(20.30,f,2.43)])
			if photos: await shop_photo("travel-counter",Vector3(17.22,9.55,6.33))
			await traverse("travel shop side exit",[Vector3(20.30,f,4.25),Vector3(10.32,f,4.25)])
	if reference: return
	var bot_map:=preload("res://bot_map.gd").new()
	bot_map.build(player.get_world_3d().direct_space_state,current_scene.get_node("RoundLayout"))
	for start: Vector3 in [Vector3(-23.875,f,-1.60),Vector3(25.125,f,-1.60)]:
		for counter: Vector3 in [Vector3(-16.8,f,4.25),Vector3(-2.25,f,4.25),
				Vector3(20.3,f,4.25),Vector3(4.2,f,-7.25)]:
			var path:=bot_map.route(start,counter)
			check("AI from stair to shop counter",path.size()>1 and path[-1].distance_to(counter)<1.1,
				{"stair":str(start),"counter":str(counter),"waypoints":path.size()})
	# At standing height a merchandise aisle and its neighbour must be
	# separated by masonry, including sections previously clear across the hall.
	for shot in [[-13.0,-1.8,-13.0,2.1],[-3.9,-1.8,-3.9,2.1],[13.2,-1.8,13.2,2.1],
			[2.95,-1.8,2.95,-4.0],[-13.4,2.30,-10.7,2.30],[8.5,1.80,10.4,1.80]]:
		var a:=Vector3(shot[0],f+1.63,shot[1])
		var b:=Vector3(shot[2],f+1.63,shot[3])
		var surface:=ray(a,b)
		check("eye-level shop wall "+str(shot),not surface.is_empty(),str(surface.get("position")))


func run() -> void:
	output = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(output)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	player = current_scene.get_node("Walker")
	var take_photos := "--walk-photos" in OS.get_cmdline_user_args()
	var layout_checks := "--layout-checks" in OS.get_cmdline_user_args()
	if take_photos:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		current_scene.get_node("HUD").hide()
	for i in range(8):
		await physics_frame
	if "--tea-workroom" in OS.get_cmdline_user_args():
		player.position=Vector3(-26.125,.02,-1.6)
		player.velocity=Vector3.ZERO
		for n in 8: await physics_frame
		await traverse("up the public stair to tea",[Vector3(-26.125,2.10,-7.94),Vector3(-23.875,2.10,-7.94),Vector3(-23.875,4.2,-1.60)])
		if take_photos: await shop_photo("tea-landing",Vector3(-28.9,5.36,7.23))
		var entrance:=Vector3(-21.15,4.2,1.10)
		await traverse("from landing to tea entry",[Vector3(-21.82,4.2,-1.42),entrance])
		await walk_tea_service(true,entrance)
		inspect_tea_seats()
		player.position=Vector3(-17.72,8.42,-2.38)
		for n in 8: await physics_frame
		if take_photos: await shop_photo("workshop-door",Vector3(-16.2,9.7,-9.5))
		await traverse("through enlarged workshop to rear clock cases",[Vector3(-17.72,8.4,-4.24),Vector3(-19.55,8.4,-4.24),Vector3(-19.55,8.4,-7.25),Vector3(-12.47,8.4,-7.25),Vector3(-12.47,8.4,-9.65)])
		if take_photos: await shop_photo("workshop-interior",Vector3(-15.48,9.7,-4.0))
		await traverse("both side openings",[Vector3(-12.47,8.4,-7.25),Vector3(-20.85,8.4,-7.25),Vector3(-10.85,8.4,-7.25)])
		var report:=FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE)
		report.store_string(JSON.stringify(checks,"  "))
		quit(1 if failed else 0)
		return
	if "--sales-floor" in OS.get_cmdline_user_args():
		await sales_floor(take_photos,"--reference" in OS.get_cmdline_user_args())
		var report:=FileAccess.open(output.path_join("sales-floor.json"),FileAccess.WRITE)
		report.store_string(JSON.stringify(checks,"  "))
		quit(1 if failed else 0)
		return
	if "--service-rooms" in OS.get_cmdline_user_args():
		await service_rooms(take_photos)
		var report:=FileAccess.open(output.path_join("doorways.json"),FileAccess.WRITE)
		report.store_string(JSON.stringify(checks,"  "))
		quit(1 if failed else 0)
		return
	check("spawn indoors on ground", inside(player.position) and player.is_on_floor(), str(player.position))
	var route := [
		Vector3(-22,0,10.1), Vector3(-22,0,8.28), Vector3(-26.5,0,8.28),
		Vector3(-22,0,8.28), Vector3(-22,0,-1.5), Vector3(-26.125,0,-1.6),
		Vector3(-26.125,2.1,-7.94), Vector3(-23.875,2.1,-7.94), Vector3(-23.875,4.2,-1.6),
		Vector3(-29.35,4.2,-1.6), Vector3(-29.35,4.2,-10.55), Vector3(-25.8,4.2,-10.55),
		Vector3(-29.35,4.2,-10.55), Vector3(-29.35,4.2,-1.6), Vector3(-20.5,4.2,-1.3),
		Vector3(-18,4.2,.70), Vector3(-4,4.2,.70), Vector3(-4,4.2,-6.55),
		Vector3(-4,4.2,-1.3), Vector3(11.5,4.2,-1.3), Vector3(11.5,4.2,8.25),
		Vector3(17.2,4.2,8.25), Vector3(11.5,4.2,8.25), Vector3(11.5,4.2,-1.3),
		Vector3(25.125,4.2,-1.6), Vector3(25.125,2.1,-7.94), Vector3(22.875,2.1,-7.94),
		Vector3(22.875,0,-1.6), Vector3(25.3,0,-1.55), Vector3(25.3,0,8.9),
		Vector3(25.3,0,6.55), Vector3(17.2,0,6.55), Vector3(11,0,6.55),
		Vector3(-21.85,0,6.55), Vector3(-22,0,10.1)]
	for side in ["forward","reverse"]:
		var reached := 0
		for target: Vector3 in route:
			if not await walk_to(target):
				check(side + " continuous route", false, [reached, str(target), str(player.position)])
				break
			if take_photos and side == "forward" and WALK_VIEWS.has(reached):
				await photograph(reached)
			if layout_checks and side=="forward" and reached==17:
				await traverse("tea tables cross aisle", [Vector3(-15,4.2,-6.65),Vector3(8.9,4.2,-6.65),target])
			if layout_checks and side=="forward" and reached==14:
				var market := [target,Vector3(-26.125,4.2,-1.5),Vector3(-26.125,6.3,-7.94),
					Vector3(-23.875,6.3,-7.94),Vector3(-23.875,8.4,-1.5),Vector3(-20.8,8.4,-1.5),
					Vector3(-20.8,8.4,-7.25),Vector3(10.3,8.4,-7.25),Vector3(10.3,8.4,4.25),
					Vector3(-20.8,8.4,4.25),Vector3(-20.8,8.4,9.45),Vector3(20.3,8.4,9.45),
					Vector3(20.3,8.4,-1.5),Vector3(25.125,8.4,-1.6),Vector3(25.125,6.3,-7.94),
					Vector3(22.875,6.3,-7.94),Vector3(22.875,4.2,-1.6),target]
				await traverse("third floor circuit via both stairs",market)
				market.reverse()
				await traverse("third floor circuit in reverse",market)
				await walk_tea_service(true,target)

			if layout_checks and side=="forward" and reached==19:
				await walk_tea_service(false,target)
				await traverse("window booth loop and service stair approach", [Vector3(11.5,4.2,-6.6),
					Vector3(16.0,4.2,-6.6),Vector3(16.0,4.2,-10.94),Vector3(20.49,4.2,-10.94),
					Vector3(20.49,4.2,-6.6),Vector3(20.49,4.2,-1.3),target])
			if layout_checks and side=="forward" and reached==4:
				var counters := [target,Vector3(-18.72,0,-1.50),Vector3(-18.72,0,2.80),
					Vector3(-10.9,0,2.80),Vector3(-10.9,0,6.55),Vector3(-4.5,0,6.55),
					Vector3(-4.5,0,2.80),Vector3(2.55,0,2.80),Vector3(2.55,0,6.55),
					Vector3(9.62,0,6.55),Vector3(9.62,0,2.80),Vector3(9.62,0,-1.50),target]
				await traverse("cloth, wireless and three cross-counter aisles outbound",counters)
				counters.reverse()
				await traverse("cloth, wireless and three cross-counter aisles return",counters)
				await traverse("both sides of new sales islands", [Vector3(-18.72,0,-1.5),
					Vector3(9.18,0,-1.50),Vector3(9.62,0,2.74),Vector3(-18.72,0,2.74),
					Vector3(-18.72,0,-1.50),target])
			if layout_checks and side=="forward" and reached==27:
				await walk_to_cages(target)
				var delivery := [target,Vector3(21.04,0,-1.50),Vector3(16.08,0,-1.50),
					Vector3(14.20,0,-1.50),Vector3(14.20,0,-4.05),Vector3(14.20,0,-1.50),
					Vector3(26.72,0,-1.50),Vector3(26.72,0,-4.45),Vector3(26.72,0,-1.50),
					Vector3(22.875,0,-1.50),Vector3(22.875,2.10,-7.94),Vector3(25.125,2.10,-7.94),
					Vector3(25.125,4.20,-1.60)]
				await traverse("two receiving bays to service stair upper landing",delivery)
				delivery.reverse()
				await traverse("service stair descent to both receiving bays",delivery)
				await traverse("both sides of the reserve rack", [Vector3(21.04,0,-1.56),
					Vector3(21.04,0,-7.13),Vector3(14.20,0,-7.13),Vector3(14.20,0,-1.56),target])
			reached += 1
		if reached == route.size():
			check(side + " continuous route", true, reached)
		route.reverse()
	if layout_checks:
		var aisles := [Vector3(-11.5,0,10.1),Vector3(-11.5,0,6.55),Vector3(-4.5,0,6.55),
			Vector3(-4.5,0,2.9),Vector3(2.5,0,2.9),Vector3(2.5,0,6.55),Vector3(11,0,6.55),
			Vector3(11,0,-1.5),Vector3(17.2,0,-1.5),Vector3(17.2,0,6.0),Vector3(25.3,0,6.0)]
		await traverse("counter ends and delivery bays forward",aisles)
		aisles.reverse()
		await traverse("counter ends and delivery bays reverse",aisles)
		await verify_placement()
		inspect_tea_seats()
		gauge_shop_aisles()
	check("vertical movement continuous", max_step < .21, max_step)
	if max_step>=.21: print("Largest vertical step (from, to, target) ",largest_step_path)
	await push_boundary("low shutter", Vector3(-22,.02,10.0), Vector3.BACK,12)
	await push_boundary("high street glazed door", Vector3(-26,4.22,-10.25), Vector3.FORWARD,12)
	await push_boundary("loading double door", Vector3(26,.02,10.0), Vector3.BACK,12)
	await push_boundary("ground shop window", Vector3(-4,.02,10.0), Vector3.BACK,12)
	# Aim through the same window bay, beside every possible basket position.
	await push_boundary("upper tea window", Vector3(5.65,4.22,-10.20), Vector3.FORWARD,12)
	await push_boundary("upper end window", Vector3(30,4.22,5), Vector3.RIGHT,32)
	await push_boundary("atrium guard", Vector3(-4,4.22,.45), Vector3.BACK,2)
	audit_shell()
	if layout_checks:
		await preview_keys()
	var file := FileAccess.open(output.path_join("walk.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"physics_frames_on_route":samples,"checks":checks}, "  "))
	file.close()
	print("Store walk: ",checks.size()," checks; failed=",failed," frames=",samples)
	quit(1 if failed else 0)
