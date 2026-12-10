extends Node3D

const Actor = preload("res://shop_actor.gd")
const Art = preload("res://ui/store_theme.gd")
var room
var desk:=preload("res://ui/round_desk.gd").new()
var swatch_view:=TextureRect.new()
var swatch_image: Image
var grip_motion:=0.0
var pose_button: Button
var eye := Camera3D.new()
var yaw := 0.0
var pitch := 0.0
var send_clock := 0.0
var marker_tool := Node3D.new()
var feedback := preload("res://ui/hunt_feedback.gd").new()
var gun:=preload("res://scattergun.glb").instantiate() as Node3D
var mitt:=preload("res://sparring_mitt.glb").instantiate() as Node3D
const SOUNDS := [preload("res://sfx/tag.wav"),preload("res://sfx/step_l.ogg"),preload("res://sfx/step_r.ogg"),preload("res://sfx/whistle.mp3"),preload("res://sfx/resist.ogg")]
var hit_chime := AudioStreamPlayer.new()
var recoil := 0.0
var pause := PanelContainer.new()
var color_button := ColorPickerButton.new()
var paint_tools := VBoxContainer.new()
var brush_colour := ColorPickerButton.new()
var pad := preload("res://paint_pad.gd").new()
var paused := false
var spirit := preload("res://spirit_view.gd").new()
var brush_status := Label.new()
var pause_title := Label.new()
var audit_overlay:=Control.new()
var audit_preview: Dictionary={}
var preview_clock:=0.0


func draw_audit() -> void:
	for world_point: Vector3 in audit_preview.get("points",[]):
		if eye.is_position_behind(world_point): continue
		var p:=eye.unproject_position(world_point)
		var size_m: Vector3=audit_preview["size"]
		var half:=eye.unproject_position(world_point+eye.global_basis.x*maxf(size_m.x,size_m.z)*.55).distance_to(p)
		var height:=eye.unproject_position(world_point+Vector3.UP*size_m.y*.55).distance_to(p)
		for sx: float in [-1,1]:
			for sy: float in [-1,1]:
				var corner:=p+Vector2(sx*maxf(8,half),sy*maxf(8,height))
				audit_overlay.draw_polyline(PackedVector2Array([corner-Vector2(6*sx,0),corner,corner-Vector2(0,6*sy)]),Art.GOLD,2,true)


func attach(owner_room: Node) -> void:
	room = owner_room
	add_child(eye)
	eye.current = true
	eye.near = .035
	eye.fov = 72
	eye.add_child(marker_tool)
	marker_tool.position = Vector3(.22,-.18,-.42)
	marker_tool.add_child(gun)
	for side in [-1,1]:
		var at:=Vector3(.016,-.052,.09) if side>0 else Vector3(-.033,-.041,-.17)
		var elbow:=Vector3(.24,-.205,.24) if side>0 else Vector3(-.22,-.23,.10)
		var sleeve:=Actor.Figure.rounded(gun,Color("#34534b"))
		Actor.Figure.span(sleeve,elbow,at,.09,.088)
		Actor.Figure.grip(gun,at,side*.25)
	marker_tool.add_child(mitt)
	mitt.position=Vector3(-.015,-.012,.14)
	mitt.hide()
	room.ui.add_child(feedback)
	room.ui.add_child(audit_overlay)
	audit_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	audit_overlay.mouse_filter=Control.MOUSE_FILTER_IGNORE
	audit_overlay.draw.connect(draw_audit)
	add_child(hit_chime)
	hit_chime.stream = preload("res://sfx/hit.ogg")
	hit_chime.volume_db = -5
	room.ui.add_child(pause)
	room.ui.add_child(spirit)
	spirit.theme=room.ui.menu.theme
	pause.theme=room.ui.menu.theme
	Art.center(pause,Control.PRESET_CENTER)
	pause.add_theme_stylebox_override("panel",room.ui.panel_style())
	var column := VBoxContainer.new()
	pause.add_child(column)
	column.add_child(pause_title)
	room.ui.style_label(pause_title,29,Art.PAPER,room.ui.display_font)
	room.ui.button(column,"继续游戏",func(): menu(false))
	column.add_child(paint_tools)
	var inks := GridContainer.new()
	inks.columns=4
	inks.add_theme_constant_override("h_separation",9)
	paint_tools.add_child(inks)
	Art.label(inks,"身体底色",15,Art.MUTED)
	inks.add_child(color_button)
	color_button.custom_minimum_size=Vector2(65,34)
	color_button.edit_alpha=false
	color_button.tooltip_text="选择身体底色"
	color_button.color_changed.connect(func(c):
		room.action("tint",yaw,pitch,c))
	Art.label(inks,"画笔颜色",15,Art.MUTED)
	brush_colour.tooltip_text="选择画笔颜色"
	brush_colour.custom_minimum_size=Vector2(65,34)
	brush_colour.color=pad.pen
	brush_colour.edit_alpha=false
	brush_colour.color_changed.connect(func(c): pad.pen=c)
	inks.add_child(brush_colour)
	var colors := HBoxContainer.new()
	paint_tools.add_child(colors)
	for c in pad.PALETTE:
		var swatch := Button.new()
		swatch.custom_minimum_size=Vector2(33,25)
		var tile := StyleBoxFlat.new()
		tile.bg_color=c
		for state in ["normal","hover","pressed"]: swatch.add_theme_stylebox_override(state,tile)
		colors.add_child(swatch)
		swatch.pressed.connect(func(): pad.pen=c; brush_colour.color=c)
	var paper_row:=HBoxContainer.new()
	paint_tools.add_child(paper_row)
	paper_row.add_child(pad)
	paper_row.add_child(swatch_view)
	swatch_view.custom_minimum_size=Vector2(185,127)
	swatch_view.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	swatch_view.stretch_mode=TextureRect.STRETCH_SCALE
	swatch_view.tooltip_text="点击场景取画笔色"
	swatch_view.gui_input.connect(func(event):
		if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT and swatch_image:
			var uv: Vector2=(event.position/swatch_view.size).clamp(Vector2.ZERO,Vector2(.999,.999))
			pad.pen=swatch_image.get_pixelv(Vector2i(uv*Vector2(swatch_image.get_size())))
			brush_colour.color=pad.pen)
	pose_button=room.ui.button(paint_tools,"切换姿势",func(): room.action("pose",yaw,pitch))
	pad.custom_minimum_size=Vector2(260,127)
	pad.completed.connect(func(points): room.paint(points,pad.pen))
	paint_tools.add_child(brush_status)
	var stamps := HBoxContainer.new()
	paint_tools.add_child(stamps)
	room.ui.button(stamps,"画色带",func(): room.paint(PackedVector2Array([Vector2(.04,.55),Vector2(.96,.55)]),pad.pen))
	room.ui.button(stamps,"画价签框",func(): room.paint(PackedVector2Array([Vector2(.12,.28),Vector2(.63,.28),Vector2(.63,.68),Vector2(.12,.68),Vector2(.12,.28)]),pad.pen))
	var edits := HBoxContainer.new()
	paint_tools.add_child(edits)
	room.ui.button(edits,"撤销一笔",func(): room.action("undo",yaw,pitch))
	room.ui.button(edits,"清除笔迹",func(): room.action("wipe",yaw,pitch))
	room.ui.button(column,"离开房间",func(): room.leave_room("已离开房间"))
	room.ui.add_child(desk)
	desk.attach(room)
	lobby_camera()


func lobby_camera() -> void:
	feedback.reset()
	spirit.clear()
	paused = false
	pause.hide()
	marker_tool.hide()
	eye.position = Vector3(-18.6,1.65,10.5)
	eye.look_at(Vector3(-3.5,1.2,4.2))


func menu(open: bool) -> void:
	if open and room.job=="验货员": room.action("release_skill",yaw,pitch)
	if open: spirit.hide()
	else: get_viewport().gui_release_focus()
	paused = open
	pause.visible = open
	var a = room.actors.get(multiplayer.get_unique_id())
	color_button.visible = a!=null and a.may_paint(room.job)
	paint_tools.visible = color_button.visible
	pause_title.text="身体画板" if color_button.visible else "房间菜单"
	if open and color_button.visible:
		color_button.color=a.tint
		if DisplayServer.get_name()!="headless":
			swatch_image=get_viewport().get_texture().get_image()
			swatch_image.resize(320,180,Image.INTERPOLATE_BILINEAR)
			swatch_view.texture=ImageTexture.create_from_image(swatch_image)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if open or picking() else Input.MOUSE_MODE_CAPTURED


func reset_round(initial_yaw: float) -> void:
	feedback.reset()
	recoil = 0
	spirit.clear()
	room.ui.picker.hide()
	clear_reveal()
	yaw = initial_yaw
	pitch = 0
	menu(false)
	pad.pen=pad.PALETTE[0]
	brush_colour.color=pad.pen
	room.ui.show_game(true,false)
	desk.present(room.job)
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
		pane.custom_minimum_size=Vector2(290,150)
		pane.stretch=true
		pane.mouse_filter=Control.MOUSE_FILTER_IGNORE
		column.add_child(pane)
		var vp := SubViewport.new()
		vp.size=Vector2i(290,150)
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
	if event is InputEventKey and event.physical_keycode==KEY_F and not event.pressed and room.job=="验货员":
		room.action("release_skill",yaw,pitch)
		return
	var me: Actor=room.actors.get(multiplayer.get_unique_id())
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE:
				menu(not paused)
				return
			KEY_P:
				if me and me.may_paint(room.job) and not spirit.visible: menu(not paused)
				return
			KEY_1,KEY_2,KEY_3:
				if picking() and not paused: room.request_pick(event.physical_keycode-KEY_1,false)
				return
	if paused: return
	if picking(): return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode==KEY_T:
			room.action("whistle",yaw,pitch)
			return
		if event.physical_keycode==KEY_Q:
			if spirit.visible: spirit.hide()
			else: spirit.enter(eye,me)
			return
		if event.physical_keycode==KEY_V and spirit.visible:
			spirit.visit(eye,room)
			get_viewport().set_input_as_handled()
			return
	if spirit.visible:
		if event is InputEventMouseMotion:
			spirit.yaw-=event.relative.x*.0024
			spirit.pitch=clampf(spirit.pitch-event.relative.y*.0024,-1.49,1.49)
		return
	if event is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		yaw -= event.relative.x*.0024
		pitch = clampf(pitch-event.relative.y*.0024,-1.4,1.4)
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		room.action("shot",yaw,pitch)
	elif event is InputEventKey and event.pressed and not event.echo:
		var keys := {KEY_E:"settle",KEY_R:"reload" if room.own_hunter else "turn",KEY_F:"skill",KEY_SPACE:"jump"}
		if keys.has(event.physical_keycode): room.action(keys[event.physical_keycode],yaw,pitch)


func _physics_process(delta: float) -> void:
	if not room or room.phase not in ["hide","seek","frenzy"]: return
	if picking() or spirit.visible: return
	send_clock += delta
	if send_clock>=.032:
		send_clock = 0
		var axis := Vector2.ZERO if paused else Input.get_vector("walk_left","walk_right","walk_forward","walk_back")
		room.submit_move(axis,yaw,pitch,not paused and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT),not paused and Input.is_action_pressed("walk_fast"))


func picking() -> bool:
	return room and room.phase=="hide" and not room.own_cards.is_empty()


func _process(delta: float) -> void:
	if not room: return
	if room.phase in ["lobby","offline","result"]:
		audit_overlay.hide()
		room.ui.reticle.update_sight(false,false,false)
		if room.phase=="result":
			if not room.hosted: room.remaining=maxf(0,room.remaining-delta)
			room.ui.next_round.text="%d 秒后%s" % [maxi(0,ceili(room.remaining)),"返回房间" if room.round_no==4 else "重抽身份和职业"]
		pause.hide()
		marker_tool.hide()
		return
	var picker=room.ui.picker
	if picking() and not paused:
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
		picker.display(room.own_cards,room.library,room.remaining-room.HIDING+room.PICK_TIME)
	elif picker.visible:
		picker.hide()
		if not paused:
			get_viewport().gui_release_focus()
			Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	room.hint_time -= delta
	if not room.hosted:
		for a: Actor in room.actors.values():
			a.position = a.position.lerp(a.target_position,1-exp(-24*delta))
	var me: Actor = room.actors.get(multiplayer.get_unique_id())
	if paused and me:
		pad.strokes = me.strokes
		pad.queue_redraw()
		pad.base=me.tint
		pose_button.text="姿势　%s　 ›　点击切换"%["站立","蜷蹲","俯卧"][me.pose]
		brush_status.text="左侧　　正面　　右侧　　·　%d / 48 笔" % me.strokes.size()
		if me.hp<=0: menu(false)
	if spirit.visible and (not me or not me.locked or me.hp<spirit.body_hp): spirit.hide()
	var spectating: bool = room.job=="观战" or (me and me.hp<=0)
	var blind: bool = room.phase=="sync" or ((room.own_hunter or spectating) and room.phase=="hide")
	var aiming: bool = room.own_hunter and not spectating and not blind
	audit_overlay.visible=aiming and not paused and room.job=="验货员" and me!=null and me.skill_left<=0
	if audit_overlay.visible:
		preview_clock-=delta
		if preview_clock<=0:
			audit_preview=room.stock_check.examine(room,me,yaw,pitch)
			preview_clock=.10
		audit_overlay.queue_redraw()
	room.ui.show_game(blind,aiming,paused)
	var infinite:bool=aiming and room.in_frenzy(room.job)
	var punching:bool=aiming and me!=null and me.ammo+me.reserve==0 and not infinite
	room.ui.reticle.update_sight(aiming and not paused,infinite,punching)
	gun.visible=not punching
	mitt.visible=punching
	marker_tool.visible = aiming and not paused
	recoil = move_toward(recoil,0,delta*7)
	marker_tool.position.z = -.42+(-.15 if punching else .055)*recoil
	var dip:=0.0
	var sway:=0.0
	if me and aiming:
		dip=sin(PI*clampf(me.reload_left/Actor.RELOAD_TIME,0,1))
		var moving:=Input.get_vector("walk_left","walk_right","walk_forward","walk_back").length()
		grip_motion+=delta*moving*(11 if Input.is_action_pressed("walk_fast") else 8)
		sway=sin(grip_motion)*moving
	marker_tool.position.x=.22+sway*.010+dip*.048
	marker_tool.position.y=-.18+absf(sway)*.009-dip*.088
	marker_tool.rotation = Vector3(.12*recoil-.42*dip,.10+sway*.012,-.065+.60*dip)
	var follow := me
	if spectating:
		follow = null
		for other: Actor in room.actors.values():
			if other.hunter and other.hp>0:
				follow=other
				break
	for a: Actor in room.actors.values():
		if a.hunter and a.figure and a.figure.weapon:
			a.figure.weapon.visible=a.gun_out
			a.figure.aim_pitch=a.pitch
			a.figure.reload_fraction=a.reload_left/Actor.RELOAD_TIME
		if is_instance_valid(a.audit_lamp): a.audit_lamp.visible=a.hp>0 and a.audit_left>0
		if room.hosted: a.smooth_host_pose(Engine.get_physics_interpolation_fraction())
		a.visual.visible = not (a==follow and a.hunter)
	if spirit.visible:
		spirit.fly(eye,room,delta)
	elif follow:
		var camera_yaw := follow.yaw if spectating else yaw
		var camera_pitch := follow.pitch if spectating else pitch
		eye.rotation = Vector3(camera_pitch,camera_yaw,0)
		var anchor: Vector3=follow.visual.global_position
		if follow.hunter: eye.position = anchor+Vector3.UP*1.63
		else:
			var pivot := anchor+Vector3.UP*maxf(.14,follow.extent.y*.8)
			var dest := pivot+eye.basis.z*2.45+Vector3.UP*.47
			var q := PhysicsRayQueryParameters3D.create(pivot,dest,1)
			var hit := get_world_3d().direct_space_state.intersect_ray(q)
			eye.position = dest if hit.is_empty() else pivot.lerp(hit.position,.88)
			eye.look_at(pivot-eye.basis.z*.28)
	var ui = room.ui
	var seconds := maxi(0,ceili(room.remaining))
	ui.round_label.text = "第 %d / 4 轮" % room.round_no
	ui.clock_label.text = "%02d:%02d" % [seconds/60,seconds%60]
	ui.phase_label.text = {"sync":"货位同步","hide":"躲藏准备","seek":"搜捕倒计时","frenzy":"火力全开"}.get(room.phase,"")
	if room.phase=="seek" and room.in_frenzy(room.job): ui.phase_label.text="个人火力全开"
	ui.phase_label.self_modulate = Color("#ffac8a") if room.in_frenzy(room.job) else Color.WHITE
	var stage: int = 2 if room.in_frenzy(room.job) else ["hide","seek","frenzy"].find(room.phase)
	for i in ui.phase_marks.size():
		ui.phase_marks[i].color = (Art.RED if i==2 else Art.GOLD) if i==stage else Art.GREEN
	if spirit.visible:
		ui.situation.text = "灵魂出窍　·　镜头在 %d 楼" % clampi(floori(eye.position.y/4.2)+1,1,3)
	elif room.phase=="hide": ui.situation.text = "%d 秒后开门搜捕" % seconds
	elif room.phase=="sync": ui.situation.text = "正在核对每个人的陈设"
	else:
		var hunters := 0
		var hiders := 0
		for actor: Actor in room.actors.values():
			if actor.hp>0:
				if actor.hunter: hunters+=1
				else: hiders+=1
		ui.situation.text = "场上存活　抓捕 %d　/　躲藏 %d" % [hunters,hiders]
	if room.phase=="seek" and not room.in_frenzy(room.job): ui.situation.text+="　｜　最后 45 秒个人火力全开" if room.job=="火力大师" else "　｜　最后 30 秒火力全开"
	if room.phase=="seek" and room.remaining<=128 and room.remaining>120: ui.situation.text="即将错柜　·　%d 秒后换形"%ceili(room.remaining-120)
	ui.wait_title.text = "货位同步中" if room.phase=="sync" else ("等待观战" if spectating else "值班室待命")
	ui.wait_message.text = "所有人就绪后开始本轮" if room.phase=="sync" else ("值班室开门后开放观战" if spectating else "开门后用霰弹枪搜捕混在货物中的玩家")
	ui.role_label.text = "观战" if spectating else ("抓捕者" if room.own_hunter else "躲藏者")
	ui.health_label.visible = me!=null and not spectating
	ui.vitality.visible = ui.health_label.visible
	if ui.health_label.visible:
		ui.vitality.max_value = 100 if me.hunter else (120 if me.form=="cat" else 60)
		ui.vitality.value = me.hp
		ui.health_fill.bg_color=Art.RED if me.hp<=ui.vitality.max_value*.34 else Color("#82c5a3")
		ui.health_label.text = "♥  %d / %d" % [me.hp,int(ui.vitality.max_value)]
	if spectating: ui.occupation.text = "跟随巡场员"
	elif room.own_hunter: ui.occupation.text=room.job+"　·　"+("冷却 %d 秒"%ceili(me.skill_left) if me and me.skill_left>0 else ("自动感知" if room.job=="杀意感知" else "技能就绪"))
	elif room.job=="躲猫猫专家": ui.occupation.text = "躲猫猫专家　·　"+("可抵挡一枪" if me and me.hp>60 else "抵挡已用")
	elif room.job=="复制专家": ui.occupation.text = "复制专家　·　剩余 %d / 2"% (2-me.copy_count if me else 2)
	else: ui.occupation.text = room.job + ("　·　已使用" if me and me.used else "　·　本轮可用 1 次")
	ui.badge.visible=me!=null and not spectating
	if ui.badge.visible:
		var cd: float={"杀意感知":10.0,"验货员":room.AUDIT_CD,"火力大师":room.QUICK_LOAD_CD}.get(room.job,1.0)
		var ratio:=clampf(me.skill_left/cd,0,1)
		if ui.badge.cooldown_ratio!=ratio:
			ui.badge.cooldown_ratio=ratio
			ui.badge.queue_redraw()
		var passive:bool=room.job in ["杀意感知","躲猫猫专家","火力大师"]
		var charges:=2-me.copy_count if room.job=="复制专家" else int(not me.used)
		ui.badge.display(room.job,-1 if passive or me.hunter else charges,me.skill_left<=0 if me.hunter else (passive or charges>0))
	ui.shells.visible=aiming
	ui.equipment.visible=aiming or (me!=null and not spectating and room.phase in ["seek","frenzy"])
	if aiming and me:
		ui.shells.display(me.ammo,infinite,me.reload_left/Actor.RELOAD_TIME)
		ui.equipment.text="∞" if infinite else ("拳套" if punching else ("换弹 %.1f 秒"%me.reload_left if me.reload_left>0 else "%d  /  %d"%[me.ammo,me.reserve]))
	elif ui.equipment.visible and me:
		ui.equipment.text="♪  T  口哨  +5"
	if picking():
		ui.picker.assignment.text = "躲藏者　/　" + str(room.job)
	if not blind and not picking() and not paused:
		update_actions(me,spectating,aiming)
	room.ui.hint.text = room.hint_text if room.hint_time>0 else ""
	room.ui.hint.visible=not room.ui.hint.text.is_empty()


func update_actions(me: Actor, spectating: bool, aiming: bool) -> void:
	var ui = room.ui
	if spectating:
		ui.actions(["Tab","排名","Esc","房间菜单"],"正在观战")
		return
	if aiming:
		var frenzy: bool = room.in_frenzy(room.job)
		var keys:=["左键","连发" if frenzy else ("出拳" if me and me.ammo+me.reserve==0 else "开火"),"R","换弹","Tab","排名"]
		var caption:="无限弹药　·　射速 ×%d"%(4 if room.job=="火力大师" else 2) if frenzy else ("拳击距离 2 米" if me and me.ammo+me.reserve==0 else "霰弹枪　·　8 丸散射")
		if room.job=="火力大师" and not frenzy: keys.append_array(["F","快换"])
		if room.job=="验货员" and me and me.skill_left<=0:
			keys.append_array(["按住 F","抽检"])
			caption="核对货单　%.1f 秒"%me.audit_left if me.audit_left>0 else "对准 6 米内同柜的 2–4 件同款货"
		ui.actions(keys,caption)
		return
	if spirit.visible:
		ui.actions(["WASD","飞行","空格 / Ctrl","升降","V","看下一人","Q","回到本体"],"Shift 加速　·　本体留在原处，受击时自动回身")
		return
	if not me: return
	var article: Dictionary = Actor.Catalog.ITEMS.get(me.form,{})
	var form: String = article.get("title","百货小猫" if me.form=="cat" else "五分之一小人")
	var keys := ["E","起身","Q","灵魂出窍"] if me.locked else ["E","定身 / 悬停","R","转向","空格","二段跳"]
	if not spirit.visible: keys.append_array(["Tab","排名"])
	if me.may_paint(room.job): keys.append_array(["P","画身体"])
	elif not me.used:
		var skill: String={"伪装师":"缩小","逃生专家":"安全瞬移","复制专家":"原地复制","模型专家":"随机变形"}.get(room.job,"")
		if not skill.is_empty(): keys.append_array(["F",skill])
	var note := form+"　·　已落位" if me.locked else form+"　·　WASD 移动　·　Shift 奔跑"
	if not me.locked and room.phase=="hide" and not article.is_empty(): note+="\n"+str(article.hint)
	ui.actions(keys,note)


func sound(at: Vector3, cue: int, local: bool) -> void:
	if cue<0 or cue>=SOUNDS.size(): return
	if local and cue in [0,4]: recoil = 1
	var player := AudioStreamPlayer3D.new()
	add_child(player)
	player.global_position = at
	player.stream = SOUNDS[cue]
	player.unit_size = 7.0 if cue==3 else (3.0 if cue==0 else 2.0)
	player.max_distance = 28 if cue==3 else (26 if cue==0 else 16)
	player.volume_db = -1 if cue==0 else -5
	player.finished.connect(player.queue_free)
	player.play()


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
