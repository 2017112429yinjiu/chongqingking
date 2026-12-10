extends Control

const Art=preload("res://ui/store_theme.gd")
const LESSONS={
	"杀意感知":["锁定方向","自动 · 每 10 秒","循红色弧线转身，再检查那个方向的货架。"],
	"验货员":["成组抽检","按住 F  1.5 秒","框住 6 米内 2 至 4 件同款货。验出异样后再逐件排查。冷却 12 秒。"],
	"火力大师":["快速装填","F  快换弹匣","常态双倍射速，少弹时按 F 从备弹补满。冷却 18 秒，最后 45 秒进入无限弹。"],
	"伪装师":["涂鸦与摆姿","F  缩小   E  定身   P  画板","在画板换站、蹲、卧姿，取身后环境色，再顺着墙面纹路画。"],
	"逃生专家":["撤离货区","F  安全瞬移","每轮一次。落点周围 50 米内无抓捕者，找不到落点时保留机会。"],
	"躲猫猫专家":["利用高差","Shift  疾跑   空格 ×2","以小猫入场，跳上柜顶再按 E 悬停。首发命中最多打掉第一段生命。"],
	"复制专家":["留下替身","F  原地复制","在可落位的地面留下同款，再绕到另一组真货旁。每轮可留两个。"],
	"模型专家":["临场改装","F  随机换形","每轮一次。留出身边空间再变形，拿到新货样后寻找同类。"]
}
var room
var guide:=PanelContainer.new()
var board:=PanelContainer.new()
var badge:=preload("res://ui/occupation_badge.gd").new()
var skill_title:=Label.new()
var binding:=Label.new()
var tip:=Label.new()
var table:=GridContainer.new()
var sketch:=Control.new()
var guide_time:=0.0
var shown_rows: Array=[]
var track:=Control.new()
var score_chip:=Label.new()

func attach(owner_room) -> void:
	room=owner_room
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	theme=room.ui.menu.theme
	for card in [guide,board]:
		add_child(card)
		card.add_theme_stylebox_override("panel",Art.box(Art.INK,Art.GOLD,18,10))
		card.mouse_filter=Control.MOUSE_FILTER_IGNORE
		card.hide()
	guide.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	guide.grow_horizontal=Control.GROW_DIRECTION_BOTH
	guide.grow_vertical=Control.GROW_DIRECTION_BEGIN
	guide.offset_bottom=-12
	var row:=HBoxContainer.new()
	row.add_theme_constant_override("separation",14)
	guide.add_child(row)
	row.add_child(badge)
	sketch.custom_minimum_size=Vector2(94,66)
	sketch.mouse_filter=Control.MOUSE_FILTER_IGNORE
	row.add_child(sketch)
	sketch.draw.connect(draw_lesson)
	var col:=VBoxContainer.new()
	col.custom_minimum_size.x=460
	row.add_child(col)
	var title_row:=HBoxContainer.new()
	col.add_child(title_row)
	title_row.add_child(skill_title)
	skill_title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	room.ui.style_label(skill_title,21,Art.GOLD,room.ui.display_font)
	Art.label(title_row,"H  收起 / 重看",13,Art.MUTED)
	col.add_child(binding)
	room.ui.style_label(binding,16,Art.PAPER)
	col.add_child(tip)
	tip.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	room.ui.style_label(tip,14,Art.MUTED)
	Art.center(board,Control.PRESET_CENTER)
	var list:=VBoxContainer.new()
	board.add_child(list)
	Art.label(list,"全场积分榜",26,Art.GOLD)
	Art.rule(list,Art.GREEN)
	table.columns=4
	table.add_theme_constant_override("h_separation",22)
	table.add_theme_constant_override("v_separation",1)
	list.add_child(table)
	track.custom_minimum_size=Vector2(264,21)
	track.mouse_filter=Control.MOUSE_FILTER_IGNORE
	room.ui.phase_marks[0].get_parent().get_parent().add_child(track)
	track.draw.connect(draw_track)
	add_child(score_chip)
	score_chip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	score_chip.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	score_chip.offset_right=-22
	score_chip.offset_top=18
	score_chip.add_theme_stylebox_override("normal",Art.box(Art.INK,Art.GREEN,14,8))
	room.ui.style_label(score_chip,16,Art.PAPER)
	score_chip.hide()
	for control: Control in guide.find_children("*","Control",true,false): control.mouse_filter=Control.MOUSE_FILTER_IGNORE
	z_index=15

func present(job: String) -> void:
	var item: Array=LESSONS.get(job,[])
	if item.is_empty():
		guide.hide()
		return
	badge.display(job,-1,true)
	skill_title.text=("涂鸦师（伪装师）" if job=="伪装师" else job)+"  /  "+item[0]
	binding.text=item[1]
	tip.text=item[2]
	sketch.queue_redraw()
	guide.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	guide.grow_horizontal=Control.GROW_DIRECTION_END
	guide.grow_vertical=Control.GROW_DIRECTION_END
	guide_time=9
	guide.show()
	layout_guide()

func layout_guide() -> void:
	guide.reset_size()
	if room.own_hunter or room.own_cards.is_empty():
		guide.position=Vector2(24,108)
	else:
		guide.position=Vector2((size.x-guide.size.x)*.5,size.y-guide.size.y-12)

func draw_track() -> void:
	var w:=track.size.x-16
	var phase: String=room.phase
	var y:=11.0
	var length:=285.0
	var elapsed: float=45-room.remaining if phase=="hide" else length-room.remaining
	if phase=="sync": elapsed=0
	var xs: Array=[0.0,45.0,165.0,240.0 if room.job=="火力大师" else 255.0,285.0]
	track.draw_line(Vector2(8,y),Vector2(8+w,y),Art.GREEN,3)
	var t:=clampf(elapsed/length,0,1)
	track.draw_line(Vector2(8,y),Vector2(8+w*t,y),Art.GOLD,3)
	for value: float in xs:
		var x:=8+w*value/length
		track.draw_circle(Vector2(x,y),3.4,Art.GOLD if elapsed>=value else Art.MUTED)
	track.draw_circle(Vector2(8+w*t,y),5,Art.PAPER)

func refresh_board() -> void:
	var rows: Array=room.standings
	if room.phase=="lobby":
		rows=[]
		var totals_by_id: Dictionary={}
		for entry in room.last_summary.get("lines",[]): totals_by_id[entry.id]=int(entry.total)
		for id in room.names: rows.append([id,room.names[id],0,totals_by_id.get(id,0)])
		rows.sort_custom(func(a,b): return a[3]>b[3] if a[3]!=b[3] else a[0]<b[0])
	if room.phase=="result":
		rows=[]
		for line in room.result_data.get("lines",[]): rows.append([line.id,line.name,int(line.points),int(line.total)])
	# A player who joined mid-round observes until the next draw.
	if rows.size()<room.names.size():
		rows=rows.duplicate()
		for id in room.names:
			if not rows.any(func(row): return row[0]==id):
				rows.append([id,room.names[id],0,0])
		rows.sort_custom(func(a,b): return a[3]>b[3] if a[3]!=b[3] else a[0]<b[0])
	if rows==shown_rows and table.get_child_count()>0: return
	shown_rows=rows.duplicate(true)
	for child in table.get_children():
		table.remove_child(child)
		child.queue_free()
	for head in ["排名","玩家","本轮","累计"]: Art.label(table,head,14,Art.MUTED)
	var rank:=0
	for i in rows.size():
		var r: Array=rows[i]
		if i==0 or rows[i-1][3]!=r[3]: rank=i+1
		var tint:=Art.GOLD if r[0]==multiplayer.get_unique_id() else Art.PAPER
		Art.label(table,"%02d"%rank,15,tint)
		var who:=Art.label(table,str(r[1]),15,tint)
		who.custom_minimum_size.x=175
		who.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		Art.label(table,str(r[2]),15,tint)
		Art.label(table,str(r[3]),15,tint)

func _input(event: InputEvent) -> void:
	if not room or room.phase not in ["lobby","sync","hide","seek","frenzy","result"]: return
	if event is InputEventKey and not event.echo:
		if event.physical_keycode==KEY_TAB:
			board.visible=event.pressed
			if board.visible: refresh_board()
			get_viewport().set_input_as_handled()
		elif event.physical_keycode==KEY_H and event.pressed and room.phase not in ["lobby","result"]:
			if guide.visible: guide.hide()
			else: present(room.job)
			get_viewport().set_input_as_handled()

func _process(delta: float) -> void:
	if not room: return
	score_chip.visible=room.phase in ["hide","seek","frenzy"] and not room.view.paused
	if score_chip.visible:
		var rank:=0
		var id:=multiplayer.get_unique_id()
		for i in room.standings.size():
			var line: Array=room.standings[i]
			if i==0 or room.standings[i-1][3]!=line[3]: rank=i+1
			if line[0]==id:
				score_chip.text="第 %d 名   ·   %d 分     Tab 榜单"%[rank,line[3]]
				break
	if room.phase in ["offline","lobby"]:
		guide.hide()
		if room.phase=="offline": board.hide()
		elif board.visible: refresh_board()
		return
	if not get_window().has_focus() and not Input.is_physical_key_pressed(KEY_TAB): board.hide()
	if board.visible: refresh_board()
	if guide.visible:
		layout_guide()
		guide_time-=delta
		if guide_time<=0 or room.phase=="result" or room.view.paused: guide.hide()
	track.queue_redraw()


func draw_lesson() -> void:
	var c:=Art.PAPER
	var g:=Art.GOLD
	var a:=Vector2(13,39)
	var b:=Vector2(74,39)
	var y:=sketch.size.y*.5-32
	sketch.draw_set_transform(Vector2(0,y))
	sketch.draw_line(Vector2(4,53),Vector2(88,53),Art.GREEN,2)
	match room.job:
		"复制专家","模型专家","验货员":
			for x in [9,39,66]:
				if x==66 and room.job=="模型专家": sketch.draw_circle(Vector2(x+6,39),10,g)
				else: sketch.draw_rect(Rect2(x,30,17,21),g if x==66 else c,false,2)
			if room.job=="验货员":
				sketch.draw_arc(Vector2(48,38),17,0,TAU,28,g,2)
				sketch.draw_line(Vector2(58,51),Vector2(66,59),g,3)
			else: sketch.draw_line(Vector2(27,20),Vector2(72,20),g,2)
		"伪装师":
			sketch.draw_circle(Vector2(16,22),5,c)
			sketch.draw_line(Vector2(16,28),Vector2(16,50),c,5)
			sketch.draw_circle(Vector2(62,42),5,g)
			sketch.draw_line(Vector2(68,45),Vector2(85,45),g,5)
			sketch.draw_arc(Vector2(44,32),11,PI*1.1,PI*1.92,15,g,2)
		"躲猫猫专家","逃生专家":
			sketch.draw_rect(Rect2(65,32,21,20),c,false,2)
			for i in 12:
				var t:=i/12.0
				sketch.draw_circle(a.lerp(b,t)-Vector2.UP*(-24*sin(PI*t)+t*10),1.5,g)
			sketch.draw_circle(a,4,g)
		"杀意感知":
			sketch.draw_circle(a,4,c)
			for radius in [12,21,30]: sketch.draw_arc(a,radius,-.72,.15,18,g,2)
			sketch.draw_rect(Rect2(65,24,18,24),c,false,2)
		"火力大师":
			for i in 5:
				var x:=9+i*14
				sketch.draw_rect(Rect2(x,26,8,21),g)
				sketch.draw_line(Vector2(x-1,47),Vector2(x+9,47),c,3)
