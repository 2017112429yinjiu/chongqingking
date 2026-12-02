extends "../../continuous_site_walk.gd"
## One normal player walks in, turns on the public surface and returns without repositioning.

func site_plan() -> Dictionary:
	var site := "podium09"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--refresh-plot="):
			site=arg.trim_prefix("--refresh-plot=")
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/"+site+".json"))
	var route: Array = data.walk_route_en
	var last: Array = route[-1]
	var start: Array = route[0]
	var checks_material := {}
	var missing := []
	for label: String in data.new_meshes + data.replacement_meshes:
		var part := scene.find_child(label, true, false) as MeshInstance3D
		if not part or not part.mesh:
			missing.append(label)
			continue
		for i in part.mesh.get_surface_count():
			var mat := part.get_active_material(i) as BaseMaterial3D
			if not mat or not data.pbr_maps.has(mat.resource_name):
				continue
			var uv: PackedVector2Array = part.mesh.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV]
			var span := Rect2(uv[0],Vector2.ZERO)
			for pt in uv:
				span=span.expand(pt)
			var paths: Array = []
			for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				paths.append(tex.resource_path if tex else "")
			var expect: Array = [data.surface_textures[mat.resource_name],data.pbr_maps[mat.resource_name][0],data.pbr_maps[mat.resource_name][1]]
			if span.get_area()<.000001 or paths!=expect or not mat.normal_enabled:
				missing.append([label,i,paths])
			checks_material[mat.resource_name]={"maps":paths,"uv_count":uv.size(),"uv_span":[span.size.x,span.size.y]}
	check("normal_materials_and_uv",missing.is_empty() and checks_material.size()==data.pbr_maps.size(),{"wrong":missing,"bound":checks_material})
	var landing: float = data.destination_height_m
	return {"id":site,"stations":route,"destination_y":landing,"street_focus":data.player_points[site][1],
		"return_focus":[start[0],start[1],float(data.player_points[site][0][2])+1.65]}
