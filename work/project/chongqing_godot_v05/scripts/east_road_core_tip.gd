extends RefCounted
## Move one measured ground sample below the Nanqu wearing face. Keep all other
## imported position, normal, tangent, UV, colour, LOD and index bytes intact.
static func regrade(source: ArrayMesh, spec: Dictionary, counts: Array) -> ArrayMesh:
	var surfaces: Array = source.get("_surfaces").duplicate(true)
	var changed := 0
	for index in surfaces.size():
		var surface: Dictionary = surfaces[index]
		var format: int = surface.format
		var count: int = surface.vertex_count
		var stride := RenderingServer.mesh_surface_get_format_vertex_stride(format,count)
		var offset := RenderingServer.mesh_surface_get_format_offset(format,count,Mesh.ARRAY_VERTEX)
		var vertices: PackedVector3Array = source.surface_get_arrays(index)[Mesh.ARRAY_VERTEX]
		var data: PackedByteArray = surface.vertex_data.duplicate()
		for i in vertices.size():
			var v := vertices[i]
			if absf(v.x-spec.east)>.004 or absf(-v.z-spec.north)>.004 or absf(v.y-spec.old_up)>.01:
				continue
			var start := offset+i*stride
			if format & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES:
				var box: AABB = surface.aabb
				var fraction: float = (spec.new_up-box.position.y)/box.size.y
				data.encode_u16(start+2,roundi(clampf(fraction,0.,1.)*65535.))
			else:
				assert(absf(data.decode_float(start+4)-v.y)<.00001)
				data.encode_float(start+4,spec.new_up)
			changed+=1
		surface.vertex_data=data
	var result := ArrayMesh.new()
	result.resource_name=source.resource_name
	result.set("_surfaces",surfaces)
	counts.append(changed)
	assert(changed>0,"Missing surveyed Nanqu ground vertex")
	return result

static func install(city: Node3D, spec: Dictionary) -> void:
	var paving := city.get_node("COL_Terrain_200m_pavement") as MeshInstance3D
	var source := paving.mesh as ArrayMesh
	var counts := []
	var result := regrade(source,spec,counts)
	if source.shadow_mesh:
		result.shadow_mesh=regrade(source.shadow_mesh,spec,counts)
	paving.mesh=result
	paving.set_meta("east_seam_ground_vertex",{"control":spec,"updated_index_entries_per_mesh":counts})
