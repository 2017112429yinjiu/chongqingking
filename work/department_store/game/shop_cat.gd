extends Node3D

const MODEL := preload("res://store_cat.glb")
const LOOPING := [&"Idle", &"Walk", &"Trot", &"Run"]

const EYE_SHADER=preload("res://cat_cornea.gdshader")
const Attention=preload("res://cat_attention.gd")
const GAIT := {
    &"Walk": Vector3(.263,.58,.23), &"Trot": Vector3(.360,.20,0), &"Run": Vector3(.401,.18,.36)
}
const BLINK_TIMES := [2.12,5.55,9.91,14.36,14.84,20.73]
var expression:=Attention.new()
var lids: MeshInstance3D
var coat: MeshInstance3D
var orbit_fold: int
var half_shape: int
var closed_shape: int
var expression_clock:=0.0
var last_facing:=0.0
var heading_known:=false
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
	# Fripouille is authored in metres, facing Blender -Y.
	model.rotation.y = PI
	player = model.find_child("AnimationPlayer",true,false) as AnimationPlayer
	rig = model.find_child("Skeleton3D", true, false) as Skeleton3D
	rig.add_child(expression)
	lids=model.find_child("Eyelids",true,false) as MeshInstance3D
	coat=model.find_child("Coat",true,false) as MeshInstance3D
	orbit_fold=coat.find_blend_shape_by_name(&"OrbitFold")
	half_shape=lids.find_blend_shape_by_name(&"HalfBlink")
	closed_shape=lids.find_blend_shape_by_name(&"Closed")
	var eyes:=model.find_child("Eyes",true,false) as MeshInstance3D
	var cornea:=ShaderMaterial.new()
	cornea.shader=EYE_SHADER
	cornea.set_shader_parameter("iris",(eyes.mesh.surface_get_material(0) as StandardMaterial3D).albedo_texture)
	eyes.set_surface_override_material(0,cornea)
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


func set_attention(clock: float, peer: int, facing: float, yaw: float, pitch: float, delta: float) -> void:
	expression_clock=clock+posmod(peer,59)*.191
	expression.target=Vector2(clampf(angle_difference(facing,yaw),-.88,.88),clampf(pitch,-.50,.52))
	expression.effort=clampf(motion.x/6.0,0,1)
	var turn_speed:=angle_difference(last_facing,facing)/maxf(.001,delta) if heading_known else 0.0
	var target_bank:=clampf(turn_speed*.055,-.23,.23)*expression.effort
	expression.bank=lerpf(expression.bank,target_bank,1-exp(-delta*8.0))
	last_facing=facing
	heading_known=true


func _process(delta: float) -> void:
	expression_clock+=delta
	expression.time=expression_clock
	var phase:=fposmod(expression_clock,24.7)
	var blink:=0.0
	for onset: float in BLINK_TIMES:
		var dt:=phase-onset
		if dt>=0 and dt<.37:
			blink=smoothstep(0,.084,dt)*(1.0-smoothstep(.128,.36,dt))
			break
	coat.set_blend_shape_value(orbit_fold,blink)
	lids.set_blend_shape_value(half_shape,1.0-absf(blink*2.0-1.0))
	lids.set_blend_shape_value(closed_shape,maxf(0,2.0*blink-1.0))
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
	elif player.current_animation == &"Land" and player.current_animation_position < .22:
		clip = &"Land"
	elif speed < .12:
		clip = &"Idle"
	elif speed < 1.55:
		clip = &"Walk"
	elif speed < 6.6:
		clip = &"Trot"
	else:
		clip = &"Run"
	if GAIT.has(clip):
		var gait: Vector3=GAIT[clip]
		# The stance paw must travel backwards at the actor's world speed.
		var stride: float=scale.x*gait.x/gait.y
		rate=clampf(speed*player.get_animation(clip).length/stride,.20,4.25)
	if player.assigned_animation != clip:
		var previous:=player.assigned_animation
		var phase: float=player.current_animation_position/player.current_animation_length if GAIT.has(previous) else 0.0
		player.play(clip,.045 if clip in [&"Launch",&"Land"] else .095)
		if GAIT.has(previous) and GAIT.has(clip):
			var next_phase:=fposmod(phase+float(GAIT[previous].z)-float(GAIT[clip].z),1.0)
			player.seek(next_phase*player.get_animation(clip).length)
	player.speed_scale = rate
	observed = true
	airborne = not grounded
