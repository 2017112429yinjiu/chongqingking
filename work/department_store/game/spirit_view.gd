extends Control

const Actor = preload("res://shop_actor.gd")
const LOW := Vector3(-31.55,.22,-11.55)
const HIGH := Vector3(31.55,12.12,11.55)
var yaw := 0.0
var pitch := 0.0
var body_hp := 0
var visited := 0
var labels := {}


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	hide()


func enter(eye: Camera3D,body: Actor) -> void:
	if not body or body.hp<=0 or body.hunter or not body.locked: return
	yaw=eye.rotation.y
	pitch=eye.rotation.x
	body_hp=body.hp
	visited=0
	show()


func visit(eye: Camera3D,room) -> void:
	var people: Array=room.actors.values().filter(func(a): return a.hp>0)
	if people.is_empty(): return
	people.sort_custom(func(a,b): return a.hunter if a.hunter!=b.hunter else a.peer_id<b.peer_id)
	visited=posmod(visited,people.size())
	var a: Actor=people[visited]
	visited+=1
	var focus := a.position+Vector3.UP*maxf(.18,a.extent.y*.6)
	# Start on the subject's floor, with the same wall check as the body camera.
	var desired := (focus+Vector3(.8,.75,1.65)).clamp(LOW,HIGH)
	var hit: Dictionary=eye.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(focus,desired,1))
	eye.position=focus.lerp(hit.position,.85) if not hit.is_empty() else desired
	if eye.position.distance_to(focus)>.015: eye.look_at(focus)
	yaw=eye.rotation.y
	pitch=eye.rotation.x


func fly(eye: Camera3D,room,delta: float) -> void:
	eye.rotation=Vector3(pitch,yaw,0)
	var axes := Input.get_vector("walk_left","walk_right","walk_forward","walk_back")
	var lift := float(Input.is_physical_key_pressed(KEY_SPACE))-float(Input.is_physical_key_pressed(KEY_CTRL))
	var direction := eye.basis*Vector3(axes.x,0,axes.y)+Vector3.UP*lift
	eye.position=(eye.position+direction.limit_length(1)*delta*(13 if Input.is_physical_key_pressed(KEY_SHIFT) else 7)).clamp(LOW,HIGH)
	for id in labels: labels[id].hide()
	for a: Actor in room.actors.values():
		if a.hp<=0: continue
		var at := a.position+Vector3.UP*(a.extent.y+.24)
		if eye.is_position_behind(at): continue
		var pos := eye.unproject_position(at)
		if not Rect2(Vector2.ZERO,size).has_point(pos): continue
		if not labels.has(a.peer_id):
			var badge := Label.new()
			badge.mouse_filter=Control.MOUSE_FILTER_IGNORE
			badge.add_theme_constant_override("outline_size",5)
			badge.add_theme_color_override("font_color",Color("#ffc391") if a.hunter else Color("#b9f0cf"))
			add_child(badge)
			labels[a.peer_id]=badge
		var tag: Label=labels[a.peer_id]
		var camp := "抓捕" if a.hunter else "躲藏"
		if a.peer_id==room.multiplayer.get_unique_id(): camp="我的本体"
		tag.text="%s · %s" % [camp,room.names.get(a.peer_id,"")]
		tag.reset_size()
		tag.position=(pos-Vector2(tag.size.x*.5,tag.size.y)).clamp(Vector2.ZERO,(size-tag.size).max(Vector2.ZERO))
		tag.show()


func clear() -> void:
	hide()
	for tag in labels.values(): tag.queue_free()
	labels.clear()
