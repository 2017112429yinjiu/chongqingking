extends SceneTree

var room
var out: String
var evidence := {}
var failed := false


func _initialize() -> void:
	call_deferred("run")


func check(key: String,ok: bool) -> void:
	evidence[key]=ok
	if not ok:
		failed=true
		push_error(key)


func frames(count: int) -> void:
	for i in count: await physics_frame


func key(code: Key,down := true) -> void:
	var event := InputEventKey.new()
	event.keycode=code
	event.physical_keycode=code
	event.pressed=down
	Input.parse_input_event(event)
	await frames(2)


func tap(code: Key) -> void:
	await key(code)
	await key(code,false)


func click(button: Control) -> void:
	var e := InputEventMouseButton.new()
	e.position=button.get_global_rect().get_center()
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=true
	root.push_input(e,true)
	e=e.duplicate()
	e.pressed=false
	root.push_input(e,true)
	await frames(2)


func photo(name: String) -> void:
	if DisplayServer.get_name()=="headless": return
	for i in 3: await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out.path_join(name+".jpg"),.92)


func select_job(job: String) -> void:
	for i in room.ui.practice_role.item_count:
		if room.ui.practice_role.get_item_metadata(i)==job: room.ui.practice_role.select(i)


func run() -> void:
	out=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	change_scene_to_file("res://private_room.tscn")
	await scene_changed
	room=current_scene
	room.room_port=int(OS.get_cmdline_user_args()[1])
	await frames(4)
	await photo("main")
	check("public play is the focused title action",room.ui.public_join_button.has_focus())
	room.ui.address.text=""
	await click(room.ui.public_join_button)
	check("public play works with an empty LAN address",room.online and room.joining_public_server and room.ui.lobby.visible)
	if room.online:
		var transport: ENetMultiplayerPeer=room.multiplayer.multiplayer_peer
		var connections:=transport.host.get_peers()
		check("public play dials the Shanghai endpoint",connections.size()==1 and connections[0].get_remote_address()==room.PUBLIC_SERVER_IP and connections[0].get_remote_port()==room.PORT)
	await click(room.ui.leave_button)
	check("leaving restores the public entry",not room.online and not room.joining_public_server and room.ui.public_join_button.has_focus())
	await click(room.ui.join_page_button)
	check("join page exposes the address and connection action",room.ui.join_form.visible and room.ui.address.has_focus())
	await photo("join")
	room.ui.address.text=""
	await click(room.ui.join_button)
	check("invalid address stays editable",not room.online and room.ui.status.text.contains("地址"))
	await click(room.ui.back_button)
	await click(room.ui.host_button)
	check("one player cannot start",room.hosted and room.ui.start_button.disabled)
	await click(room.ui.add_bot_button)
	check("three seats unlock start",room.names.size()==3 and not room.ui.start_button.disabled and room.ui.practice_role.visible)
	await photo("lobby")
	select_job("模型专家")
	room.store.layout.start_round(1205)
	seed(2211)
	room.ui.start_button.pressed.emit()
	await frames(5)
	var me=room.actors[1]
	var picker=room.ui.picker
	check("private cards shown to hider",picker.visible and room.own_cards.size()==2)
	check("hider sees the round clock and preparation time",room.ui.clock_label.text=="00:45" and room.ui.situation.text.contains("45 秒"))
	var seen: Array=room.own_cards.cards.duplicate()
	await photo("choose")
	for i in 3:
		var before: Dictionary=room.own_cards.duplicate(true)
		await click(picker.redraws[i])
		var fresh: String=room.own_cards.cards[i]
		check("fresh card %d"%i,fresh not in seen and room.own_cards.spent[i] and picker.redraws[i].disabled)
		seen.append(fresh)
		for j in 3:
			if j!=i: check("only slot %d changes with %d stable"%[i,j],before.cards[j]==room.own_cards.cards[j] and before.spent[j]==room.own_cards.spent[j])
		room.accept_pick(1,room.serial,i,fresh,true)
		check("one redraw %d"%i,fresh==room.own_cards.cards[i])
	room.accept_pick(1,room.serial-1,1,seen[4],false)
	room.accept_pick(1,room.serial,1,seen[1],false)
	check("expired and stale choices ignored",not room.own_cards.is_empty())
	await tap(KEY_2)
	check("shortcut confirms new second article",room.own_cards.is_empty() and not picker.visible and me.form==seen[4])
	await photo("hider")
	await tap(KEY_Q)
	check("free body cannot detach",not room.view.spirit.visible)
	await frames(10)
	room.view.yaw=0
	Input.action_press("walk_back")
	await frames(26)
	Input.action_release("walk_back")
	await frames(6)
	await tap(KEY_E)
	check("body settled",me.locked)
	var origin: Vector3=me.position
	await tap(KEY_P)
	check("ordinary settled merchandise has no drawing UI",not room.view.paused)
	var raw:=PackedVector2Array([Vector2(.2,.4),Vector2(.8,.4)])
	var prior_tint: Color=me.tint
	room.paint(raw,Color.RED)
	for verb in ["tint","wipe","undo"]: room.accept_action(1,room.serial,verb,0,0,Color.RED)
	check("ordinary merchandise paint and edit requests rejected",me.tint==prior_tint and me.strokes.is_empty() and not room.ink_cache.has(1))
	await tap(KEY_Q)
	var spirit=room.view.spirit
	check("settled body can detach",spirit.visible)
	await tap(KEY_V)
	check("visits hunter first",spirit.visited==1)
	await photo("spirit")
	await tap(KEY_V)
	check("can inspect another participant",spirit.visited==2)
	await key(KEY_SPACE)
	await frames(140)
	await key(KEY_SPACE,false)
	check("free flight reaches third floor inside",room.view.eye.position.y>8.4 and room.view.eye.position.y<=spirit.HIGH.y)
	await tap(KEY_E)
	await tap(KEY_F)
	check("flight leaves body in place and skills unused",me.locked and me.position.distance_to(origin)<.025 and not me.used)
	await tap(KEY_Q)
	check("manual return stays settled",not spirit.visible and me.locked and room.view.eye.position.distance_to(origin)<3.4)
	await tap(KEY_Q)
	# Controlled shot fixture: the normal tagger, body collider and damage path.
	var hunter=room.actors.values().filter(func(a): return a.hunter)[0]
	room.set_phase("seek",150)
	hunter.position=origin+Vector3(0,0,1.3)
	await frames(1)
	var d: Vector3=(me.position+Vector3.UP*me.extent.y*.5-hunter.position-Vector3.UP*1.63).normalized()
	room.accept_action(hunter.peer_id,room.serial,"shot",atan2(-d.x,-d.z),asin(d.y))
	await frames(4)
	check("tag eliminates body and enters spectator view",me.hp==0 and not spirit.visible and room.ui.role_label.text=="观战")
	await tap(KEY_Q)
	room.finish_round(false,"时间到")
	await frames(4)
	check("reveal clears spirit and opens scoreboard",not spirit.visible and room.ui.score.visible and not room.ui.controls_panel.visible)
	check("score rows correspond to the three participants",room.ui.ledger.rows.get_child_count()==24 and room.ui.ledger.headers.get_child_count()==8 and room.ui.next_round.text.contains("秒后"))
	await photo("score")
	room.lobby_all("QA")
	select_job("模型专家")
	room.start_match()
	await frames(5)
	check("new deal restores all redraws",room.own_cards.spent==[false,false,false])
	var third: String=room.own_cards.cards[2]
	await click(picker.models[2].get_viewport().get_parent())
	check("mouse selects actual model",room.own_cards.is_empty() and room.actors[1].form==third)
	room.lobby_all("QA")
	select_job("伪装师")
	room.start_match()
	await frames(5)
	room.request_pick(0,false)
	me=room.actors[1]
	check("painter drawn in regular room",room.job=="伪装师")
	me.position=origin
	await frames(6)
	await tap(KEY_F)
	check("F gives 34.4 cm miniature and retains 60 HP",me.form=="mini" and is_equal_approx(me.collider.shape.height,.344) and is_equal_approx(me.collider.shape.radius,.064) and me.hp==60)
	me.position=Vector3(29.12,9.10,4.66)
	await frames(8)
	room.paint(raw,Color.RED)
	check("unanchored paint packets are ignored",me.strokes.is_empty())
	await tap(KEY_P)
	check("P anchors and opens the studio on the travel packing table",me.locked and me.is_on_floor() and room.view.studio.visible)
	await tap(KEY_P)
	check("closing the studio keeps the tabletop hiding spot",me.locked and not room.view.paused)
	await tap(KEY_P)
	check("settled painter opens body tools",me.locked and room.view.paused and room.view.studio.visible)
	room.accept_action(1,room.serial,"tint",0,0,Color.AQUA)
	var editor=room.view.studio
	var stroke:=InputEventMouseButton.new()
	stroke.button_index=MOUSE_BUTTON_LEFT
	stroke.pressed=true
	stroke.position=editor.size*.5
	root.push_input(stroke,true)
	stroke=stroke.duplicate()
	stroke.pressed=false
	root.push_input(stroke,true)
	await frames(3)
	check("mouse stroke reaches body skin and network cache",me.strokes.size()==1 and room.ink_cache.get(1,[]).size()==1 and me.tint==Color.AQUA)
	check("colour wheel and all paint sliders fit without covering the subject",editor.get_global_rect().encloses(editor.palette.get_global_rect()) and not editor.palette.get_global_rect().has_point(editor.size*.5))
	await photo("paint")
	var sheet: Rect2=editor.get_global_rect()
	var viewport: Rect2=editor.get_viewport_rect()
	check("studio fits viewport",viewport.encloses(sheet))
	for b in editor.controls.find_children("*","Button",true,false):
		if b.is_visible_in_tree(): check("paint tool on screen "+b.text,sheet.encloses(b.get_global_rect()))
	await click(editor.undo_key)
	check("undo restores miniature base colour",me.strokes.is_empty() and me.figure.skin.albedo_texture==null and me.figure.skin.albedo_color==Color.AQUA)
	await tap(KEY_P)
	room.lobby_all("QA")
	select_job("模型专家")
	room.start_match()
	await frames(5)
	var first: String=room.own_cards.cards[0]
	room.request_pick(0,true)
	var fallback: String=room.own_cards.cards[0]
	await frames(610)
	check("timeout uses current first card",first!=fallback and room.own_cards.is_empty() and room.actors[1].form==fallback)
	room.lobby_all("QA")
	room.ui.practice_role.select(1)
	room.start_match()
	await frames(5)
	await tap(KEY_Q)
	await tap(KEY_P)
	room.paint(raw,Color.RED)
	check("hunter has no painting tools",not room.view.paused and not room.ink_cache.has(1))
	check("hunter has no draft or spirit",room.own_cards.is_empty() and not picker.visible and not spirit.visible and room.ui.veil.visible)
	await photo("waiting")
	room.set_phase("seek",room.SEARCH+room.FRENZY)
	await frames(4)
	check("hunter sees the search reticle and shell supply",room.ui.reticle.visible and room.ui.phase_label.text=="搜捕倒计时" and room.ui.shells.visible and room.ui.equipment.text=="6  /  30")
	check("regular search also shows time through the finale",room.ui.clock_label.text=="04:00")
	room.sense(room.actors[1])
	await photo("seek")
	room.set_phase("frenzy",room.FRENZY)
	await frames(4)
	check("frenzy switches the shot instructions",room.ui.phase_label.text=="火力全开" and room.ui.shells.infinite and room.ui.reticle.frenzy)
	await photo("frenzy")
	await tap(KEY_ESCAPE)
	check("menu covers shooting controls",room.view.paused and not room.ui.reticle.visible and not room.ui.controls_panel.visible)
	await photo("pause")
	room.leave_room("已离开房间")
	await frames(3)
	await click(room.ui.practice_button)
	check("one click practice starts with two AI",room.hosted and room.phase in ["sync","hide"] and room.names.size()==3 and room.controllers.size()==2)
	room.lobby_all("人数上限验证")
	for i in 13: room.add_bots()
	await frames(3)
	check("full room roster scrolls and add button is disabled",room.names.size()==16 and room.ui.add_bot_button.disabled and room.ui.roster_box.get_v_scroll_bar().visible)
	await click(room.ui.start_button)
	await frames(4)
	room.finish_round(false,"时间到")
	await frames(4)
	var table_scroll: ScrollContainer=room.ui.ledger.scroll
	var header_before: Vector2=room.ui.ledger.headers.global_position
	table_scroll.scroll_vertical=1000
	await frames(2)
	check("all sixteen results are accessible",room.ui.ledger.rows.get_child_count()==128 and room.ui.ledger.headers.global_position==header_before and table_scroll.scroll_vertical>0)
	await key(KEY_TAB,true)
	check("sixteen entries and four headings in live rank overlay",room.view.desk.board.visible and room.view.desk.table.get_child_count()==68)
	await key(KEY_TAB,false)
	await photo("full_score")
	await click(room.ui.score_exit)
	await click(room.ui.solo_button)
	await frames(5)
	check("walkthrough opens from main menu",current_scene and current_scene.scene_file_path=="res://walk.tscn")
	await tap(KEY_ESCAPE)
	var back: Button=current_scene.return_to_menu
	check("walkthrough offers a route home",back.is_visible_in_tree())
	await click(back)
	await frames(5)
	check("walkthrough returns to title",current_scene.scene_file_path=="res://private_room.tscn" and current_scene.ui.home.visible)
	var file:=FileAccess.open(out.path_join("controls.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(evidence,"  "))
	file.close()
	quit(1 if failed else 0)
