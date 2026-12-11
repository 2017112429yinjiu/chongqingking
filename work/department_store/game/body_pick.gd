extends RefCounted

# Cache only the small set of paintable meshes while a single editor is open.
# Vertices and UVs are immutable. The per-part transforms follow the live pose.
var surfaces: Array[Dictionary]=[]

func bind(figure: Node) -> void:
	surfaces.clear()
	for section: String in figure.paint_surfaces:
		var part: MeshInstance3D=figure.paint_surfaces[section]
		for i in part.mesh.get_surface_count():
			var arrays:=part.mesh.surface_get_arrays(i)
			surfaces.append({"part":part,"section":section,"bounds":part.mesh.get_aabb(),
				"verts":arrays[Mesh.ARRAY_VERTEX],"uv":arrays[Mesh.ARRAY_TEX_UV],"indices":arrays[Mesh.ARRAY_INDEX]})

func hit(eye: Camera3D, point: Vector2) -> Dictionary:
	var origin:=eye.project_ray_origin(point)
	var ray:=eye.project_ray_normal(point)
	var best:=INF
	var result: Dictionary={}
	for surface in surfaces:
		var part: MeshInstance3D=surface.part
		var inverse:=part.global_transform.affine_inverse()
		var start:=inverse*origin
		var direction:=inverse.basis*ray
		if surface.bounds.intersects_ray(start,direction)==null: continue
		var indices: PackedInt32Array=surface.indices
		var verts: PackedVector3Array=surface.verts
		var uvs: PackedVector2Array=surface.uv
		for i in range(0,indices.size(),3):
			var a:=indices[i]
			var b:=indices[i+1]
			var c:=indices[i+2]
			var touch=Geometry3D.ray_intersects_triangle(start,direction,verts[a],verts[b],verts[c])
			if touch==null: continue
			var world: Vector3=part.global_transform*touch
			var distance:=origin.distance_squared_to(world)
			if distance>=best: continue
			var weights:=Geometry3D.get_triangle_barycentric_coords(touch,verts[a],verts[b],verts[c])
			var uv:=uvs[a]*weights.x+uvs[b]*weights.y+uvs[c]*weights.z
			best=distance
			result={"section":surface.section,"uv":Vector2(fposmod(uv.x,1.0),clampf(uv.y,0,1)), "world":world}
	if not result.is_empty():
		var query:=PhysicsRayQueryParameters3D.create(origin,result.world,1)
		if not eye.get_world_3d().direct_space_state.intersect_ray(query).is_empty(): return {}
	return result
