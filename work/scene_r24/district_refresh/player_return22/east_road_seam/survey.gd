extends "../grid_review/probe.gd"
## Sample the default first shift. Positive north is negative Godot Z.
const MAP_PATH = "res://../../scene_r24/district_refresh/player_return22/east_road_seam/map.json"

func map_file() -> String:
	var explicit_qa_folder := OS.get_environment("CQ_SEAM_CONTROLS")
	if explicit_qa_folder.is_empty(): return MAP_PATH
	return explicit_qa_folder.path_join("map.json")

func layers_at(p: Vector2) -> Array:
	var space := scene.get_world_3d().direct_space_state
	var top := Vector3(p.x, 75., -p.y)
	var bottom := Vector3(p.x, -36., -p.y)
	var result := []
	for i in 28:
		var query := PhysicsRayQueryParameters3D.create(top, bottom, 1)
		query.hit_back_faces = true
		var h := space.intersect_ray(query)
		if h.is_empty(): break
		result.append([h.position.y, str(h.collider.get_parent().name), h.normal.y])
		top.y = h.position.y - .008
		if top.y <= bottom.y: break
	return result

func gather_map(map: Dictionary) -> Dictionary:
	var roads := {}
	for id: String in ["1189963552","1189963547","49182416","59146775"]:
		var path: Array = map.ways[id].within_district
		var lines := []
		for i in range(1,path.size()):
			var a := Vector2(path[i-1][0],path[i-1][1])
			var b := Vector2(path[i][0],path[i][1])
			var n := (b-a).normalized().orthogonal()
			var steps := ceili(a.distance_to(b)/1.5)
			for j in range(steps+1 if i==path.size()-1 else steps):
				var p := a.lerp(b,float(j)/steps)
				if p.x<78 or p.y>13: continue
				var section := []
				for d: float in [-6.,-3.,0.,3.,6.]:
					var at := p+n*d
					section.append([at.x,at.y,layers_at(at)])
				lines.append(section)
		roads[id] = lines
	return roads

func ring_tracks() -> Dictionary:
	var rings_path := map_file().get_base_dir().path_join("rings.json")
	var ends: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(rings_path))
	var out := {}
	for name: String in ends:
		var left := Vector2(ends[name][0][0],ends[name][0][1])
		var right := Vector2(ends[name][1][0],ends[name][1][1])
		var span := right-left
		var ahead := Vector2(span.y,-span.x).normalized()
		var tracks := []
		for f: float in [.04,.18,.33,.50,.67,.82,.96]:
			var at := left.lerp(right,f)
			var track := []
			for index in range(-8,9):
				var xy := at+ahead*float(index)*.125
				track.append([index*.125,xy.x,xy.y,layers_at(xy)])
			tracks.append({"fraction_from_south":f,"track":track})
		out[name]=tracks
	return out

func active_materials(layer: String = "City/OuterDistrict500/EastRoadSeam") -> Dictionary:
	var result := {}
	var scope := scene.get_node_or_null(NodePath(layer))
	if not scope:return result
	for inst: MeshInstance3D in scope.find_children("*","MeshInstance3D",true,false):
		var mat := inst.get_active_material(0)
		var names := {}
		if mat is ShaderMaterial:
			for uniform: Dictionary in mat.shader.get_shader_uniform_list():
				var value = mat.get_shader_parameter(uniform.name)
				if value is Texture2D: names[uniform.name]=value.resource_path
		elif mat is BaseMaterial3D:
			for slot: String in ["albedo_texture","normal_texture","roughness_texture"]:
				var value = mat.get(slot)
				if value is Texture2D: names[slot]=value.resource_path
		var arrays:=inst.mesh.surface_get_arrays(0)
		var uv: PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
		var uv_box := Rect2(uv[0],Vector2.ZERO) if not uv.is_empty() else Rect2()
		for coord: Vector2 in uv:uv_box=uv_box.expand(coord)
		result[str(inst.name)]={"material_class":mat.get_class() if mat else "","name":mat.resource_name if mat else "",
			"shader":mat.shader.resource_path if mat is ShaderMaterial else "","textures":names,"uv_vertices":uv.size(),
			"uv_bounds":[uv_box.position.x,uv_box.position.y,uv_box.end.x,uv_box.end.y]}
	return result

func verify() -> void:
	output = OS.get_environment("CQ_QA_DIR")
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(map_file()))
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene)
	current_scene=scene
	while not scene.get("gameplay"): await physics_frame
	await frames(24)
	var result := {"scene":scene.scene_file_path,"engine":Engine.get_version_info().string,"args":Array(OS.get_cmdline_user_args()),"sections":{},"map":gather_map(spec)}
	for north:float in spec.windows_sections_n:
		var rows := []
		for i in range(-64, 129):
			var e := 100.+i*.125
			rows.append([e,north,layers_at(Vector2(e,north))])
		result.sections[str(north)] = rows
	result["skewed_joint_tracks"]=ring_tracks()
	result["core_terrain_local_edit"]=scene.get_node("City/COL_Terrain_200m_pavement").get_meta("east_seam_ground_vertex",{})
	if scene.has_node("City/OuterDistrict500/EastRoadSeam"):
		FileAccess.open(output.path_join("active-materials.json"),FileAccess.WRITE).store_string(JSON.stringify(active_materials()," "))
	var mouths := {}
	for east:float in [99.875,100.125]:
		var band := []
		for i in range(455):
			var north := -102.+float(i)*.125
			band.append([north,layers_at(Vector2(east,north))])
		mouths[str(east)]=band
	result["mouths"]=mouths
	var grid := []
	for east in range(88,251,2):
		for north in range(-142,0,2):
			grid.append([east,north,layers_at(Vector2(east,north))])
	result["terrain_grid_2m"]=grid
	FileAccess.open(output.path_join("ground.json"),FileAccess.WRITE).store_string(JSON.stringify(result))
	camera_mask=scene.explorer.camera.cull_mask
	var cam:=Camera3D.new()
	cam.fov=spec.camera.fov_deg
	scene.add_child(cam)
	cam.current=true
	var a:=point(spec.camera.eye_enu)
	cam.global_position=a
	cam.look_at(point(spec.camera.target_enu))
	cam.force_update_transform()
	for part:MeshInstance3D in scene.get_node("City").find_children("*","MeshInstance3D",true,false):
		instances.append(part)
	var hits:=[]
	for uv:Array in [[.62,.72],[.65,.72],[.70,.80],[.78,.85],[.85,.72],[.94,.76],[.76,.61],[.9,.60],[.52,.72],[.65,.58],[.76,.57],[.67,.63],[.8,.92]]:
		var t:=tan(deg_to_rad(cam.fov*.5))
		var basis:=cam.global_basis
		var ray:Vector3=(-basis.z+basis.x*((2.*float(uv[0])-1.)*1280./720.*t)+basis.y*((1.-2.*float(uv[1]))*t)).normalized()
		var end:=a+ray*100.
		hits.append({"uv":uv,"physical":physical_line(a,end),"visible":render_hits(a,end)})
	FileAccess.open(output.path_join("09b-rays.json"),FileAccess.WRITE).store_string(JSON.stringify(hits," "))
	if "--seam-mesh-input" in OS.get_cmdline_user_args():
		export_control_triangles(hits)
	quit(0)

func export_control_triangles(hits: Array) -> void:
	var picked := {}
	for ray in hits:
		if not ray.visible.is_empty(): picked[ray.visible[0].owner] = true
	var control := {}
	var bounds := AABB(Vector3(87,-25,18),Vector3(164,80,126))
	for part:MeshInstance3D in instances:
		if not part.mesh or not (part.global_transform*part.get_aabb()).intersects(bounds): continue
		var name_string := str(part.name)
		var path := str(scene.get_path_to(part))
		if not (name_string.begins_with("COL_Terrain_200m") or name_string.begins_with("COL_Outer500_Surface") or "EastApproachingBranch" in name_string or name_string.begins_with("COL_EastSeam") or picked.has(path)): continue
		var surfaces := []
		for s in part.mesh.get_surface_count():
			var arrays:=part.mesh.surface_get_arrays(s)
			if arrays.is_empty(): continue
			var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
			var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var tex:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
			var triangles:=[]
			for j in range(0,indices.size() if not indices.is_empty() else vertices.size(),3):
				var pts:=[]
				var xlo:=INF; var xhi:=-INF; var nlo:=INF; var nhi:=-INF
				for off in 3:
					var vi:int=indices[j+off] if not indices.is_empty() else j+off
					var pos:=part.global_transform*vertices[vi]
					xlo=minf(xlo,pos.x);xhi=maxf(xhi,pos.x);nlo=minf(nlo,-pos.z);nhi=maxf(nhi,-pos.z)
					var uv:=tex[vi] if not tex.is_empty() else Vector2.ZERO
					pts.append([pos.x,-pos.z,pos.y,uv.x,uv.y])
				if xhi>=87. and xlo<=251. and nhi>=-144. and nlo<=-18.: triangles.append(pts)
			if not triangles.is_empty():
				var mat:=part.get_active_material(s)
				surfaces.append({"name":mat.resource_name if mat else "","triangles":triangles,"base":mat.albedo_texture.resource_path if mat is BaseMaterial3D and mat.albedo_texture else ""})
		if not surfaces.is_empty():control[path]=surfaces
	FileAccess.open(output.path_join("geometry.json"),FileAccess.WRITE).store_string(JSON.stringify(control))
