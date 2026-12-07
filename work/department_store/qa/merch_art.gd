extends SceneTree

var room
var out: String
var eye: Camera3D


func _initialize() -> void:
	call_deferred("run")


func shot(file: String,at: Vector3,target: Vector3) -> void:
	eye.position=at
	eye.look_at(target)
	for i in 5: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(file+".jpg"),.95)


func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.view.set_process(false)
	room.ui.hide()
	room.store.layout.start_round(1205)
	eye=room.view.eye
	await shot("sales",Vector3(-5,1.63,6.64),Vector3(10.7,1.03,3.1))
	await shot("radio",Vector3(8.65,1.74,3.62),Vector3(12.89,1.68,2.48))
	await shot("tea",Vector3(16.68,5.96,9.03),Vector3(17.8,6.23,11.89))
	await shot("tea_counter",Vector3(-24.39,5.94,4.45),Vector3(-25.14,6.12,.20))
	await shot("travel",Vector3(19.98,10.18,8.92),Vector3(18.05,10.46,11.89))
	await shot("receiving",Vector3(16.64,1.69,3.53),Vector3(13.11,1.74,2.94))
	await shot("tiles",Vector3(-20.68,1.57,6.54),Vector3(-18.83,.02,7.7))
	var pos:=Vector3(-20.6,.005,6.55)
	var figures: Array=[]
	for row: Array in [["cooler",-.69],["carton",.09],["suitcase",.98]]:
		var a=room.spawn_actor(-80-figures.size())
		a.dress(row[0],Color.WHITE)
		a.position=pos+Vector3.RIGHT*float(row[1])
		figures.append(a)
	await shot("goods",pos+Vector3(.77,1.04,1.77),pos+Vector3(.12,.32,0))
	for a in figures: a.hide()
	var hunter=room.spawn_actor(-86)
	hunter.dress("hunter",Color("#55796b"))
	hunter.position=pos
	var mini=room.spawn_actor(-87)
	mini.dress("mini",Color("#ede9dc"))
	mini.position=pos+Vector3(.56,0,-.08)
	await shot("staff",pos+Vector3(.68,1.01,-1.81),pos+Vector3(.18,.83,0))
	mini.set_strokes([[Color("#348072"),PackedVector2Array([Vector2(.15,.42),Vector2(.86,.45)])],
		[Color("#bd5746"),PackedVector2Array([Vector2(.48,.21),Vector2(.55,.23),Vector2(.53,.32),Vector2(.47,.29),Vector2(.48,.21)])]])
	await shot("painted",mini.position+Vector3(.09,.23,-.35),mini.position+Vector3.UP*.184)
	quit()
