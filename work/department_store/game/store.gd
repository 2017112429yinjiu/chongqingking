extends Node3D

## Candidate destinations used by escape and forced transformations in this building.
@export var landing_spots: PackedVector3Array

var layout := preload("res://round_layout.gd").new()
var return_to_menu := Button.new()


func _ready() -> void:
	$HUD.add_child(return_to_menu)
	return_to_menu.theme=preload("res://ui/store_theme.gd").make_theme()
	return_to_menu.text="返回主菜单"
	return_to_menu.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	return_to_menu.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	return_to_menu.offset_right=-20
	return_to_menu.offset_top=18
	return_to_menu.hide()
	return_to_menu.pressed.connect(func(): get_tree().change_scene_to_file("res://private_room.tscn"))
	$Walker.look_capture_changed.connect(func(captured): return_to_menu.visible=not captured)
	layout.name = "RoundLayout"
	add_child(layout)
	layout.bind($Whitebox)
	var walls := StaticBody3D.new()
	walls.name = "IndoorCollision"
	add_child(walls)
	var boxes: Array = JSON.parse_string(FileAccess.get_file_as_string("res://collision.json"))
	for entry: Array in boxes:
		var box := BoxShape3D.new()
		box.size = Vector3(entry[4], entry[5], entry[6])
		var collider := CollisionShape3D.new()
		collider.shape = box
		collider.position = Vector3(entry[1], entry[2], entry[3])
		collider.rotation.x = entry[7]
		var owner_body: StaticBody3D = layout.poses.get(entry[0],walls)
		owner_body.add_child(collider)
		collider.position -= owner_body.position
	var initial_seed := randi()
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--layout-seed=") and argument.get_slice("=",1).is_valid_int():
			initial_seed = int(argument.get_slice("=",1))
	layout.start_round(initial_seed)
	update_layout_label()
	var fixtures: Array = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures.json"))
	for point: Array in fixtures:
		var light := SpotLight3D.new()
		light.position = Vector3(point[0], point[1], point[2])
		light.rotation.x = -PI/2
		var service_room := light.position.x >= 13
		light.light_color = Color(.90,.96,1.0) if service_room else Color(1.0,.94,.82)
		light.light_energy = 1.95 if service_room else 1.42
		light.spot_angle = 62.0
		light.spot_angle_attenuation = .78
		light.spot_range = 7.1
		light.spot_attenuation = 1.12
		# Contact shadows from a small number of working fixtures follow moved
		# stock. Window light and the other practicals fill the surrounding bays.
		light.shadow_enabled = absf(light.position.z) > 2.0 and int(point[0]) in [-28,-12,4,20]
		light.shadow_bias = .035
		add_child(light)
	# Broad sky patches through the two street facades. Keep the emitters
	# outside the panes so the sill, stock and furniture interrupt the light.
	for position_m in [Vector3(-14,3.0,13.1),Vector3(2,3.0,13.1),Vector3(22,3.0,13.1),
			Vector3(-13,7.2,-13.1),Vector3(2,7.2,-13.1),Vector3(-17,11.35,13.1),Vector3(17,11.35,-13.1)]:
		var sky_patch := SpotLight3D.new()
		sky_patch.position = position_m
		sky_patch.rotation_degrees = Vector3(-19.0,0.0 if position_m.z > 0 else 180.0,0.0)
		sky_patch.light_color = Color(.89,.94,1.0)
		sky_patch.light_energy = 4.6
		sky_patch.spot_range = 12.0
		sky_patch.spot_attenuation = 1.0
		sky_patch.spot_angle = 64.0
		sky_patch.shadow_enabled = true
		sky_patch.shadow_bias = .028
		sky_patch.light_size = .45
		add_child(sky_patch)


func update_layout_label() -> void:
	var plans := ["一楼 开柜展销　 二楼 分桌品茶","一楼 集中补货　 二楼 拼桌茶叙"]
	$HUD/Controls.text = "WASD 移动　鼠标环顾　Shift 快走　Esc 释放鼠标\n%s　 三楼 钟表文具·旅行用品　 种子 %d　 N 换一局　 1 / 2 对照" % [plans[layout.arrangement_index(layout.round_seed)],layout.round_seed]


func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	match event.physical_keycode:
		KEY_N: layout.next_round()
		KEY_1: layout.start_round(layout.PREVIEW_A)
		KEY_2: layout.start_round(layout.PREVIEW_B)
		_: return
	if event.physical_keycode==KEY_N or layout.overlaps_walker($Walker/BodyShape):
		$Walker.position = Vector3(-22,.025,10.1)
		$Walker.rotation = Vector3(0,deg_to_rad(-57),0)
		$Walker/Eye.rotation = Vector3.ZERO
		$Walker.velocity = Vector3.ZERO
		$Walker.reset_physics_interpolation()
	update_layout_label()
	get_viewport().set_input_as_handled()
