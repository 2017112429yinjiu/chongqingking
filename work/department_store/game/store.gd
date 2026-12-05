extends Node3D


func _ready() -> void:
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
		walls.add_child(collider)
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
		light.shadow_enabled = point[2] != -.65 and int(point[0]) in [-28,-12,4,20]
		light.shadow_bias = .035
		add_child(light)
	# Broad sky patches through the two street facades. Keep the emitters
	# outside the panes so the sill, stock and furniture interrupt the light.
	for position_m in [Vector3(-14,3.0,13.1),Vector3(2,3.0,13.1),Vector3(22,3.0,13.1),
			Vector3(-13,7.2,-13.1),Vector3(2,7.2,-13.1)]:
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
