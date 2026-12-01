extends "../grid_review/probe.gd"
## Carry the live surface material with every visible first hit at the school frontage.

func render_hits(a: Vector3, b: Vector3) -> Array:
	var hits: Array = super.render_hits(a, b)
	for hit: Dictionary in hits:
		var part := scene.get_node_or_null(NodePath(hit.owner)) as MeshInstance3D
		if not part or not (part.mesh is ArrayMesh) or not hit.has("mesh_face"):
			continue
		var mesh := part.mesh as ArrayMesh
		var index: int = hit.mesh_face
		for surface in mesh.get_surface_count():
			if mesh.surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var corners := mesh.surface_get_array_index_len(surface)
			if corners == 0:
				corners = mesh.surface_get_array_len(surface)
			if index * 3 < corners:
				var mat := part.get_active_material(surface)
				hit["runtime_material"] = str(mat.resource_name) if mat else ""
				break
			@warning_ignore("integer_division")
			index -= corners / 3
	return hits
