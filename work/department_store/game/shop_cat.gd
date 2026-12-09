extends Node3D

const MODEL := preload("res://store_cat.glb")
const LOOPING := [&"Idle", &"Walk", &"Trot", &"Run"]

var player: AnimationPlayer
var airborne := false
var observed := false
var motion := Vector3(0,0,1)
var rig: Skeleton3D
var foot_bones := PackedInt32Array()
var contacts: Array[Decal] = []


func _ready() -> void:
	var model := MODEL.instantiate() as Node3D
	add_child(model)
	# The source faces Blender -Y. Put the trunk, not the tail, in the hitbox.
	model.rotation.y = PI
	model.scale = Vector3.ONE * 1.85
	model.position.z = .145
	player = model.find_child("AnimationPlayer",true,false) as AnimationPlayer
	rig = model.find_child("Skeleton3D", true, false) as Skeleton3D
	for name_ in [&"paw3_L",&"paw3_R",&"feet_L",&"feet_R"]:
		foot_bones.append(rig.find_bone(name_))
		contacts.append(make_contact(Vector3(.12,.055,.15)))
	contacts.append(make_contact(Vector3(.38,.055,.76)))
	contacts.back().modulate.a = .57
	for clip in LOOPING:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	player.play(&"Idle")


func make_contact(volume: Vector3) -> Decal:
	var patch := Decal.new()
	patch.texture_albedo = preload("res://cat_contact.tres")
	patch.size = volume
	patch.normal_fade = .8
	patch.upper_fade = .15
	patch.lower_fade = .15
	add_child(patch)
	return patch


func _process(_delta: float) -> void:
	# Small contact projections make weight legible in the shop's diffuse light.
	# Each paw only darkens the supporting surface while it is planted.
	for i in contacts.size():
		var patch := contacts[i]
		patch.visible = not airborne
		if airborne or i>=foot_bones.size(): continue
		var foot := to_local(rig.to_global(rig.get_bone_global_pose(foot_bones[i]).origin))
		patch.position = Vector3(foot.x,0,foot.z-.019)
		patch.modulate.a = clampf(1-(foot.y-.032)*17,0,1)


func set_motion(speed: float, vertical: float, grounded: bool) -> void:
	motion = Vector3(speed, vertical, 1 if grounded else 0)
	var clip: StringName
	var rate := 1.0
	if not grounded:
		if vertical > 4.8: clip = &"Launch"
		elif vertical > -1.1: clip = &"Flight"
		else: clip = &"Reach"
	elif observed and airborne:
		clip = &"Land"
	elif player.current_animation == &"Land" and player.current_animation_position < .17:
		clip = &"Land"
	elif speed < .12:
		clip = &"Idle"
	elif speed < 1.55:
		clip = &"Walk"
		rate = clampf(speed / .666, .25, 2.35)
	elif speed < 5.5:
		clip = &"Trot"
		rate = speed / 2.60
	else:
		clip = &"Run"
		rate = speed / 4.20
	# A completed reach holds its last pose until the body contacts a surface.
	if player.assigned_animation != clip:
		player.play(clip, .035 if clip in [&"Launch",&"Land"] else .065)
	player.speed_scale = rate
	observed = true
	airborne = not grounded
