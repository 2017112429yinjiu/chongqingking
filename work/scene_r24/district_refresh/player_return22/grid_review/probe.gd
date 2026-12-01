extends "../../continuous_site_walk.gd"
## Match the reported first-person pixels against both visible triangle owners and physical surfaces.
var geometry_cache := {}
var camera_mask: int
var instances: Array[MeshInstance3D] = []

func point(p: Array) -> Vector3:
	return Vector3(p[0],p[2],-float(p[1]))

func render_hits(a: Vector3,b: Vector3) -> Array:
	var hits: Array=[]
	for part: MeshInstance3D in instances:
		if not part.is_visible_in_tree() or not part.mesh:
			continue
		if (part.layers & camera_mask) == 0 or part.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		var inverse:=part.global_transform.affine_inverse()
		var start:=inverse*a
		var stop:=inverse*b
		if part.get_aabb().intersects_segment(start,stop)==null:continue
		var id:=part.mesh.get_instance_id()
		if not geometry_cache.has(id):geometry_cache[id]=part.mesh.generate_triangle_mesh()
		var tree:TriangleMesh=geometry_cache[id]
		if not tree:continue
		var hit:=tree.intersect_segment(start,stop)
		if hit.is_empty():continue
		var local:Vector3=hit.position
		var contact:=part.global_transform*local
		var box:=part.global_transform*part.get_aabb()
		var label:=str(scene.get_path_to(part))
		var record:={"owner":label,"at_enu":enu(contact),"m":a.distance_to(contact),"bounds_world":[enu(box.position),enu(box.end)],
			"normal_enu":enu((part.global_basis.inverse().transposed()*Vector3(hit.normal)).normalized())}
		if hit.has("face_index"):
			record["mesh_face"] = hit.face_index
			if part.name == &"COL_Terrain_200m_pavement" and part.mesh is ArrayMesh:
				var imported := part.mesh as ArrayMesh
				var triangle: int = hit.face_index
				for surface in imported.get_surface_count():
					if imported.surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
						continue
					var corners := imported.surface_get_array_index_len(surface)
					if corners == 0:
						corners = imported.surface_get_array_len(surface)
					if triangle * 3 < corners:
						var material := part.get_active_material(surface)
						record["surface"] = surface
						if material:
							record["surface_material"] = material.resource_name
						var custom_material := material as ShaderMaterial
						if custom_material and custom_material.shader:
							record["surface_shader"] = custom_material.shader.resource_path
						break
					@warning_ignore("integer_division")
					triangle -= corners / 3
		hits.append(record)
	hits.sort_custom(func(x:Dictionary,y:Dictionary)->bool:return x.m<y.m)
	return hits.slice(0,5)

func surface_inventory() -> Dictionary:
	var result := {}
	var names := ["Outer500_Facades_and_storefronts", "COL_Terrain_200m_pavement",
		"COL_NanquLandside_Bank", "COL_Xingchen_704006725_Podium", "COL_Terrain_200m_gravel_ground"]
	for part: MeshInstance3D in instances:
		if str(part.name) not in names or not part.mesh:
			continue
		var surfaces: Array = []
		for i in part.mesh.get_surface_count():
			var active := part.get_active_material(i)
			var mat := active as BaseMaterial3D
			var arrays := part.mesh.surface_get_arrays(i)
			var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
			var row := {"surface":i, "vertices":arrays[Mesh.ARRAY_VERTEX].size(), "uv_vertices":uv.size()}
			if not uv.is_empty():
				var low := uv[0]
				var high := uv[0]
				for point: Vector2 in uv:
					low = low.min(point)
					high = high.max(point)
				row["uv_bounds"] = [low.x, low.y, high.x, high.y]
			if active:
				row["material"] = active.resource_name
				row["material_class"] = active.get_class()
			if active is ShaderMaterial:
				var shader_mat := active as ShaderMaterial
				var maps := {}
				for param: Dictionary in shader_mat.shader.get_shader_uniform_list():
					var value = shader_mat.get_shader_parameter(param.name)
					if value is Texture2D:
						maps[str(param.name)] = {"path":value.resource_path, "size":[value.get_width(),value.get_height()]}
				row["runtime_shader_textures"] = maps
			if mat:
				row["base_bound"] = mat.albedo_texture != null
				row["base_texture"] = mat.albedo_texture.resource_path if mat.albedo_texture else ""
				row["normal_texture"] = mat.normal_texture.resource_path if mat.normal_enabled and mat.normal_texture else ""
				row["roughness_texture"] = mat.roughness_texture.resource_path if mat.roughness_texture else ""
			surfaces.append(row)
		result[str(part.name)] = surfaces
	return result

func physical_line(a:Vector3,b:Vector3) -> Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(a,b,1)
	q.hit_back_faces=true;q.hit_from_inside=true
	var hit:=scene.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():return {}
	return {"owner":str(scene.get_path_to(hit.collider)),"at_enu":enu(hit.position),"normal_enu":enu(hit.normal),"m":a.distance_to(hit.position)}

## Reproduce the Windows profile from the reported eye, including back-facing surfaces.
func registered_layers(origin: Vector3) -> Array:
	var top := origin + Vector3.UP * 90.0
	var bottom := Vector3(origin.x, -65.0, origin.z)
	var layers: Array = []
	var space := scene.get_world_3d().direct_space_state
	for index in 16:
		var query := PhysicsRayQueryParameters3D.create(top, bottom, 1)
		query.hit_back_faces = true
		var hit := space.intersect_ray(query)
		if hit.is_empty():
			break
		var position: Vector3 = hit.position
		var normal: Vector3 = hit.normal
		layers.append([snappedf(position.y, .001), str(hit.collider.get_parent().name), snappedf(normal.y, .01)])
		top = position - Vector3.UP * .1
		if top.y < -64.9:
			break
	return layers

func verify()->void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var guide_path: String=get_script().resource_path.get_base_dir()+"/guide.json"
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("--grid-guide="):
			guide_path = argument.trim_prefix("--grid-guide=")
	var guide: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(guide_path))
	var report:={"full_detail":"--qa-full-detail" in OS.get_cmdline_user_args(),"views":{},"sections":{}}
	var max_distance := float(guide.get("ray_distance_m", 110.0))
	report["ray_distance_m"] = max_distance
	var geometry_root: Node = scene.get_node("City") if guide.get("city_only", false) else scene
	report["geometry_root"] = str(scene.get_path_to(geometry_root))
	for m:MeshInstance3D in geometry_root.find_children("*","MeshInstance3D",true,false):instances.append(m)
	report["runtime_surfaces"] = surface_inventory()
	var camera:=Camera3D.new()
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	var viewport_pixels: Array = guide.get("viewport_pixels", [1280,720])
	root.size = Vector2i(int(viewport_pixels[0]),int(viewport_pixels[1]))
	var aspect := float(root.size.x) / float(root.size.y)
	camera.cull_mask=scene.explorer.camera.cull_mask
	camera_mask = camera.cull_mask
	scene.add_child(camera);camera.current=true
	for view:Dictionary in guide.views:
		if guide.get("per_view_resolution",false):
			var dims: Array=view.get("resolution",viewport_pixels)
			root.size=Vector2i(int(dims[0]),int(dims[1]))
			aspect=float(dims[0])/float(dims[1])
		var a:=point(view.eye_enu)
		camera.fov=view.fov_deg;camera.global_position=a;camera.look_at(point(view.target_enu));camera.force_update_transform()
		camera.reset_physics_interpolation()
		await frames(5)
		var cache=scene.get_node_or_null("DistrictCells")
		if cache:
			for i in 1800:
				await process_frame
				var state: Dictionary=cache.snapshot()
				if state.high.size()==5 and state.wanted.all(func(id):return id in state.high) and state.pending.is_empty():break
		var rays: Array=[]
		var pixels: Array=view.pixels.duplicate(true)
		if view.id=="07-board-and-road":
			for ix in range(-3,4):
				for iy in range(-3,4):
					if ix!=0 or iy!=0:pixels.append([.435+ix*.004,.267+iy*.004])
		for pixel:Array in pixels:
			var p:=Vector2(float(pixel[0])*root.size.x,float(pixel[1])*root.size.y)
			var basis:=camera.get_camera_transform().basis
			var tangent:=tan(deg_to_rad(camera.fov*.5))
			var direction:=(-basis.z+basis.x*((2.*float(pixel[0])-1.)*aspect*tangent)+basis.y*((1.-2.*float(pixel[1]))*tangent)).normalized()
			var b:=a+direction*max_distance
			rays.append({"pixel01":pixel,"screen_px":[p.x,p.y],"direction_enu":enu(direction),"physical":physical_line(a,b),"visible":render_hits(a,b)})
		report.views[view.id]={"eye_enu":view.eye_enu,"target_enu":view.target_enu,"rays":rays,"down":physical_line(a,a+Vector3.DOWN*55.0),"up":physical_line(a,a+Vector3.UP*65.0)}
		if guide.get("desktop_sections", false):
			var samples: Array = []
			for metres in range(-18,19,3):
				var location := a - camera.global_basis.z * metres
				var en := [location.x, -location.z]
				samples.append({"en":en, "layers":registered_layers(location)})
			report.sections[view.id] = samples
			FileAccess.open(output.path_join("grid-owner-and-contact.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
			continue
		if view.id=="11-west-south":continue
		var sections: Array=[]
		var along:Vector2=Vector2(0,1) if view.id.begins_with("11") else Vector2(1,0)
		var cross:=Vector2(-along.y,along.x)
		var center:=Vector2(a.x,-a.z)
		for i in range(-30,31,3):
			for j in [-12.,-6.,-2.,0.,2.,6.,12.]:
				var xy:Vector2=center+along*i+cross*float(j)
				var en:Array=[xy.x,xy.y]
				sections.append({"en":en,"layers":column(en),"at_eye_down":physical_line(Vector3(xy.x,a.y+.1,-xy.y),Vector3(xy.x,a.y-30.,-xy.y))})
		report.sections[view.id]=sections
		FileAccess.open(output.path_join("grid-owner-and-contact.json"),FileAccess.WRITE).store_string(JSON.stringify(report," "))
	quit(0)
