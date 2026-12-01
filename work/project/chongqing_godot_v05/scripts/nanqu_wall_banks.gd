extends RefCounted
## Restore the original surface slots after swapping in the two locally cut bank meshes.
static func replace_bank(original: MeshInstance3D, path: String) -> void:
	var authored := (load(path) as PackedScene).instantiate()
	var edited := authored as MeshInstance3D
	if edited == null:
		edited = authored.find_child(original.name, true, false) as MeshInstance3D
	assert(edited != null and original.mesh.get_surface_count() == edited.mesh.get_surface_count(), str(original.name))
	for surface in original.mesh.get_surface_count():
		edited.mesh.surface_set_material(surface, original.mesh.surface_get_material(surface))
	original.mesh = edited.mesh
	authored.free()

static func install(city: Node3D, district: Node3D, river_path: String = "res://assets/district_500/nanqu-wall-bank.glb") -> void:
	var soil := district.find_child("COL_Outer500_Surface_07_03", true, false) as MeshInstance3D
	replace_bank(soil, "res://assets/district_500/nanqu-wall-soil.glb")
	var river := city.find_child("R22_Bank_Outer", true, false) as MeshInstance3D
	if river:
		replace_bank(river, river_path)
