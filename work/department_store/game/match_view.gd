extends Node3D

const Actor = preload("res://shop_actor.gd")
var room
var eye := Camera3D.new()
var yaw := 0.0
var pitch := 0.0
var send_clock := 0.0
var marker_tool := Node3D.new()
var pause := PanelContainer.new()
var color_button := ColorPickerButton.new()
var paint_tools := VBoxContainer.new()
var pad := preload("res://paint_pad.gd").new()
var paused := false


func attach(owner_room: Node) -> void:
	room = owner_room
	add_child(eye)
	eye.current = true
	eye.near = .035
	eye.fov = 72
	eye.add_child(marker_tool)
	marker_tool.position = Vector3(.22,-.18,-.42)
	Actor.block(marker_tool,Vector3.ZERO,Vector3(.13,.115,.24),Color("#a74939"))
	Actor.block(marker_tool,Vector3(0,-.08,.05),Vector3(.08,.13,.09),Color("#29423c"))
	Actor.block(marker_tool,Vector3(0,.046,-.09),Vector3(.093,.045,.09),Color("#e7d7ab"))
	room.ui.add_child(pause)
	pause.position = Vector2(28,190)
	pause.add_theme_stylebox_override("panel",room.ui.panel_style())
	var column := VBoxContainer.new()
	pause.add_child(column)
	room.ui.button(column,"继续游戏",func(): menu(false))
	color_button.text = "伪装底色"
	column.add_child(color_button)
	color_button.color_changed.connect(func(c):
		pad.pen=c
		room.action("tint",yaw,pitch,c))
	column.add_child(paint_tools)
	var colors := HBoxContainer.new()
	paint_tools.add_child(colors)
	for c in pad.PALETTE:
		var swatch := Button.new()
		swatch.custom_minimum_size=Vector2(33,25)
		var tile := StyleBoxFlat.new()
		tile.bg_color=c
		for state in ["normal","hover","pressed"]: swatch.add_theme_stylebox_override(state,tile)
		colors.add_child(swatch)
		swatch.pressed.connect(func(): pad.pen=c)
	paint_tools.add_child(pad)
	pad.custom_minimum_size=Vector2(260,127)
	pad.completed.connect(func(points): room.paint(points,pad.pen))
	room.ui.button(paint_tools,"清除笔迹",func(): room.action("wipe",yaw,pitch))
	room.ui.button(column,"离开房间",func(): room.leave_room("已离开房间"))
	lobby_camera()


func lobby_camera() -> void:
	paused = false
	pause.hide()
	marker_tool.hide()
	eye.position = Vector3(-18.6,1.65,10.5)
	eye.look_at(Vector3(-3.5,1.2,4.2))


func menu(open: bool) -> void:
	paused = open
	pause.visible = open
	var a = room.actors.get(multiplayer.get_unique_id())
	color_button.visible = a!=null and a.form=="mini"
	paint_tools.visible = a!=null and not a.hunter and a.locked and a.hp>0
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if open else Input.MOUSE_MODE_CAPTURED


func reset_round(initial_yaw: float) -> void:
	clear_reveal()
	yaw = initial_yaw
	pitch = 0
	menu(false)
	pad.pen=pad.PALETTE[0]
	room.ui.show_game(true,false)
	marker_tool.hide()


func clear_reveal() -> void:
	if not room: return
	for child in room.ui.reveals.get_children():
		room.ui.reveals.remove_child(child)
		child.queue_free()


func show_reveal(data: Dictionary) -> void:
	clear_reveal()
	lobby_camera()
	if data.is_empty(): return
	var actor: Actor = room.actors.get(data.id)
	if not actor: actor=room.spawn_actor(data.id)
	for a: Actor in room.actors.values(): a.visible=(a==actor)
	actor.position=data.position
	actor.rotation.y=data.facing
	actor.dress(data.form,data.tint)
	actor.set_strokes(data.strokes)
	actor.visual.show()
	var target := actor.position+Vector3.UP*actor.extent.y*.53
	for i in 2:
		var column := VBoxContainer.new()
		room.ui.reveals.add_child(column)
		var caption := Label.new()
		caption.text = "本轮伪装" if i==0 else ("抓捕者命中时的视角" if data.observed else "藏点附近参考视角")
		column.add_child(caption)
		var pane := SubViewportContainer.new()
		pane.custom_minimum_size=Vector2(208,117)
		pane.stretch=true
		pane.mouse_filter=Control.MOUSE_FILTER_IGNORE
		column.add_child(pane)
		var vp := SubViewport.new()
		vp.size=Vector2i(208,117)
		vp.world_3d=get_world_3d()
		pane.add_child(vp)
		var cam:=Camera3D.new()
		vp.add_child(cam)
		cam.near=.025
		cam.fov=65
		var radius:=maxf(.24,actor.extent.length()*1.3)
		var desired: Vector3=target+Vector3(.88,.56,.72)*radius if i==0 else data.eye
		if i==0 or not data.observed:
			var hit:=get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(target,desired,1))
			if not hit.is_empty(): desired=target.lerp(hit.position,.90)
		cam.position=desired
		if i==1 and data.observed: cam.look_at(desired+data.direction)
		elif not desired.is_equal_approx(target): cam.look_at(target)
		vp.render_target_update_mode=SubViewport.UPDATE_ONCE


func _unhandled_input(event: InputEvent) -> void:
	if not room or room.phase not in ["hide","seek","frenzy"]: return
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode in [KEY_ESCAPE,KEY_P]:
		menu(not paused)
		return
	if paused: return
	if event is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		yaw -= event.relative.x*.0024
		pitch = clampf(pitch-event.relative.y*.0024,-1.4,1.4)
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		room.action("shot",yaw,pitch)
	elif event is InputEventKey and event.pressed and not event.echo:
		var keys := {KEY_E:"settle",KEY_R:"turn",KEY_F:"skill",KEY_SPACE:"jump"}
		if keys.has(event.physical_keycode): room.action(keys[event.physical_keycode],yaw,pitch)


func _physics_process(delta: float) -> void:
	if not room or room.phase not in ["hide","seek","frenzy"]: return
	send_clock += delta
	if send_clock>=.032:
		send_clock = 0
		var axis := Vector2.ZERO if paused else Input.get_vector("walk_left","walk_right","walk_forward","walk_back")
		room.submit_move(axis,yaw,pitch,not paused and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT))


func _process(delta: float) -> void:
	if not room: return
	if room.phase in ["lobby","offline","result"]:
		pause.hide()
		marker_tool.hide()
		return
	room.hint_time -= delta
	if not room.hosted:
		for a: Actor in room.actors.values():
			a.position = a.position.lerp(a.target_position,1-exp(-24*delta))
	var me: Actor = room.actors.get(multiplayer.get_unique_id())
	if paused and me:
		pad.strokes = me.strokes
		pad.queue_redraw()
	var spectating: bool = room.job=="观战" or (me and me.hp<=0)
	var blind: bool = room.phase=="sync" or ((room.own_hunter or spectating) and room.phase=="hide")
	var aiming: bool = room.own_hunter and not spectating and not blind
	room.ui.show_game(blind,aiming)
	marker_tool.visible = aiming
	var follow := me
	if spectating:
		follow = null
		for other: Actor in room.actors.values():
			if other.hunter and other.hp>0:
				follow=other
				break
	for a: Actor in room.actors.values():
		a.visual.visible = not (a==follow and a.hunter)
	if follow:
		var camera_yaw := follow.yaw if spectating else yaw
		var camera_pitch := follow.pitch if spectating else pitch
		eye.rotation = Vector3(camera_pitch,camera_yaw,0)
		if follow.hunter: eye.position = follow.position+Vector3.UP*1.63
		else:
			var pivot := follow.position+Vector3.UP*maxf(.14,follow.extent.y*.8)
			var dest := pivot+eye.basis.z*2.45+Vector3.UP*.47
			var q := PhysicsRayQueryParameters3D.create(pivot,dest,1)
			var hit := get_world_3d().direct_space_state.intersect_ray(q)
			eye.position = dest if hit.is_empty() else pivot.lerp(hit.position,.88)
			eye.look_at(pivot-eye.basis.z*.28)
	var seconds := ceili(room.remaining)
	if room.phase=="hide": seconds+=180
	if room.phase=="seek": seconds+=30
	var stages := {"sync":"同步货位","hide":"布置","seek":"搜捕","frenzy":"火力全开"}
	room.ui.clock_label.text = "第 %d 轮　%s　%d:%02d" % [room.round_no,stages.get(room.phase,""),seconds/60,seconds%60]
	var role := "观战" if spectating else ("抓捕者" if room.own_hunter else "躲藏者")
	var skill_status := " · 已使用" if me and me.used else ""
	room.ui.role_label.text = "%s　%s%s　%s" % [role,room.job,skill_status,"生命 %d" % me.hp if me else ""]
	if blind:
		room.ui.action_label.text = "值班室待命，搜捕开始时开门" if room.own_hunter else "等待场景同步或开放观战"
	elif spectating:
		room.ui.action_label.text = "观战巡场员　Esc 房间菜单"
	elif aiming:
		room.ui.action_label.text = "WASD 移动　左键贴标　有效距离 15 米　Esc 菜单"
	else:
		var kind: String = me.form if me else room.own_form
		var article: Dictionary = Actor.Catalog.ITEMS.get(kind,{})
		room.ui.action_label.text = "%s　WASD 移动　空格跳　R 转向　E %s　F 技能　P 补画" % [
			article.get("title","迷你伪装师" if kind=="mini" else "物品"),"起身" if me and me.locked else "落位"]
		if room.phase=="hide" and not article.is_empty() and not (me and me.locked):
			room.ui.action_label.text += "\n常见摆放　"+str(article.hint)
	room.ui.hint.text = room.hint_text if room.hint_time>0 else ""


func price_tag(at: Vector3,normal: Vector3) -> void:
	if normal.length_squared()<.01: return
	var tag := MeshInstance3D.new()
	var patch := QuadMesh.new()
	patch.size = Vector2(.15,.089)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("#ec372c")
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	patch.material = mat
	tag.mesh = patch
	add_child(tag)
	tag.position = at+normal*.004
	tag.look_at(tag.position+normal,Vector3.RIGHT if absf(normal.y)>.96 else Vector3.UP)
	get_tree().create_timer(1.8).timeout.connect(tag.queue_free)
