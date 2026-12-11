extends SceneTree
var room
var out: String
var checks: Dictionary={}
var cam:=Camera3D.new()

func _initialize() -> void: call_deferred("run")

func frames(n: int) -> void:
	for i in n: await physics_frame

func photo(label: String) -> void:
	for i in 4: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.93)

func key(code: Key,pressed: bool) -> void:
	var k:=InputEventKey.new()
	k.physical_keycode=code
	k.pressed=pressed
	Input.parse_input_event(k)
	await frames(2)

func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=25486
	room.create_room()
	room.add_bots()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="火力大师": room.ui.practice_role.select(i)
	room.start_match()
	room.controllers.clear()
	var actor=room.actors[1]
	var other=room.actors.values().filter(func(a): return not a.hunter)[0]
	room.view.set_physics_process(false)
	await frames(8)
	checks["automatic role card"]=room.view.desk.guide.visible and room.view.desk.binding.text.contains("F")
	await photo("assignment")
	await key(KEY_H,true)
	await key(KEY_H,false)
	checks["H dismisses"]=not room.view.desk.guide.visible
	room.set_phase("seek",228)
	actor.position=Vector3(-9.5,.015,6.35)
	other.position=actor.position+Vector3.RIGHT*1.7
	await frames(4)
	for i in 90:
		room.accept_move(1,room.serial,Vector2.RIGHT if i<45 else Vector2.LEFT,0,0,false)
		await physics_frame
	checks["moving hunter earns nearby points"]=actor.close_points>0
	checks["nearby points appear in the live HUD"]=room.view.desk.score_chip.text.contains("近身 +")
	for i in 2: room.accept_action(other.peer_id,room.serial,"whistle",0,0)
	await frames(18)
	await key(KEY_TAB,true)
	checks["tab shows every participant"]=room.view.desk.board.visible and room.view.desk.shown_rows.size()==3
	checks["whistle changes live leader"]=room.view.desk.shown_rows[0][0]==other.peer_id
	await photo("ranking")
	await key(KEY_TAB,false)
	checks["release tab closes board"]=not room.view.desk.board.visible
	room.accept_action(1,room.serial,"shot",0,1.1)
	room.accept_action(1,room.serial,"skill",0,0)
	checks["master reload uses one reserve and enters cooldown"]=actor.ammo==6 and actor.reserve==29 and actor.skill_left>17
	actor.cooldown=0
	room.accept_action(1,room.serial,"shot",0,1.1)
	room.accept_action(1,room.serial,"skill",0,0)
	checks["master cannot repeat inside cooldown"]=actor.ammo==5
	room.accept_action(1,room.serial,"reload",0,0)
	await frames(54)
	await photo("reload")
	await frames(90)
	room.add_child(cam)
	cam.current=true
	cam.fov=34
	room.view.set_process(false)
	room.view.marker_tool.hide()
	room.ui.hide()
	actor.visual.show()
	actor.yaw=0
	actor.pitch=.07
	cam.position=actor.position+Vector3(2.35,1.20,-2.52)
	cam.look_at(actor.position+Vector3.UP*.91)
	await photo("hunter-ready")
	room.accept_action(1,room.serial,"shot",0,.12)
	await photo("hunter-fire")
	cam.current=false
	room.view.eye.current=true
	room.view.set_process(true)
	room.ui.show()
	await frames(5)
	other.job="伪装师"
	other.dress("mini",Color.WHITE)
	other.locked=true
	other.position=Vector3(-8,.9,6.35)
	room.accept_action(other.peer_id,room.serial,"pose",0,0)
	room.accept_action(other.peer_id,room.serial,"pose",0,0)
	checks["prone hitbox matches horizontal silhouette"]=other.pose==2 and other.extent.z>other.extent.y*3
	var h: float=other.position.y
	await frames(36)
	checks["air lock holds height"]=absf(other.position.y-h)<.001
	room.accept_action(other.peer_id,room.serial,"settle",0,0)
	await frames(12)
	checks["release resumes fall"]=other.position.y<h-.05
	room.leave_room("")
	room.create_room()
	room.add_bots()
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)=="伪装师": room.ui.practice_role.select(i)
	room.start_match()
	room.controllers.clear()
	room.view.set_physics_process(false)
	await frames(3)
	await photo("hider-assignment")
	room.request_pick(0,false)
	room.set_phase("seek",201)
	var painter=room.actors[1]
	painter.position=Vector3(-8,.02,6.35)
	await frames(8)
	room.action("skill",0,0)
	room.action("settle",0,0)
	await key(KEY_P,true)
	await key(KEY_P,false)
	var studio=room.view.studio
	checks["P opens the live scene to paint"]=room.view.paused and studio.visible and not room.view.pause.visible and not room.ui.modal_shade.visible
	var palette=studio.palette
	# Keep simulated saves separate from the local player's themes.
	var storage:=OS.get_cache_dir().path_join("store-palette-qa-%d-%d" % [OS.get_process_id(),Time.get_ticks_usec()])
	palette.library=preload("res://paint_themes.gd").new(storage)
	palette.select_book(1)
	palette.select_slot(4)
	var well_event:=InputEventMouseButton.new()
	well_event.button_index=MOUSE_BUTTON_LEFT
	well_event.pressed=true
	well_event.position=palette.wheel.size*Vector2(.5,.85)
	palette.wheel._gui_input(well_event)
	checks["wheel chooses hue and saturation"]=absf(palette.library.equipped()[0]-.25)<.01 and absf(palette.library.equipped()[1]-.70)<.01
	palette.sliders[2].value=0
	palette.sliders[3].value=43
	palette.sliders[4].value=81
	palette.sliders[5].value=21
	palette.sliders[6].value=36
	palette.library.books[1].name="窗边暗部"
	palette.save_theme()
	palette.select_book(0)
	palette.apply_hex("#BD8036")
	palette.save_theme()
	var reopened=preload("res://paint_themes.gd").new(storage)
	reopened.current=1
	var pigment: PackedFloat32Array=reopened.equipped()
	checks["two named themes reload independently with active well preserved"]=reopened.books[1].name=="窗边暗部" and reopened.books[1].active==4 and reopened.books[0].slots[0][2]>.7
	checks["black paint retains hue saturation alpha metal roughness and glow after restarting"]=absf(pigment[0]-.25)<.01 and absf(pigment[1]-.7)<.01 and pigment[2]==0 and absf(pigment[3]-.43)<.01 and absf(pigment[4]-.81)<.01 and absf(pigment[5]-.21)<.01 and absf(pigment[6]-.36)<.01
	palette.select_book(1)
	palette.sample_world(Color("#7ea958"))
	checks["sampling replaces the current pigment and retains paint finish"]=is_equal_approx(studio.pen.a,.43) and studio.surface.is_equal_approx(Vector3(.81,.21,.36))
	palette.rgb=true
	palette.refresh()
	palette.sliders[0].value=130
	checks["RGB controls reach the live brush"]=absi(studio.pen.r8-130)<=1 and is_equal_approx(studio.pen.a,.43)
	palette.apply_hex("#A23F3280")
	checks["RGBA input reaches the live brush"]=studio.pen.to_html()=="a23f3280"
	palette.save_theme()
	checks["saved theme can be replaced"]=reopened.restore(1) and absf(reopened.equipped()[3]-128./255)<.001
	var last_book=preload("res://paint_themes.gd").new(storage)
	checks["reopen starts on the last saved theme"]=last_book.current==1
	reopened=null
	var ink=preload("res://body_ink.gd").new()
	var mat:=StandardMaterial3D.new()
	var points:=PackedVector2Array([Vector2(.5,.5),Vector2(.5,.5)])
	ink.apply(mat,Color.BLACK,Vector3(0,.8,0),[[Color(1,0,0,.5),points,5,"arm",Vector3(1,.2,1)]])
	var center: Color=ink.image.get_pixel(128,128)
	var finish_px: Color=ink.orm.get_pixel(128,128)
	checks["one half opacity stroke covers each pixel once and keeps the actor opaque"]=absf(center.r-.5)<.02 and center.a==1 and ink.image.get_pixel(0,0)==Color.BLACK
	checks["paint modifies metallic roughness and glow at the covered texel"]=absf(finish_px.b-.5)<.02 and absf(finish_px.g-.5)<.02 and absf(ink.glow.get_pixel(128,128).r-.5)<.02 and mat.emission_enabled and mat.metallic_texture!=null
	ink.apply(mat,Color.BLACK,Vector3(0,.8,0),[])
	checks["undo removes colour and finish textures together"]=mat.albedo_texture==null and mat.metallic_texture==null and not mat.emission_enabled
	var unauthorized=room.actors.values().filter(func(a): return a.hunter)[0]
	var old_tint: Color=unauthorized.tint
	room.accept_fill(unauthorized.peer_id,room.serial,Color.RED,Vector3.ONE)
	checks["host rejects hunter fill"]=old_tint==unauthorized.tint
	palette.select_book(0)
	palette.rgb=false
	palette.refresh()
	checks["palette is on screen and leaves body center exposed"]=studio.get_global_rect().encloses(palette.get_global_rect()) and not palette.get_global_rect().has_point(studio.size*.5)
	studio.pose_keys[1].pressed.emit()
	await frames(5)
	checks["pose choice reaches the collider"]=painter.pose==1
	studio.pose_keys[0].pressed.emit()
	await frames(5)
	var origin: Vector2=studio.size*.5
	var uv: Dictionary=studio.pick.hit(room.view.eye,origin)
	checks["center ray hits actual posed triangles"]=not uv.is_empty()
	var sample:=InputEventMouseButton.new()
	sample.button_index=MOUSE_BUTTON_LEFT
	sample.alt_pressed=true
	sample.pressed=true
	sample.position=origin+Vector2(175,-48)
	studio._gui_input(sample)
	for i in 6: await RenderingServer.frame_post_draw
	var img: Image=studio.capture.get_texture().get_image()
	var pixel:=Vector2i(sample.position/studio.size*Vector2(img.get_size()))
	checks["scene sampling reads the world without HUD"]=studio.pen.is_equal_approx(img.get_pixelv(pixel))
	var keep: Color=studio.pen
	studio.sizes[2].pressed.emit()
	sample.alt_pressed=false
	sample.position=origin
	studio._gui_input(sample)
	var move:=InputEventMouseMotion.new()
	move.position=origin+Vector2(5,1)
	studio._gui_input(move)
	sample.pressed=false
	studio._gui_input(sample)
	checks["direct stroke stores picked UV mesh colour and width"]=not uv.is_empty() and not painter.strokes.is_empty() and painter.strokes[-1][3]==uv.section and painter.strokes[-1][2]==10 and painter.strokes[-1][1][0].distance_to(uv.uv)<.001 and painter.strokes[-1][0].is_equal_approx(keep)
	var other_clean:=true
	for section: String in painter.figure.paint_surfaces:
		if not uv.is_empty() and section!=uv.section: other_clean=other_clean and painter.figure.paint_surfaces[section].material_override.albedo_texture==null
	checks["unpainted body parts keep their own material"]=other_clean
	var before: Transform3D=room.view.eye.global_transform
	var rotate:=InputEventMouseButton.new()
	rotate.button_index=MOUSE_BUTTON_RIGHT
	rotate.pressed=true
	studio._gui_input(rotate)
	move.relative=Vector2(38,5)
	studio._gui_input(move)
	rotate.pressed=false
	studio._gui_input(rotate)
	checks["orbit changes the viewing angle"]=before.origin.distance_to(room.view.eye.global_position)>.1
	room.view.desk.guide.hide()
	await photo("painter")
	await key(KEY_V,true)
	await key(KEY_V,false)
	checks["inspection clears mixing and posing controls"]=not studio.palette.visible and not studio.fill_key.is_visible_in_tree() and not studio.pose_keys[0].is_visible_in_tree()
	checks["inspection backs up to hunter height"]=studio.inspect and room.view.eye.global_position.distance_to(painter.position)>1.3
	await photo("painter-inspection")
	await key(KEY_V,true)
	await key(KEY_V,false)
	studio.pose_keys[2].pressed.emit()
	await frames(5)
	var facing_before: float=painter.rotation.y
	await key(KEY_R,true)
	await key(KEY_R,false)
	checks["rotate in place keeps the prone collider and form"]=painter.pose==2 and absf(angle_difference(facing_before,painter.rotation.y))>.1 and painter.locked
	var floor_color_pixel: Vector2=studio.size*Vector2(.65,.68)
	sample.pressed=true
	sample.alt_pressed=true
	sample.position=floor_color_pixel
	studio._gui_input(sample)
	for i in 6: await RenderingServer.frame_post_draw
	studio.fill_key.pressed.emit()
	checks["sampled floor colour fills body at hiding spot"]=painter.tint.is_equal_approx(studio.pen)
	await photo("floor-pose")
	studio.inspect_key.pressed.emit()
	await frames(5)
	await photo("floor-inspection")
	await key(KEY_P,true)
	await key(KEY_P,false)
	checks["return keeps the chosen hiding place"]=not studio.visible and not room.view.paused and painter.locked
	FileAccess.open(out.path_join("interface.json"),FileAccess.WRITE).store_string(JSON.stringify(checks,"  "))
	room.leave_room("")
	quit(1 if false in checks.values() else 0)

