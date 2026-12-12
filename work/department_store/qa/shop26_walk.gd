extends SceneTree

var store
var cam:=Camera3D.new()
var out: String
var bad:=false
var walks: Array=[]
var walker

func _initialize() -> void: call_deferred("run")

func shot(label: String,at: Vector3,target: Vector3) -> void:
	cam.position=at
	cam.look_at(target)
	for i in 5: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.92)

func walk(label: String,start: Vector2,points: Array,floor_y:=8.4) -> void:
	walker.position=Vector3(start.x,floor_y+.01,start.y)
	var trial: Array=[]
	for point: Vector2 in points:
		for i in 220:
			var delta: Vector2=point-Vector2(walker.position.x,walker.position.z)
			if delta.length()<.12: break
			walker.rotation.y=atan2(-delta.x,-delta.y)
			Input.action_press("walk_forward")
			await physics_frame
		Input.action_release("walk_forward")
		var error: float=Vector2(walker.position.x,walker.position.z).distance_to(point)
		trial.append([point.x,point.y,error])
		if error>.17: bad=true
	walks.append([store.layout.round_seed,label,trial])

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	store=current_scene
	walker=store.get_node("Walker")
	store.get_node("HUD").hide()
	store.add_child(cam)
	cam.current=true
	cam.fov=66
	for seed_ in [1205,1210]:
		store.layout.start_round(seed_)
		await physics_frame
		await walk("tea service across the open frontage",Vector2(-10.6,-7.12),[Vector2(-7.0,-7.12),Vector2(-3.1,-7.12)],4.2)
		await walk("tea table to wall dresser and side exit",Vector2(-4.7,-7.12),[Vector2(-4.7,-10.05),Vector2(-3.0,-10.05),Vector2(-3.0,-7.2)],4.2)
		await walk("clock shop front and west door",Vector2(-20,-2.3),[Vector2(-20,2),Vector2(-20,4.25),Vector2(-23.15,4.25)])
		await walk("workshop entry to east cross aisle",Vector2(-17.2,-2.3),[Vector2(-17.2,-5.2),Vector2(-12.55,-5.2),Vector2(-12.55,-7.2),Vector2(-10.7,-7.2)])
		await walk("window-side pickup counter end",Vector2(-20.6,9.45),[Vector2(-23.45,9.45),Vector2(-23.45,7.45),Vector2(-23.45,10.20)])
		await walk("rear shop cross aisle",Vector2(-20.8,9.45),[Vector2(-18.2,9.45),Vector2(-15.4,9.45),Vector2(-10.65,9.45)])
		if seed_==1205:
			await shot("tea-tasting",Vector3(-7.12,5.85,-4.05),Vector3(-7.12,5.43,-10.35))
			await shot("packing-dispenser",Vector3(30.21,9.63,4.80),Vector3(29.66,9.24,4.17))
			await shot("literature",Vector3(-5.40,9.96,-7.38),Vector3(-6.03,9.44,-4.72))
			await shot("magazines",Vector3(-6.62,9.98,3.70),Vector3(-7.1,9.30,6.65))
			await shot("exercise",Vector3(3.10,9.92,4.03),Vector3(3.37,9.25,6.66))
			await shot("pickup-door",Vector3(-19.35,10.02,9.40),Vector3(-25.9,9.42,9.15))
			await shot("clock-shop",Vector3(-20.20,10.02,-2.43),Vector3(-17.83,9.4,3.54))
			await shot("repair-room",Vector3(-16.64,10.03,-2.31),Vector3(-16.40,9.65,-8.61))
	FileAccess.open(out.path_join("walk.json"),FileAccess.WRITE).store_string(JSON.stringify(walks,"  "))
	quit(1 if bad else 0)

