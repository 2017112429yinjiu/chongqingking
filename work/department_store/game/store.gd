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
	for level in [0.0, 4.2]:
		for x in [-26.0, -10.0, 6.0, 20.0, 28.0]:
			for z in [-4.0, 7.0]:
				if level == 0.0 and z > 2.0 and x > -20.0 and x < 10.0:
					continue
				var light := OmniLight3D.new()
				light.position = Vector3(x, level + 3.37, z)
				light.light_color = Color(1.0, 0.97, 0.91)
				light.light_energy = 0.64
				light.omni_range = 10.0
				light.omni_attenuation = 1.2
				add_child(light)
