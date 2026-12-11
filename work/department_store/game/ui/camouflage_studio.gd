extends Control

signal closed
const Art=preload("res://ui/store_theme.gd")
const Ink=preload("res://body_ink.gd")
const BodyPick=preload("res://body_pick.gd")
const POSES=["站立","蜷蹲","俯卧"]
const POSE_ACTIONS=["pose_stand","pose_curl","pose_prone"]
var room
var subject
var eye: Camera3D
var pick:=BodyPick.new()
var pen:=Color.WHITE
var palette:=preload("res://ui/ink_palette.gd").new()
var surface:=Ink.DEFAULT_FINISH
var palette_open:=true
var info:=Label.new()
var status:=Label.new()
var controls:=VBoxContainer.new()
var editing_controls: Array[Control]=[]
var pose_keys: Array[Button]=[]
var sizes: Array[Button]=[]
var fill_key:=Button.new()
var dropper:=Button.new()
var inspect_key:=Button.new()
var finish_key:=Button.new()
var undo_key:=Button.new()
var radius:=5
var azimuth:=0.0
var elevation:=.10
var zoom:=.71
var inspect:=false
var sampling:=false
var drawing:=false
var orbiting:=false
var section:=""
var cursor:=Vector2(-100,-100)
var path:=PackedVector2Array()
var preview:=PackedVector2Array()
var saved_fov:=72.0
var last_pose:=-1
var capture:=SubViewport.new()
var sample_eye:=Camera3D.new()
var generation:=0
var sample_pending:=false

func attach(owner_room, camera: Camera3D) -> void:
	room=owner_room
	eye=camera
	theme=room.ui.design
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	hide()
	var top:=VBoxContainer.new()
	add_child(top)
	top.position=Vector2(28,20)
	var heading:=Art.label(top,"身体涂装",29,Art.PAPER)
	heading.add_theme_font_override("font",room.ui.display_font)
	Art.hud_text(heading)
	top.add_child(status)
	Art.hud_text(status)
	add_child(controls)
	controls.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	controls.grow_vertical=Control.GROW_DIRECTION_BEGIN
	controls.offset_left=24
	controls.offset_bottom=-12
	controls.add_theme_constant_override("separation",1)
	var inks:=HBoxContainer.new()
	controls.add_child(inks)
	palette.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	palette.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	palette.offset_right=-16
	palette.offset_top=16
	palette.ink_changed.connect(func(color: Color,finish: Vector3): pen=color; surface=finish; queue_redraw())
	add_child(palette)
	add_tool(inks,Button.new(),"C  调色簿",toggle_palette)
	add_tool(inks,dropper,"现场吸色",func(): sampling=not sampling; update_tools())
	add_tool(inks,fill_key,"铺底色",func(): room.fill_body(pen,surface))
	var tools_row:=HBoxContainer.new()
	controls.add_child(tools_row)
	editing_controls.assign([inks,tools_row])
	for i in Ink.BRUSHES.size():
		var b:=Button.new()
		sizes.append(b)
		add_tool(tools_row,b,["细笔","中笔","宽笔"][i],func(): radius=Ink.BRUSHES[i]; update_tools())
	add_tool(tools_row,undo_key,"撤销",func(): room.action("undo",room.view.yaw,room.view.pitch))
	add_tool(tools_row,Button.new(),"清空笔迹",func(): room.action("wipe",room.view.yaw,room.view.pitch))
	var poses:=HBoxContainer.new()
	controls.add_child(poses)
	for i in POSES.size():
		var b:=Button.new()
		pose_keys.append(b)
		editing_controls.append(b)
		add_tool(poses,b,str(i+1)+" "+POSES[i],func(): select_pose(i))
	var turn_key:=Button.new()
	editing_controls.append(turn_key)
	add_tool(poses,turn_key,"转向 R",func(): turn(false))
	add_tool(poses,inspect_key,"V  试藏",toggle_inspection)
	add_tool(poses,finish_key,"P  收笔",close_editor)
	controls.add_child(info)
	Art.hud_text(info)
	info.add_theme_font_size_override("font_size",14)
	capture.disable_3d=false
	capture.render_target_update_mode=SubViewport.UPDATE_DISABLED
	add_child(capture)
	capture.add_child(sample_eye)
	sample_eye.current=true

func add_tool(row: HBoxContainer,b: Button,title: String,action: Callable) -> void:
	b.text=title
	b.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	b.add_theme_font_size_override("font_size",16)
	b.pressed.connect(action)
	row.add_child(b)

func toggle_palette() -> void:
	if inspect: return
	palette_open=not palette_open
	update_tools()

func begin(actor, angle: float) -> void:
	cursor=Vector2(-100,-100)
	generation+=1
	subject=actor
	pick.bind(subject.figure)
	azimuth=angle
	elevation=.10
	zoom=.71
	inspect=false
	sampling=false
	sample_pending=false
	last_pose=-1
	saved_fov=eye.fov
	show()
	update_camera()
	update_tools()

func end() -> void:
	if not visible: return
	generation+=1
	cancel_stroke()
	orbiting=false
	subject=null
	pick.surfaces.clear()
	eye.fov=saved_fov
	hide()

func select_pose(i: int) -> void:
	if inspect or not is_instance_valid(subject): return
	finish_stroke()
	room.action(POSE_ACTIONS[i],room.view.yaw,room.view.pitch)

func close_editor() -> void:
	finish_stroke()
	closed.emit()

func turn(reverse: bool) -> void:
	if inspect: return
	finish_stroke()
	room.action("paint_turn_left" if reverse else "paint_turn_right",room.view.yaw,room.view.pitch)

func toggle_inspection() -> void:
	finish_stroke()
	sampling=false
	inspect=not inspect
	update_camera()
	update_tools()

func update_tools() -> void:
	for widget in editing_controls: widget.visible=not inspect
	palette.visible=palette_open and not inspect
	dropper.text="点击场景取色" if sampling else "取景吸色"
	inspect_key.text="V  回到近景" if inspect else "V  试藏"
	for i in sizes.size(): sizes[i].modulate=Art.GOLD if radius==Ink.BRUSHES[i] else Color.WHITE
	for i in pose_keys.size(): pose_keys[i].modulate=Art.GOLD if is_instance_valid(subject) and subject.pose==i else Color.WHITE
	info.text="右键拖动环看　·　V 回到身体继续画" if inspect else "左键画身体　·　空格 + 单击吸色　·　右键拖动环看　·　滚轮缩放"
	if status: status.text="巡场视角" if inspect else ("点击墙面、地砖或货品取色" if sampling else "在藏点配色")
	queue_redraw()

func update_camera() -> void:
	if not visible or not is_instance_valid(subject): return
	var seconds:=maxi(0,ceili(room.remaining))
	var mode: String="巡场视角" if inspect else ("单击墙面、地砖或货品取色" if sampling else "在藏点配色")
	status.text="%s   ·   %02d:%02d" % [mode,seconds/60,seconds%60]
	if not inspect:
		status.text+="   ·   %d/%d 笔" % [subject.strokes.size(),Ink.LIMIT]
		if subject.strokes.size()>=Ink.LIMIT: status.text+="   撤销一笔可继续"
	if last_pose!=subject.pose:
		last_pose=subject.pose
		update_tools()
	var pivot: Vector3=subject.visual.global_position+Vector3.UP*subject.extent.y*.50
	var arm:=Vector3(sin(azimuth)*cos(elevation),sin(elevation),cos(azimuth)*cos(elevation))
	var offset:=arm*zoom
	if inspect:
		offset=arm*2.4
		offset.y+=1.5
	var goal:=pivot+offset
	var q:=PhysicsRayQueryParameters3D.create(pivot,goal,1)
	var hit:=eye.get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty(): goal=pivot.lerp(hit.position,.91)
	if goal.distance_squared_to(pivot)<.0005: return
	eye.position=goal
	eye.look_at(pivot)
	eye.fov=64.0 if inspect else 44.0

func finish_stroke() -> void:
	if not path.is_empty() and is_instance_valid(subject):
		room.paint(path,pen,radius,section,surface)
	cancel_stroke()

func cancel_stroke() -> void:
	drawing=false
	path=PackedVector2Array()
	preview=PackedVector2Array()
	section=""
	queue_redraw()

func dab(pos: Vector2) -> void:
	if subject.strokes.size()>=Ink.LIMIT: return
	var hit:=pick.hit(eye,pos)
	if hit.is_empty():
		finish_stroke()
		drawing=true
		return
	if section!=hit.section or path.size()>=Ink.MAX_POINTS or (not preview.is_empty() and preview[-1].distance_to(pos)>40):
		finish_stroke()
		drawing=true
	section=hit.section
	if not preview.is_empty() and preview[-1].distance_to(pos)<1.5: return
	path.append(hit.uv)
	preview.append(pos)
	queue_redraw()

func sample_world(pos: Vector2) -> void:
	if sample_pending or DisplayServer.get_name()=="headless": return
	var ticket:=generation
	sample_pending=true
	capture.world_3d=eye.get_world_3d()
	capture.size=get_viewport().get_texture().get_size()
	sample_eye.global_transform=eye.global_transform
	sample_eye.fov=eye.fov
	sample_eye.near=eye.near
	sample_eye.far=eye.far
	capture.render_target_update_mode=SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	if ticket!=generation or not visible: return
	var img:=capture.get_texture().get_image()
	var pixel:=Vector2i(pos/size*Vector2(img.get_size())).clamp(Vector2i.ZERO,img.get_size()-Vector2i.ONE)
	sample_pending=false
	palette.sample_world(img.get_pixelv(pixel))
	sampling=false
	update_tools()

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_RIGHT,MOUSE_BUTTON_MIDDLE:
				finish_stroke()
				orbiting=event.pressed
			MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN:
				if event.pressed:
					zoom=clampf(zoom*(.88 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.14),.31,1.6)
					update_camera()
			MOUSE_BUTTON_LEFT:
				if not event.pressed: finish_stroke()
				elif event.alt_pressed or Input.is_physical_key_pressed(KEY_SPACE) or sampling: sample_world(event.position)
				elif not inspect and not orbiting:
					drawing=true
					dab(event.position)
		accept_event()
	elif event is InputEventMouseMotion:
		cursor=event.position
		queue_redraw()
		if orbiting:
			azimuth-=event.relative.x*.009
			elevation=clampf(elevation+event.relative.y*.007,-1.18,1.30)
			update_camera()
		elif drawing: dab(event.position)
		accept_event()

func _input(event: InputEvent) -> void:
	if not visible or not (event is InputEventKey and event.pressed and not event.echo): return
	if get_viewport().gui_get_focus_owner() is LineEdit: return
	if event.ctrl_pressed and event.physical_keycode>=KEY_1 and event.physical_keycode<=KEY_6:
		palette.select_slot(event.physical_keycode-KEY_1)
		get_viewport().set_input_as_handled()
		return
	match event.physical_keycode:
		KEY_C: toggle_palette()
		KEY_SPACE: pass
		KEY_P,KEY_ESCAPE: close_editor()
		KEY_R: turn(event.shift_pressed)
		KEY_V: toggle_inspection()
		KEY_1,KEY_2,KEY_3: select_pose(event.physical_keycode-KEY_1)
		KEY_Z:
			if not event.ctrl_pressed: return
			room.action("undo",room.view.yaw,room.view.pitch)
		_: return
	get_viewport().set_input_as_handled()

func _draw() -> void:
	# Darken the tools only. The usable area above them retains the scene's colours.
	var depth:=controls.size.y+24
	var clear:=Color("#102b2600")
	var dark:=Color("#102b26f4")
	draw_polygon(PackedVector2Array([Vector2(0,size.y-depth-15),Vector2(size.x,size.y-depth-15),size,Vector2(0,size.y)]),PackedColorArray([clear,clear,dark,dark]))
	if not inspect and not orbiting and cursor.y>84 and cursor.y<size.y-depth:
		draw_arc(cursor,radius+3,0,TAU,28,Color("#172c28"),2,true)
		draw_arc(cursor,radius+2,0,TAU,28,Color.WHITE,1,true)
	if preview.size()>1: draw_polyline(preview,pen,maxf(2,radius*.7),true)
	elif preview.size()==1: draw_circle(preview[0],radius*.4,pen)
