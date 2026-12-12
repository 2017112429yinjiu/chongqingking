extends Node3D

const Actor = preload("res://shop_actor.gd")
const Bot = preload("res://shop_bot.gd")
const BotMap = preload("res://bot_map.gd")
const SNAPSHOT_INTERVAL := 0.05
const PORT := 24735
const PUBLIC_SERVER_IP := "182.254.135.67"
const VERSION := "department_store_lan_29"
const Jobs=preload("res://occupations.gd")
const Rules=preload("res://round_rules.gd")
const Ink=preload("res://body_ink.gd")
const NearbyScore=preload("res://nearby_score.gd")
const MASTER_FRENZY := Rules.MASTER_FRENZY
const Catalog = preload("res://disguise_catalog.gd")
const HIDING := Rules.HIDING
const PICK_TIME := Rules.PICK_TIME
const SEARCH := Rules.SEARCH
const FRENZY := Rules.FRENZY
const SHUFFLE_AT := Rules.SHUFFLE_AT
const WHISTLE_BONUS := Rules.WHISTLE_BONUS
const PELLETS := 8
const REVEAL := 10.0
const LOBBY_MUSIC := preload("res://music/department_store_hunt.mp3")
const OPENING_MUSIC := preload("res://music/door_almost_open.mp3")
const SILENT_STEP := preload("res://music/silent_step.mp3")
const DASH_TRACKS := [preload("res://music/final_four_note_dash.mp3"), preload("res://music/final_four_note_dash_alt.mp3")]
const DASH_STARTS := [22.0, 80.0]
const VICTORY_WINK := preload("res://music/victory_wink.mp3")
const VICTORY_SHOP_MOTIF := preload("res://music/victory_shop_motif.mp3")

@onready var store = $Store
@onready var ui = $Interface
@onready var view = $View
@onready var music: AudioStreamPlayer = $RoundMusic
var dash_variant := -1
var early_started := false
var copies := {}
var stock_check := preload("res://stock_check.gd").new()
var article_sizes := {}
var hosted := false
var dedicated := false
const JOIN_WINDOW := 30.0
var lobby_wait := JOIN_WINDOW
var roster_dirty := false
var practice_only := false
var joining_public_server := false
var online := false
var room_port := PORT
var phase := "offline"
var remaining := 0.0
var serial := 0
var round_no := 0
var names := {}
var totals := {}
var actors := {}
var library := {}
var waiting := {}
var job := ""
var own_hunter := false
var own_form := ""
var sync_clock := 0.0
var shuffle_warned := false
var shuffled := false
var standings: Array = []
var board_clock := 0.0
var result_data := {}
var hint_text := ""
var hint_time := 0.0
var room_message := ""
var last_summary := {}
var ink_cache := {}
var last_sighting := {}
var bot_map: BotMap
var controllers := {}
var offers := {}
var own_cards := {}


func _ready() -> void:
	dedicated = "--serve" in OS.get_cmdline_user_args()
	store.set_process_unhandled_key_input(false)
	store.get_node("Walker").process_mode = Node.PROCESS_MODE_DISABLED
	store.get_node("Walker/BodyShape").disabled = true
	store.get_node("HUD").hide()
	for kind: String in Catalog.ITEMS:
		var sample := store.find_child("Disguise sample - "+kind,true,false) as MeshInstance3D
		assert(sample!=null,"Missing real article for "+kind)
		if sample:
			library[kind]=sample
			article_sizes[kind]=(Transform3D(sample.basis.orthonormalized(),Vector3.ZERO)*sample.mesh.get_aabb()).size
	view.attach(self)
	ui.pick_requested.connect(request_pick)
	ui.host_pressed.connect(create_room)
	ui.join_pressed.connect(join_room)
	ui.public_join_pressed.connect(join_room.bind(true))
	ui.start_pressed.connect(start_match)
	ui.add_bot_pressed.connect(add_bots)
	ui.remove_bot_pressed.connect(remove_bot)
	ui.leave_pressed.connect(func(): leave_room("已离开房间"))
	ui.solo_pressed.connect(func(): get_tree().change_scene_to_file("res://walk.tscn"))
	ui.practice_pressed.connect(start_practice)
	multiplayer.peer_disconnected.connect(peer_left)
	multiplayer.connected_to_server.connect(func(): register.rpc_id(1,ui.name_field.text,version_key()))
	multiplayer.connection_failed.connect(func(): leave_room("未连上上海服，请重试。使用代理时请让游戏地址 %s 走直连。" % PUBLIC_SERVER_IP if joining_public_server else "连接失败，请核对房主地址与端口"))
	multiplayer.server_disconnected.connect(func(): leave_room("与上海服的连接已断开，可以重新加入。" if joining_public_server else "房主已关闭房间"))
	if dedicated:
		view.process_mode=Node.PROCESS_MODE_DISABLED
		ui.hide()
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--server-port="):
				var value:=arg.trim_prefix("--server-port=")
				if not value.is_valid_int() or int(value)<1 or int(value)>65535:
					push_error("Invalid server port")
					get_tree().quit(2)
					return
				room_port=int(value)
		create_room()
	else:
		enter_phase("offline")
		refresh_menu()


func create_room(practice := false) -> void:
	if online: return
	var peer := ENetMultiplayerPeer.new()
	if practice: peer.set_bind_ip("127.0.0.1")
	if peer.create_server(0 if practice else room_port,16 if dedicated else 15)!=OK:
		if dedicated:
			push_error("Cannot listen on UDP %d" % room_port)
			get_tree().quit(1)
			return
		ui.status.text = "未能创建本机练习房" if practice else "开房失败，请检查端口 %d 是否被占用" % room_port
		return
	if dedicated: multiplayer.server_relay=false
	multiplayer.multiplayer_peer = peer
	practice_only=practice
	hosted = true
	online = true
	enter_phase("lobby")
	if dedicated:
		print("Department Store server ready on UDP %d, protocol %s" % [room_port, version_key()])
	else:
		names[1] = nickname(ui.name_field.text,1)
	refresh_menu()


func start_practice() -> void:
	if online: return
	create_room(true)
	if not hosted: return
	add_bots()
	start_match()


func join_room(public_server := false) -> void:
	if online: return
	var peer := ENetMultiplayerPeer.new()
	var address: String = PUBLIC_SERVER_IP if public_server else ui.address.text.strip_edges()
	var port := PORT if public_server else room_port
	if address.is_empty() or peer.create_client(address,port)!=OK:
		ui.status.text = "无法连接上海服，请检查网络后重试。" if public_server else "请输入有效的房主地址"
		return
	joining_public_server = public_server
	multiplayer.multiplayer_peer = peer
	online = true
	enter_phase("lobby")
	room_message = "正在连接上海服…" if joining_public_server else "正在连接房主…"
	refresh_menu()


func nickname(raw: String, id: int) -> String:
	var clean := raw.strip_escapes().strip_edges().left(16)
	return clean if not clean.is_empty() else "店员 %04d" % (id%10000)


func version_key() -> String:
	return VERSION+"/"+str(preload("res://map_id.json").data.sha256)


@rpc("any_peer","reliable")
func register(raw: String, version: String) -> void:
	if not hosted: return
	var id := multiplayer.get_remote_sender_id()
	if names.has(id): return
	if version!=version_key() or names.size()>=16:
		registration_denied.rpc_id(id,"地图或程序版本不同，请使用房主同一份试玩包" if version!=version_key() else "房间已满")
		return
	names[id] = nickname(raw,id)
	publish_roster()
	if phase!="lobby":
		send_setup(id)
		for a: Actor in actors.values():
			if not a.strokes.is_empty(): ink_update.rpc_id(id,serial,a.peer_id,a.strokes)
		if phase=="result": receive_result.rpc_id(id,serial,result_data,remaining)


@rpc("authority","reliable")
func registration_denied(message: String) -> void:
	leave_room(message)


func publish_roster() -> void:
	roster_update.rpc(names)
	refresh_menu()


func add_bots() -> void:
	if not hosted or phase!="lobby" or names.size()>=16: return
	for i in maxi(1,3-names.size()):
		var id := -1
		while names.has(id): id-=1
		names[id]="AI 店员 %02d" % -id
	publish_roster()


func remove_bot() -> void:
	if not hosted or phase!="lobby": return
	var id: int = names.keys().min()
	if id<0:
		names.erase(id)
		publish_roster()


@rpc("authority","reliable")
func roster_update(roster: Dictionary) -> void:
	names = roster
	room_message = ""
	refresh_menu()


func refresh_menu() -> void:
	if dedicated: return
	if phase not in ["offline","lobby"]: return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var message := room_message
	if hosted and not practice_only:
		var addresses := PackedStringArray()
		for ip in IP.get_local_addresses():
			if ip.contains(".") and not ip.begins_with("127.") and not ip.begins_with("169.254."):
				addresses.append(ip)
		message += "\n房主地址  %s    UDP %d" % [" / ".join(addresses) if not addresses.is_empty() else "127.0.0.1",room_port]
	if practice_only: message += "\n本机 AI 练习房"
	if online and not hosted:
		if not joining_public_server: message += "\n等待房主开始对局。"
		elif not names.is_empty(): message += "\n上海服已连接，等待自动开局。"
	if not online: message += "\n3–16 人　/　每场 %d 轮　/　每轮重抽身份" % Rules.ROUNDS
	ui.update_roster(names,multiplayer.get_unique_id() if online and not names.is_empty() else 0)
	var bots := names.keys().filter(func(id): return id<0).size()
	ui.show_lobby(online,hosted,names.size(),message.strip_edges(),bots)
	view.lobby_camera()


func clear_actors() -> void:
	for key in copies.keys(): erase_copy(key)
	offers.clear()
	own_cards={}
	controllers.clear()
	bot_map=null
	for actor in actors.values():
		$Players.remove_child(actor)
		actor.queue_free()
	actors.clear()


func leave_room(message: String) -> void:
	view.clear_reveal()
	hosted = false
	practice_only = false
	joining_public_server = false
	online = false
	var peer := multiplayer.multiplayer_peer
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	if peer: peer.close()
	names.clear()
	totals.clear()
	waiting.clear()
	clear_actors()
	enter_phase("offline")
	serial = 0
	room_message = message
	refresh_menu()


func peer_left(id: int) -> void:
	if not hosted or not names.has(id): return
	clear_player_copies(id)
	offers.erase(id)
	names.erase(id)
	waiting.erase(id)
	if actors.has(id):
		$Players.remove_child(actors[id])
		actors[id].queue_free()
		actors.erase(id)
	# ENet may deliver a batch of disconnect notifications during one poll.
	# Publish the final roster once, after the transport has retired those peers.
	if not roster_dirty:
		roster_dirty=true
		settle_departures.call_deferred()

func settle_departures() -> void:
	roster_dirty=false
	if not hosted: return
	if dedicated and not names.keys().any(func(peer_id): return peer_id>1):
		names.clear()
		totals.clear()
		return_lobby("")
		return
	publish_roster()
	if phase not in ["lobby","result"]:
		if actors.size()<3: lobby_all("人数不足，本轮作废")
		elif phase=="sync" and waiting.is_empty(): set_phase("hide",HIDING)
		else: check_victory()


func lobby_all(message: String) -> void:
	return_lobby.rpc(message)
	return_lobby(message)


@rpc("authority","reliable")
func return_lobby(message: String) -> void:
	view.clear_reveal()
	clear_actors()
	waiting.clear()
	if dedicated:
		lobby_wait=JOIN_WINDOW
		for id: int in names.keys():
			if id<0: names.erase(id)
		if not names.is_empty(): publish_roster()
	enter_phase("lobby")
	job = ""
	room_message = message
	refresh_menu()


func start_match() -> void:
	if not hosted or phase!="lobby" or names.size()<3: return
	round_no = 0
	dash_variant = -1
	totals.clear()
	begin_round()


func spawn_actor(id: int) -> Actor:
	var actor := Actor.new()
	actor.name = str(id)
	$Players.add_child(actor)
	actor.setup(id,library)
	actors[id] = actor
	return actor


func begin_round() -> void:
	clear_actors()
	early_started=false
	round_no += 1
	serial += 1
	store.layout.next_round()
	stock_check.bind(store.layout)
	if dedicated:
		# New arrivals replace AI between rounds, never partway through play.
		for peer_id: int in names.keys():
			if peer_id<0 and names.size()>3:
				names.erase(peer_id)
				totals.erase(peer_id)
		publish_roster()
	var ids := names.keys()
	ids.shuffle()
	var hunters := maxi(1,floori(ids.size()/4.0))
	var practice_job: String=""
	if not dedicated and round_no==1 and ui.practice_role.visible and ui.practice_role.selected!=0:
		var choice: int=ui.practice_role.selected
		if choice>=3: practice_job=ui.practice_role.get_item_metadata(choice)
		ids.erase(1)
		ids.insert(randi_range(0,hunters-1) if choice==1 or practice_job in Jobs.pool(true) else randi_range(hunters,ids.size()),1)
	for i in ids.size():
		var id: int = ids[i]
		var actor := spawn_actor(id)
		actor.hunter = i<hunters
		actor.job = Jobs.pool(actor.hunter).pick_random()
		if id==1 and not practice_job.is_empty(): actor.job=practice_job
		var cat:=actor.job=="躲猫猫专家"
		actor.hp = 100 if actor.hunter else (120 if cat else 60)
		actor.dress("hunter" if actor.hunter else ("cat" if cat else library.keys().pick_random()),Color("#55796b"))
		if not actor.hunter and not cat:
			# A private deck keeps redraws distinct without changing the layout or role RNG.
			var deck := library.keys()
			deck.erase(actor.form)
			var rng := RandomNumberGenerator.new()
			rng.seed=hash([store.layout.round_seed,id])
			store.layout.shuffle_with(deck,rng)
			var cards := [actor.form,deck.pop_back(),deck.pop_back()]
			# The AI confirms the uniformly drawn first card and starts finding a bay.
			if id>0: offers[id]={"cards":cards,"spent":[false,false,false],"deck":deck}
		if actor.hunter:
			actor.position = Vector3(-25.65-(i%2)*1.1,.025,8.28+(i/2)*.8)
		else:
			var n := i-hunters
			actor.position = Vector3(-21.6+(n%4)*1.12,.025,7.45+(n/4)*.8)
		actor.yaw = -PI/2
		if id<0: controllers[id]=Bot.new()
		totals[id] = totals.get(id,0.0)
	enter_phase("sync",15)
	shuffle_warned=false
	shuffled=false
	board_clock=0
	standings=[]
	for a: Actor in actors.values(): standings.append([a.peer_id,names[a.peer_id],0,int(totals[a.peer_id])])
	standings.sort_custom(func(a,b): return a[3]>b[3] if a[3]!=b[3] else a[0]<b[0])
	for seeker: Actor in actors.values():
		if seeker.job=="杀意感知": seeker.skill_left=Jobs.SENSE_CD
	result_data = {}
	ink_cache.clear()
	last_sighting = {}
	waiting.clear()
	for id: int in ids:
		if id>1: waiting[id]=true
	for id: int in ids:
		if id>0: send_setup(id)
	if waiting.is_empty(): set_phase("hide",HIDING)


func send_setup(id: int) -> void:
	var actor: Actor = actors.get(id)
	var data := {"serial":serial,"round":round_no,"layout":store.layout.manifest(),
		"phase":phase,"time":remaining,"dash_variant":dash_variant,"early":early_started,"job":actor.job if actor else "观战",
		"hunter":actor.hunter if actor else false,"form":actor.form if actor else "",
		"yaw":actor.yaw if actor else 0.0,"offer":public_offer(id)}
	if id==1: receive_setup(data)
	else:
		receive_setup.rpc_id(id,data)
		update_standings.rpc_id(id,serial,standings)
		for key: String in copies:
			var copy: Actor=copies[key]
			display_copy.rpc_id(id,serial,key,copy.form,copy.position,copy.facing)


@rpc("authority","reliable")
func receive_setup(data: Dictionary) -> void:
	ink_cache.clear()
	if not hosted:
		clear_actors()
		store.layout.apply_placements(data.layout.seed,data.layout.items)
		stock_check.bind(store.layout)
	serial = data.serial
	round_no = data.round
	dash_variant = data.dash_variant
	early_started=data.early
	job = data.job
	own_hunter = data.hunter
	enter_phase(data.phase,data.time)
	own_form = data.form
	own_cards=data.offer
	hint_text = ""
	if not hosted: standings=[]
	view.reset_round(data.yaw)
	if not hosted: loaded.rpc_id(1,serial)


func public_offer(id: int) -> Dictionary:
	if not offers.has(id): return {}
	return {"cards":offers[id].cards.duplicate(),"spent":offers[id].spent.duplicate()}


func request_pick(slot: int, redraw: bool) -> void:
	if own_cards.is_empty() or slot<0 or slot>=3: return
	var expected: String=own_cards.cards[slot]
	if hosted: accept_pick(1,serial,slot,expected,redraw)
	else: pick_card.rpc_id(1,serial,slot,expected,redraw)


@rpc("any_peer","reliable")
func pick_card(epoch: int,slot: int,expected: String,redraw: bool) -> void:
	if hosted: accept_pick(multiplayer.get_remote_sender_id(),epoch,slot,expected,redraw)


func accept_pick(id: int,epoch: int,slot: int,expected: String,redraw: bool) -> void:
	if phase!="hide" or epoch!=serial or not offers.has(id) or slot<0 or slot>=3: return
	if remaining<=HIDING-PICK_TIME or offers[id].cards[slot]!=expected: return
	if redraw:
		var offer: Dictionary=offers[id]
		if offer.spent[slot]: return
		offer.spent[slot]=true
		offer.cards[slot]=offer.deck.pop_back()
		send_offer(id)
	else: finish_pick(id,slot)


func finish_pick(id: int,slot: int) -> void:
	var a: Actor=actors[id]
	a.dress(offers[id].cards[slot],a.tint)
	offers.erase(id)
	send_offer(id)


func send_offer(id: int) -> void:
	if id==1: update_offer(serial,public_offer(id),actors[id].form)
	else: update_offer.rpc_id(id,serial,public_offer(id),actors[id].form)


@rpc("authority","reliable")
func update_offer(epoch: int,offer: Dictionary,form: String) -> void:
	if epoch==serial:
		own_cards=offer
		own_form=form


@rpc("any_peer","reliable")
func loaded(epoch: int) -> void:
	if not hosted or epoch!=serial or phase!="sync": return
	waiting.erase(multiplayer.get_remote_sender_id())
	if waiting.is_empty(): set_phase("hide",HIDING)


func set_phase(stage: String, seconds: float) -> void:
	if stage=="frenzy" and phase!="frenzy":
		if not early_started: draw_dash()
		for a: Actor in actors.values():
			if a.hunter and not (early_started and a.job=="火力大师"): a.cooldown *= .5
	change_phase.rpc(serial,stage,seconds,dash_variant)
	change_phase(serial,stage,seconds,dash_variant)


@rpc("authority","reliable")
func change_phase(epoch: int, stage: String, seconds: float, variant: int) -> void:
	if epoch!=serial: return
	dash_variant = variant
	enter_phase(stage,seconds)
	if phase=="seek": flash("值班室开门，开始搜捕")
	if phase=="frenzy" and not (early_started and job=="火力大师"): view.feedback.finale()


func draw_dash() -> void:
	dash_variant=randi_range(0,1) if dash_variant<0 else 1-dash_variant


func in_frenzy(role: String) -> bool:
	return phase=="frenzy" or (phase=="seek" and early_started and role=="火力大师")


@rpc("authority","reliable")
func start_early_dash(epoch: int, variant: int, seconds: float) -> void:
	if epoch!=serial or phase!="seek": return
	early_started=true
	dash_variant=variant
	if job=="火力大师":
		enter_phase("seek",seconds)
		view.feedback.finale()


func enter_phase(stage: String, seconds := 0.0, victory_track: AudioStreamMP3 = null) -> void:
	phase = stage
	remaining = seconds
	if dedicated: return
	var track: AudioStreamMP3
	var offset := 0.0
	var gain := -10.0
	match stage:
		"offline","lobby":
			track = LOBBY_MUSIC
			gain = -14.0
		"hide":
			track = OPENING_MUSIC
			offset = maxf(0,HIDING-seconds)
			gain = -14.0
		"seek":
			if in_frenzy(job):
				track=DASH_TRACKS[dash_variant]
				offset=DASH_STARTS[dash_variant]+maxf(0,MASTER_FRENZY-seconds)
			else:
				track = SILENT_STEP
				offset = fposmod(maxf(0,SEARCH+FRENZY-seconds),track.get_length())
				gain = -14.0
		"frenzy":
			track = DASH_TRACKS[dash_variant]
			var duration:=MASTER_FRENZY if early_started and job=="火力大师" else FRENZY
			offset = DASH_STARTS[dash_variant]+maxf(0,duration-seconds)
		"result":
			offset = maxf(0,REVEAL-seconds)
			if victory_track and offset<victory_track.get_length(): track = victory_track
	# Preserve the playhead between the title and lobby and on repeated phase updates.
	if music.stream==track: return
	music.stop()
	music.stream = track
	if track:
		music.volume_db = gain
		music.play(offset)


func _physics_process(delta: float) -> void:
	if dedicated and hosted and phase=="lobby" and not names.is_empty():
		lobby_wait-=delta
		if names.size()>=3: lobby_wait=minf(lobby_wait,5.0)
		if lobby_wait<=0:
			if names.size()<3: add_bots()
			start_match()
	if phase in ["lobby","offline"]: return
	if not hosted: return
	if phase=="result":
		remaining -= delta
		if remaining<=0:
			if round_no>=Rules.ROUNDS or names.size()<3: lobby_all("本场结束。可再次开局。")
			else: begin_round()
		return
	if phase=="sync":
		remaining -= delta
		if remaining<=0: lobby_all("场景同步超时，本轮作废")
		return
	remaining = maxf(0,remaining-delta)
	if phase=="seek" and not shuffle_warned and remaining<=SHUFFLE_AT+Rules.SHUFFLE_WARNING:
		shuffle_warned=true
		broadcast_note("错柜倒计时　%d 秒后普通货品重新变身" % Rules.SHUFFLE_WARNING)
	if phase=="seek" and not shuffled and remaining<=SHUFFLE_AT:
		shuffled=true
		broadcast_note("错柜时刻　重新找一个合适的货位！")
		for a: Actor in actors.values():
			if a.hunter or a.hp<=0 or a.form=="cat": continue
			if a.form=="mini":
				change_pose(a)
			elif change_article(a,true):
				a.locked=false
				note(a.peer_id,"错柜换装　"+str(Catalog.ITEMS[a.form].title))
				if controllers.has(a.peer_id):
					var bot: Bot=controllers[a.peer_id]
					if bot_map and not bot.bay.is_empty(): bot_map.reserved.erase(bot.bay.point)
					bot.bay={}
					bot.reset_route()
	if phase=="seek" and not early_started and remaining<=MASTER_FRENZY+.0001:
		var masters:=actors.values().filter(func(a): return a.job=="火力大师" and a.hp>0)
		if not masters.is_empty():
			draw_dash()
			for master: Actor in masters: master.cooldown*=.5
			start_early_dash.rpc(serial,dash_variant,remaining)
			start_early_dash(serial,dash_variant,remaining)
	if phase=="hide" and remaining<=HIDING-PICK_TIME:
		for id: int in offers.keys(): finish_pick(id,0)
	if phase=="hide" and remaining<=.0001:
		set_phase("seek",SEARCH+FRENZY)
	elif phase=="seek" and remaining<=FRENZY+.0001:
		set_phase("frenzy",minf(FRENZY,remaining))
		var living := actors.values().filter(func(a): return not a.hunter and a.hp>0)
		if not living.is_empty():
			var storey := clampi(floori((living.pick_random().position.y+.2)/4.2),0,2)
			broadcast_note("火力全开！一名躲藏者在%s" % ["一楼","二楼","三楼"][storey])
	elif phase=="frenzy" and remaining<=.0001:
		finish_round(false,"时间到")
		return
	for actor: Actor in actors.values():
		if actor.hp<=0: continue
		if controllers.has(actor.peer_id):
			if not bot_map:
				bot_map=BotMap.new()
				bot_map.build(get_world_3d().direct_space_state,store.layout)
			controllers[actor.peer_id].tick(self,actor,bot_map,delta)
			if phase=="result": return
		actor.simulate(delta,(phase!="hide" or not actor.hunter) and not offers.has(actor.peer_id))
		if actor.cat:
			actor.cat.set_attention(cat_clock(),actor.peer_id,actor.facing,actor.yaw,actor.pitch,delta)
		if actor.hunter and actor.is_on_floor() and phase in ["seek","frenzy"]:
			actor.stride_distance += Vector2(actor.step_motion.x,actor.step_motion.z).length()
			if actor.stride_distance>=1.60:
				actor.stride_distance -= 1.60
				actor.left_foot = not actor.left_foot
				play_hunter_sound(actor,1 if actor.left_foot else 2)
				for id: int in controllers:
					controllers[id].hear_footstep(self,actors[id],actor.position)
		if phase in ["seek","frenzy"] and not actor.hunter: actor.survival += delta
		if actor.audit_left>0: tick_audit(actor,delta)
		if actor.hunter:
			if in_frenzy(actor.job): actor.reload_left=0
			elif actor.reload_left>0:
				actor.reload_left=maxf(0,actor.reload_left-delta)
				if actor.reload_left==0: actor.reload_magazine()
			actor.gun_out=actor.ammo+actor.reserve>0 or in_frenzy(actor.job)
			if phase in ["seek","frenzy"] and actor.job=="杀意感知" and actor.skill_left<=0:
				sense(actor)
				actor.skill_left=Jobs.SENSE_CD
			if in_frenzy(actor.job) and actor.held: shoot(actor)
		if phase=="result": return
	# All positions must describe the same physics tick at the range boundary.
	if phase in ["seek","frenzy"]:
		var space:=get_world_3d().direct_space_state
		for actor: Actor in actors.values(): NearbyScore.record(actor,actors,space)
	board_clock-=delta
	if board_clock<=0:
		board_clock=.25
		publish_standings()
	sync_clock += delta
	if sync_clock>=SNAPSHOT_INTERVAL:
		sync_clock = 0
		for id: int in names:
			if id>1:
				var frame := []
				var recipient: Actor = actors.get(id)
				for a: Actor in actors.values():
					if phase=="hide" and (not recipient or recipient.hunter) and not a.hunter: continue
					frame.append(a.snapshot())
				receive_frame.rpc_id(id,serial,phase,remaining,frame,recipient.used if recipient else false,recipient.copy_count if recipient else 0)


func cat_clock() -> float:
	return HIDING-remaining if phase=="hide" else HIDING+SEARCH+FRENZY-remaining


@rpc("authority","call_remote","unreliable_ordered",1)
func receive_frame(epoch: int, stage: String, seconds: float, frame: Array,skill_used: bool,copy_count:=0) -> void:
	if epoch!=serial or stage!=phase: return
	remaining = seconds
	var present := {}
	for data: Array in frame:
		if data.size()!=Actor.Field.COUNT: return
		var id: int=data[Actor.Field.ID]
		present[id]=true
		var fresh:=not actors.has(id)
		var a: Actor=spawn_actor(id) if fresh else actors[id]
		var entering_mini: bool=a.form!="mini" and data[Actor.Field.FORM]=="mini"
		a.apply_snapshot(data,fresh,cat_clock(),SNAPSHOT_INTERVAL)
		if entering_mini and ink_cache.has(id): a.set_strokes(ink_cache[id])
		if id==multiplayer.get_unique_id():
			a.used=skill_used
			a.copy_count=copy_count
			a.job=job
	for id in actors.keys():
		if not present.has(id):
			actors[id].queue_free()
			actors.erase(id)


func submit_move(direction: Vector2,yaw: float,pitch: float,held: bool,sprint := false) -> void:
	if hosted: accept_move(1,serial,direction,yaw,pitch,held,sprint)
	else: movement.rpc_id(1,serial,direction,yaw,pitch,held,sprint)


@rpc("any_peer","call_remote","unreliable_ordered",2)
func movement(epoch: int,direction: Vector2,yaw: float,pitch: float,held: bool,sprint: bool) -> void:
	if hosted: accept_move(multiplayer.get_remote_sender_id(),epoch,direction,yaw,pitch,held,sprint)


func accept_move(id: int,epoch: int,direction: Vector2,yaw: float,pitch: float,held: bool,sprint := false) -> void:
	if offers.has(id): return
	if epoch!=serial or not actors.has(id) or not direction.is_finite() or not is_finite(yaw) or not is_finite(pitch): return
	var a: Actor = actors[id]
	if a.hp<=0: return
	a.move_input = direction.limit_length(1)
	a.yaw = wrapf(yaw,-PI,PI)
	a.pitch = clampf(pitch,-1.45,1.45)
	a.held = held
	a.sprinting = sprint
	a.last_input = 0


func action(verb: String, yaw: float, pitch: float, color := Color.WHITE) -> void:
	if hosted: accept_action(1,serial,verb,yaw,pitch,color)
	else: intent.rpc_id(1,serial,verb,yaw,pitch,color)


@rpc("any_peer","reliable")
func intent(epoch: int,verb: String,yaw: float,pitch: float,color: Color) -> void:
	if hosted: accept_action(multiplayer.get_remote_sender_id(),epoch,verb,yaw,pitch,color)


func accept_action(id: int,epoch: int,verb: String,yaw: float,pitch: float,color := Color.WHITE) -> void:
	if offers.has(id): return
	if epoch!=serial or phase not in ["hide","seek","frenzy"] or not actors.has(id): return
	var a: Actor = actors[id]
	if a.hp<=0 or (a.hunter and phase=="hide") or not is_finite(yaw) or not is_finite(pitch): return
	a.yaw = wrapf(yaw,-PI,PI)
	a.pitch = clampf(pitch,-1.45,1.45)
	match verb:
		"shot": shoot(a)
		"reload": begin_reload(a)
		"pose","pose_stand","pose_curl","pose_prone":
			if a.may_paint(a.job):
				change_pose(a,["pose_stand","pose_curl","pose_prone"].find(verb))
		"jump": a.jump = true
		"whistle":
			if a.hunter or phase=="hide": return
			if remaining<=a.whistle_score_at_remaining:
				a.whistle_points+=WHISTLE_BONUS
				a.whistle_score_at_remaining=remaining-Rules.WHISTLE_SCORE_INTERVAL
				note(id,"口哨嘲讽  +%d"%WHISTLE_BONUS)
			var at:=a.position+Vector3.UP*a.extent.y*.8
			action_sound.rpc(serial,id,at,3)
			action_sound(serial,id,at,3)
			for bot_id: int in controllers:
				var bot: Actor=actors[bot_id]
				if bot.hunter and bot.hp>0 and bot.position.distance_to(at)<28:
					controllers[bot_id].heard_whistle(bot,at)
		"paint_turn_left","paint_turn_right":
			if a.may_paint(a.job):
				var previous:=a.rotation.y
				a.rotation.y+=PI/12 if verb=="paint_turn_left" else -PI/12
				if pose_clear(a): a.facing=a.rotation.y
				else: a.rotation.y=previous
		"turn":
			if not a.hunter and not a.locked: a.facing += PI/12
		"settle","settle_to_paint":
			if a.hunter or (verb=="settle_to_paint" and not a.is_mini_painter(a.job)): return
			if a.locked:
				if verb=="settle": a.locked=false
			elif not a.is_on_floor() or place_clear(a):
				a.locked=true
			elif verb=="settle_to_paint":
				if id==1: paint_anchor_rejected(serial)
				else: paint_anchor_rejected.rpc_id(id,serial)
			else: note(id,"这里不能落稳，再挪一点")
		"skill": use_skill(a)
		"release_skill": a.audit_left=0
		"wipe":
			if a.may_paint(a.job): publish_ink(a,[])
		"undo":
			if a.may_paint(a.job) and not a.strokes.is_empty():
				publish_ink(a,a.strokes.slice(0,a.strokes.size()-1))
		"tint":
			if a.may_paint(a.job) and is_finite(color.r) and is_finite(color.g) and is_finite(color.b):
				a.dress("mini",Color(clampf(color.r,0,1),clampf(color.g,0,1),clampf(color.b,0,1)))


@rpc("authority","reliable")
func paint_anchor_rejected(epoch: int) -> void:
	if epoch==serial and view.paint_requested:
		view.paint_requested=false
		flash("这里不能落稳，挪一点再按 P")

func paint(points: PackedVector2Array,color: Color,radius:=Ink.DEFAULT_RADIUS,section:="",finish:=Ink.DEFAULT_FINISH) -> void:
	if hosted: append_stroke(1,serial,points,color,radius,section,finish)
	else: draw_stroke.rpc_id(1,serial,points,color,radius,section,finish)


@rpc("any_peer","reliable")
func draw_stroke(epoch: int,points: PackedVector2Array,color: Color,radius:=Ink.DEFAULT_RADIUS,section:="",finish:=Ink.DEFAULT_FINISH) -> void:
	if hosted: append_stroke(multiplayer.get_remote_sender_id(),epoch,points,color,radius,section,finish)


func append_stroke(id: int,epoch: int,points: PackedVector2Array,color: Color,radius:=Ink.DEFAULT_RADIUS,section:="",finish:=Ink.DEFAULT_FINISH) -> void:
	var a: Actor = actors.get(id)
	if not a or epoch!=serial or phase not in ["hide","seek","frenzy"] or not a.may_paint(a.job): return
	if points.is_empty() or points.size()>Ink.MAX_POINTS or a.strokes.size()>=Ink.LIMIT: return
	if radius!=Ink.DEFAULT_RADIUS and radius not in Ink.BRUSHES: return
	if section!="" and not a.figure.paint_surfaces.has(section): return
	for p in points:
		if not p.is_finite() or p!=p.clamp(Vector2.ZERO,Vector2.ONE): return
	if not valid_paint(color,finish) or color.a<=0: return
	var lines := a.strokes.duplicate()
	lines.append([color,points,radius,section,finish])
	publish_ink(a,lines)


static func valid_paint(color: Color,finish: Vector3) -> bool:
	return color==color.clamp(Color(0,0,0,0),Color.WHITE) and finish.is_finite() and finish==finish.clamp(Vector3.ZERO,Vector3.ONE)

func fill_body(color: Color,finish: Vector3) -> void:
	if hosted: accept_fill(1,serial,color,finish)
	else: request_fill.rpc_id(1,serial,color,finish)

@rpc("any_peer","reliable")
func request_fill(epoch: int,color: Color,finish: Vector3) -> void:
	if hosted: accept_fill(multiplayer.get_remote_sender_id(),epoch,color,finish)

func accept_fill(id: int,epoch: int,color: Color,finish: Vector3) -> void:
	var a: Actor=actors.get(id)
	if epoch!=serial or phase not in ["hide","seek","frenzy"] or not a or not a.may_paint(a.job): return
	if not valid_paint(color,finish): return
	a.base_finish=a.base_finish.lerp(finish,color.a)
	a.tint=a.tint.blend(color)
	a.figure.paint(a.tint,a.strokes,a.base_finish)

func publish_ink(a: Actor,lines: Array) -> void:
	a.set_strokes(lines)
	ink_update.rpc(serial,a.peer_id,lines)
	ink_cache[a.peer_id]=lines


@rpc("authority","reliable")
func ink_update(epoch: int,id: int,lines: Array) -> void:
	if epoch!=serial: return
	ink_cache[id]=lines
	if actors.has(id): actors[id].set_strokes(lines)


func place_clear(a: Actor) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = a.collider.shape
	query.transform = a.collider.global_transform
	query.transform.origin += Vector3.UP*.009
	query.collision_mask = 7
	query.exclude = [a.get_rid()]
	var space := get_world_3d().direct_space_state
	if not space.intersect_shape(query,1).is_empty(): return false
	var target := a.position+Vector3.UP*a.extent.y*.52
	for i in 8:
		var offset := Vector3.FORWARD.rotated(Vector3.UP,i*TAU/8)*1.9
		var probe := a.position+offset+Vector3.UP*.25
		var floor_hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(probe,probe-Vector3.UP*2.4,1))
		if floor_hit.is_empty() or floor_hit.normal.y<.65: continue
		var eye_at: Vector3 = floor_hit.position+Vector3.UP*1.63
		if absf(eye_at.x)>31.7 or absf(eye_at.z)>11.7: continue
		if space.intersect_ray(PhysicsRayQueryParameters3D.create(eye_at,target,1)).is_empty(): return true
	return false


func use_skill(a: Actor) -> void:
	if a.hunter and a.skill_left>0: return
	if not a.hunter and a.used: return
	match a.job:
		"火力大师":
			if a.reserve>0 and a.ammo<Actor.MAGAZINE and not in_frenzy(a.job):
				a.reload_magazine()
				a.skill_left=Jobs.QUICK_LOAD_CD
				note(a.peer_id,"快速换弹完成")
			return
		"验货员":
			if a.audit_left>0: return
			var batch:=stock_check.examine(self,a,a.yaw,a.pitch)
			if batch.is_empty():
				note(a.peer_id,"对准 6 米内同柜的 2–4 件同款货")
			else:
				a.audit_left=Jobs.AUDIT_HOLD
				a.audit_keys=batch["keys"]
				note(a.peer_id,"抽检中　请稳住准星")
			return
		"躲猫猫专家","杀意感知": return
		"复制专家":
			if not a.is_on_floor() or not place_clear(a):
				note(a.peer_id,"请站在能落稳的空位上")
				return
			a.copy_count+=1
			a.used=a.copy_count>=2
			a.locked=false
			var key:="%d_%d"%[a.peer_id,a.copy_count]
			display_copy.rpc(serial,key,a.form,a.position,a.facing)
			display_copy(serial,key,a.form,a.position,a.facing)
			note(a.peer_id,"已留下复制体　剩余 %d 次"%(2-a.copy_count))
			return
		"模型专家":
			if change_article(a):
				a.locked=false
				a.used=true
				note(a.peer_id,"随机变形　"+str(Catalog.ITEMS[a.form].title))
				return
			note(a.peer_id,"空间不足，换装次数保留")
			return
	if a.job=="伪装师":
		a.dress("mini",Actor.Figure.IVORY)
		a.used = true
		note(a.peer_id,"已变成五分之一小人，按 P 原地定身并画身体")
	elif a.job=="逃生专家":
		var viable := []
		for spot: Vector3 in store.landing_spots:
			var safe := true
			for seeker: Actor in actors.values():
				if seeker.hunter and seeker.hp>0 and seeker.position.distance_to(spot)<=50: safe=false
			if safe: viable.append(spot)
		if viable.is_empty(): note(a.peer_id,"50 米外暂无安全落点，次数保留")
		else:
			a.position = viable.pick_random()
			a.velocity = Vector3.ZERO
			a.locked = false
			a.used = true
			note(a.peer_id,"已传送到安全货区")


func tick_audit(a: Actor, delta: float) -> void:
	var batch:=stock_check.examine(self,a,a.yaw,a.pitch)
	if batch.is_empty() or batch["keys"]!=a.audit_keys:
		a.audit_left=0
		note(a.peer_id,"货组已离开准星，抽检次数保留")
		return
	a.audit_left=maxf(0,a.audit_left-delta)
	if a.audit_left==0:
		a.skill_left=Jobs.AUDIT_CD
		note(a.peer_id,"抽检完成　"+("有货对不上" if batch.suspect else "全是真货"))
		if controllers.has(a.peer_id) and batch.suspect:
			controllers[a.peer_id].audited_stock=batch.points


@rpc("authority","reliable")
func display_copy(epoch: int,key: String,kind: String,at: Vector3,angle: float) -> void:
	if epoch!=serial or copies.has(key): return
	var copy:=Actor.new()
	copy.name="Copy_"+key
	$Players.add_child(copy)
	copy.setup(int(key.get_slice("_",0)),library)
	copy.dress(kind,Color.WHITE)
	copy.position=at
	copy.facing=angle
	copy.rotation.y=angle
	copy.collision_layer=4
	copy.collision_mask=0
	copy.locked=true
	copies[key]=copy


func erase_copy(key: String) -> void:
	var copy: Actor=copies.get(key)
	if not copy: return
	copies.erase(key)
	copy.collision_layer=0
	$Players.remove_child(copy)
	copy.queue_free()


@rpc("authority","reliable")
func remove_copy(epoch: int,key: String) -> void:
	if epoch==serial: erase_copy(key)


func clear_player_copies(id: int) -> void:
	for key: String in copies.keys():
		if copies[key].peer_id==id:
			remove_copy.rpc(serial,key)
			erase_copy(key)


func sense(seeker: Actor) -> void:
	var nearest: Actor
	for a: Actor in actors.values():
		if not a.hunter and a.hp>0 and (not nearest or a.position.distance_squared_to(seeker.position)<nearest.position.distance_squared_to(seeker.position)):
			nearest = a
	if not nearest: return
	var local := (nearest.position-seeker.position).rotated(Vector3.UP,-seeker.yaw)
	var side := "附近"
	if Vector2(local.x,local.z).length()>.6:
		side = ("右方" if local.x>0 else "左方") if absf(local.x)>absf(local.z) else ("前方" if local.z<0 else "后方")
		if controllers.has(seeker.peer_id):
			var direction: Vector3={"右方":Vector3.RIGHT,"左方":Vector3.LEFT,"前方":Vector3.FORWARD,"后方":Vector3.BACK}[side]
			controllers[seeker.peer_id].sense_direction=direction.rotated(Vector3.UP,seeker.yaw)
	hunter_feedback(seeker.peer_id,"sense",side)


func hunter_feedback(id: int, kind: String, message: String) -> void:
	if id==1: show_feedback(serial,kind,message)
	elif id>1: show_feedback.rpc_id(id,serial,kind,message)


@rpc("authority","reliable")
func show_feedback(epoch: int, kind: String, message: String) -> void:
	if epoch!=serial or not own_hunter: return
	if kind=="sense": view.feedback.sense(message)
	elif kind in ["hit","resist"]:
		if hint_text.begins_with("空击"): hint_time=0
		view.feedback.confirm(message)
		view.hit_chime.stream=preload("res://sfx/resist.ogg") if kind=="resist" else preload("res://sfx/hit.ogg")
		view.hit_chime.play()


func play_hunter_sound(a: Actor, cue: int) -> void:
	var at := a.position+Vector3.UP*(1.42 if cue==0 else .18)
	if cue==0:
		shot_sound.rpc(serial,a.peer_id,at)
	else:
		hunter_sound.rpc(serial,a.peer_id,at,cue)
	hunter_sound(serial,a.peer_id,at,cue)


@rpc("authority","reliable")
func shot_sound(epoch: int, id: int, at: Vector3) -> void:
	hunter_sound(epoch,id,at,0)


@rpc("authority","call_remote","unreliable",3)
func hunter_sound(epoch: int, id: int, at: Vector3, cue: int) -> void:
	if not dedicated and epoch==serial and phase in ["seek","frenzy","result"]:
		view.sound(at,cue,id==multiplayer.get_unique_id())
		var shooter: Actor=actors.get(id)
		if shooter and shooter.figure and cue in [0,4]: shooter.figure.kick=1.0


@rpc("authority","reliable")
func action_sound(epoch: int,id: int,at: Vector3,cue: int) -> void:
	hunter_sound(epoch,id,at,cue)


func pellet_damage(victim: Actor, at: Vector3) -> int:
	var local:=victim.to_local(at)
	var height:=local.y/victim.extent.y
	if victim.form=="cat":
		if -local.z>victim.extent.z*.23 and height>.53: return 12
	elif height>=.75: return 12
	return 5 if height<.30 else 8


func shoot(a: Actor) -> void:
	if not a.hunter or a.hp<=0 or a.cooldown>.0001 or phase not in ["seek","frenzy"]: return
	var full:=in_frenzy(a.job)
	if not full and a.reload_left>0: return
	if not full and a.ammo==0 and a.reserve>0:
		begin_reload(a)
		return
	var melee:=a.ammo+a.reserve==0 and not full
	var origin:=a.position+Vector3.UP*1.63
	var aim:=Basis(Vector3.UP,a.yaw)*Basis(Vector3.RIGHT,a.pitch)
	var direction:=aim*Vector3.FORWARD
	var hits: Dictionary={}
	var duplicates: Dictionary={}
	if melee:
		a.cooldown=.55
		action_sound.rpc(serial,a.peer_id,origin,4)
		action_sound(serial,a.peer_id,origin,4)
	else:
		if not full: a.ammo-=1
		a.cooldown=(.5 if full else 1.0)*(.5 if a.job=="火力大师" else 1.0)
		play_hunter_sound(a,0)
	a.gun_out=full or a.ammo+a.reserve>0
	if not full and a.ammo==0 and a.reserve>0: begin_reload(a)
	var space:=get_world_3d().direct_space_state
	var twist:=randf()*TAU
	for pellet in (1 if melee else PELLETS):
		var ray:=direction
		if pellet>0:
			var angle:=twist+TAU*(pellet-1)/(PELLETS-1)
			ray=aim*Vector3(.047*cos(angle),.047*sin(angle),-1).normalized()
		var query:=PhysicsRayQueryParameters3D.create(origin,origin+ray*(2.05 if melee else 15.0),7,[a.get_rid()])
		var hit:=space.intersect_ray(query)
		if hit.is_empty(): continue
		var victim:=hit.collider as Actor
		if victim and victim.collision_layer==4:
			var owner_actor: Actor=actors.get(victim.peer_id)
			query.collision_mask=3
			var behind:=space.intersect_ray(query)
			if owner_actor and owner_actor.form==victim.form and behind.get("collider")==owner_actor and hit.position.distance_to(behind.position)<.005:
				victim=owner_actor
			else:
				duplicates[copies.find_key(victim)]=true
				continue
		if victim and not victim.hunter and victim.hp>0:
			var tally: Vector2i=hits.get(victim,Vector2i.ZERO)
			hits[victim]=tally+Vector2i(1,20 if melee else pellet_damage(victim,hit.position))
		elif pellet==0 and not victim and not melee:
			tag_at.rpc(serial,hit.position,hit.normal)
			tag_at(serial,hit.position,hit.normal)
	for key: String in duplicates:
		remove_copy.rpc(serial,key)
		erase_copy(key)
	var messages:=PackedStringArray()
	var captured:=false
	for victim: Actor in hits:
		var tally: Vector2i=hits[victim]
		var hp_before:=victim.hp
		# Keep the cat's extra life: one shell cannot cross both health bands.
		victim.hp=maxi(60 if victim.form=="cat" and hp_before>60 else 0,hp_before-tally.y)
		var detail:="拳击" if melee else "%d 丸"%tally.x
		messages.append("%s　%s %s  −%d"%["抓获" if victim.hp==0 else "命中",names.get(victim.peer_id,"躲藏者"),detail,hp_before-victim.hp])
		if victim.hp>0:
			note(victim.peer_id,"受击  −%d　剩余 %d"%[hp_before-victim.hp,victim.hp])
			continue
		last_sighting=reveal_data(victim,origin,direction,true)
		a.points+=30
		a.captures+=1
		captured=true
		note(victim.peer_id,"你已被抓获，本轮进入观战")
		eliminate(victim)
	if not messages.is_empty():
		hunter_feedback(a.peer_id,"hit" if captured else "resist","　/　".join(messages))
	elif not duplicates.is_empty(): note(a.peer_id,"击碎了复制体")
	if not melee and not a.gun_out: note(a.peer_id,"弹药用尽　左键出拳")
	check_victory()


func eliminate(a: Actor) -> void:
	a.audit_left=0
	clear_player_copies(a.peer_id)
	a.visible = false
	a.collision_layer = 0


func check_victory() -> void:
	if phase not in ["seek","frenzy","hide"]: return
	var has_hunter := false
	var has_hider := false
	for a: Actor in actors.values():
		if a.hp>0:
			if a.hunter: has_hunter=true
			else: has_hider=true
	if not has_hider: finish_round(true,"全部藏方已被抓获")
	elif not has_hunter: finish_round(false,"抓捕者全部出局")


func finish_round(hunter_win: bool,reason: String) -> void:
	var lines := []
	for a: Actor in actors.values():
		var performance := performance_points(a)
		if not a.hunter and a.hp>0 and reason=="抓捕者全部出局": performance=60
		performance = clampf(performance,0,60)
		var bonus := 40 if a.hunter==hunter_win else 0
		var earned:=performance+bonus+a.whistle_points+a.close_points
		totals[a.peer_id] += earned
		lines.append({"id":a.peer_id,"name":names[a.peer_id],"hunter":a.hunter,"job":a.job,"hp":a.hp,
			"performance":performance,"nearby":a.close_points,"bonus":bonus,"whistle":a.whistle_points,"points":earned,"total":totals[a.peer_id]})
	lines.sort_custom(func(a,b): return a.total>b.total if a.total!=b.total else a.id<b.id)
	if last_sighting.is_empty():
		for a: Actor in actors.values():
			if not a.hunter:
				last_sighting = reveal_data(a,a.position+Vector3(1.4,1.63,1.6),Vector3.ZERO,false)
				break
	result_data = {"round":round_no,"hunter_win":hunter_win,"reason":reason,"lines":lines,"reveal":last_sighting}
	receive_result.rpc(serial,result_data)
	receive_result(serial,result_data)


func reveal_data(a: Actor,eye_position: Vector3,direction: Vector3,observed: bool) -> Dictionary:
	return {"id":a.peer_id,"position":a.position,"facing":a.rotation.y,"form":a.form,"tint":a.tint,
		"finish":a.base_finish,"pose":a.pose,"strokes":a.strokes.duplicate(true),"eye":eye_position,"direction":direction,"observed":observed}


@rpc("authority","reliable")
func receive_result(epoch: int,data: Dictionary, seconds := REVEAL) -> void:
	if epoch!=serial: return
	for key in copies.keys(): erase_copy(key)
	enter_phase("result",seconds,VICTORY_SHOP_MOTIF if data.hunter_win else VICTORY_WINK)
	result_data = data
	last_summary = data.duplicate(true)
	if dedicated: return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	ui.show_result(data,multiplayer.get_unique_id())
	view.show_reveal(data.reveal)


@rpc("authority","reliable")
func tag_at(epoch: int,at: Vector3,normal: Vector3) -> void:
	if not dedicated and epoch==serial: view.price_tag(at,normal)


func note(id: int,message: String) -> void:
	if id==1: flash(message)
	elif id>1: flash.rpc_id(id,message)


func broadcast_note(message: String) -> void:
	flash.rpc(message)
	flash(message)


@rpc("authority","reliable")
func flash(message: String) -> void:
	hint_text = message
	hint_time = 2.2

func begin_reload(a: Actor) -> void:
	if a.hunter and not in_frenzy(a.job) and a.reload_left<=0 and a.reserve>0 and a.ammo<Actor.MAGAZINE:
		a.reload_left=Actor.RELOAD_TIME

func change_article(a: Actor, mandatory:=false) -> bool:
	var kinds:=library.keys()
	kinds.erase(a.form)
	kinds.shuffle()
	var offsets: Array[Vector3]=[Vector3.ZERO]
	if mandatory:
		for distance: float in [.4,.9,1.6]:
			for i in 8: offsets.append(Vector3.FORWARD.rotated(Vector3.UP,TAU*i/8)*distance)
	var box:=BoxShape3D.new()
	var query:=PhysicsShapeQueryParameters3D.new()
	query.shape=box
	query.collision_mask=7
	query.exclude=[a.get_rid()]
	var space:=get_world_3d().direct_space_state
	for offset in offsets:
		if offset!=Vector3.ZERO and a.test_move(a.global_transform,offset): continue
		for kind: String in kinds:
			box.size=article_sizes[kind]
			query.transform=Transform3D(a.basis,a.position+offset+Vector3.UP*(box.size.y*.5+.003))
			if not space.intersect_shape(query,1).is_empty(): continue
			a.position+=offset
			a.dress(kind,a.tint)
			return true
	if mandatory:
		# A shelf barely tall enough for the smallest form can contain no second article.
		for at: Vector3 in store.landing_spots:
			for kind: String in kinds:
				box.size=article_sizes[kind]
				query.transform=Transform3D(a.basis,at+Vector3.UP*(box.size.y*.5+.003))
				if space.intersect_shape(query,1).is_empty():
					a.position=at
					a.dress(kind,a.tint)
					return true
	return false

func change_pose(a: Actor, requested: int=-1) -> void:
	var previous:=a.pose
	var candidates: Array=[requested] if requested>=0 else [(previous+1)%3,(previous+2)%3]
	for candidate: int in candidates:
		a.set_pose(candidate)
		if pose_clear(a): return
	a.set_pose(previous)

func pose_clear(a: Actor) -> bool:
	var query:=PhysicsShapeQueryParameters3D.new()
	query.shape=a.collider.shape
	query.transform=a.collider.global_transform.translated(Vector3.UP*.003)
	query.collision_mask=7
	query.exclude=[a.get_rid()]
	return get_world_3d().direct_space_state.intersect_shape(query,1).is_empty()


func performance_points(a: Actor) -> int:
	return clampi(int(a.points) if a.hunter else floori((a.survival+.02)/30)*10,0,60)

func publish_standings() -> void:
	var rows: Array=[]
	for a: Actor in actors.values():
		var current:=performance_points(a)+a.whistle_points+a.close_points
		rows.append([a.peer_id,names.get(a.peer_id,""),current,int(totals.get(a.peer_id,0))+current])
	rows.sort_custom(func(a,b): return a[3]>b[3] if a[3]!=b[3] else a[0]<b[0])
	if rows!=standings:
		standings=rows
		update_standings.rpc(serial,rows)

@rpc("authority","reliable")
func update_standings(epoch: int,rows: Array) -> void:
	if epoch==serial: standings=rows
