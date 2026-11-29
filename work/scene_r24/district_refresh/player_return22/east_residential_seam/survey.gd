extends "../east_road_seam/survey.gd"
## Measure both layers at the inherited core boundary before choosing any new pavement elevation.
const CONTROLS := "res://../../scene_r24/district_refresh/player_return22/east_residential_seam/controls.json"

func xy(v: Array) -> Vector2:
	return Vector2(v[0],v[1])

func sweep(points: Array, offsets: Array, spacing: float) -> Array:
	var rows := []
	for i in range(1,points.size()):
		var p := xy(points[i-1]); var q := xy(points[i])
		var tangent := (q-p).normalized()
		var left := Vector2(-tangent.y,tangent.x)
		var count := maxi(1,ceili(q.distance_to(p)/spacing))
		for j in range(count+int(i==points.size()-1)):
			var at := p.lerp(q,float(j)/count)
			var samples := []
			for d: float in offsets:
				var near := at+left*d
				samples.append([d,near.x,near.y,layers_at(near)])
			rows.append({"centre_en":[at.x,at.y],"offsets":samples})
	return rows

func native_ground_meshes() -> Dictionary:
	var data := {}
	var bounds := AABB(Vector3(86.,-15.,-14.),Vector3(48.,76.,55.))
	for part: MeshInstance3D in scene.get_node("City").find_children("*","MeshInstance3D",true,false):
		var label := str(part.name)
		if not label.begins_with("COL_Terrain_200m") and not label.begins_with("COL_Outer500_Surface"):continue
		if not part.mesh or not (part.global_transform*part.get_aabb()).intersects(bounds):continue
		var surfaces := []
		for s in part.mesh.get_surface_count():
			var arrays := part.mesh.surface_get_arrays(s)
			var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX]!=null else PackedInt32Array()
			var tex: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV]!=null else PackedVector2Array()
			var tris := []
			for start in range(0,ids.size() if not ids.is_empty() else verts.size(),3):
				var face := []; var first := true; var extent := AABB()
				for k in range(start,start+3):
					var vi: int=k if ids.is_empty() else ids[k]
					var p: Vector3=part.global_transform*verts[vi]
					extent=AABB(p,Vector3.ZERO) if first else extent.expand(p)
					first=false
					var uv := Vector2.ZERO if tex.is_empty() else tex[vi]
					face.append([p.x,-p.z,p.y,uv.x,uv.y])
				if extent.grow(.01).intersects(bounds):tris.append(face)
			if not tris.is_empty():surfaces.append({"name":part.get_active_material(s).resource_name,"triangles":tris})
		if not surfaces.is_empty():data[str(scene.get_path_to(part))]=surfaces
	return data

func neighbors(path: Array) -> Dictionary:
	var out := {}
	for part: MeshInstance3D in scene.get_node("City").find_children("*","MeshInstance3D",true,false):
		if not part.mesh:continue
		var label:=str(part.name)
		var box: AABB=part.global_transform*part.get_aabb()
		var p:=part.global_position if label.begins_with("Outer500_Plant_") else box.get_center()
		if box.size.length()>75. or label.begins_with("COL_Residential734"):continue
		var nearest:=INF
		for i in range(1,path.size()):
			var e:=Vector2(p.x,-p.z)
			nearest=minf(nearest,e.distance_to(Geometry2D.get_closest_point_to_segment(e,xy(path[i-1]),xy(path[i]))))
		if nearest>12.+minf(12.,.5*maxf(box.size.x,box.size.z)):continue
		var transform:=part.global_transform
		out[str(scene.get_path_to(part))]={"origin":[transform.origin.x,-transform.origin.z,transform.origin.y],
			"basis":[str(transform.basis.x),str(transform.basis.y),str(transform.basis.z)],"bounds":[str(box.position),str(box.size)],"distance_centre_to_axis_m":nearest}
	return out

func kerb_tracks(centre: Vector2,across: Vector2,forward: Vector2) -> Array:
	var rows:=[]
	for side: float in [-1.,1.]:
		for width: float in [2.61,2.65,2.70]:
			var track:=[]
			for distance: float in [-.50,-.25,-.125,-.06,-.027,-.012,-.003,.0,.003,.012,.028,.06,.125,.25,.50,.75,1.,1.5,2.0,2.75,3.5]:
				var p:=centre+forward*distance+across*(side*width)
				var col:=layers_at(p)
				track.append([distance,p.x,p.y,col])
			rows.append({"side":side,"lateral_m":width*side,"track":track})
	return rows

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	var c: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(CONTROLS))
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(24)
	var a:=xy(c.old_road_ends_enu[0]);var b:=xy(c.old_road_ends_enu[1])
	var across:=(b-a).normalized()
	var forwards:=Vector2(across.y,-across.x)
	var rings:=[]
	for fraction: float in [.04,.18,.33,.5,.67,.82,.96]:
		var at:=a.lerp(b,fraction)
		var track:=[]
		for i in range(-16,17):
			var p:=at+forwards*.125*i
			track.append([i*.125,p.x,p.y,layers_at(p)])
		rings.append({"fraction":fraction,"track":track})
	var main:=[]
	for i in range(-48,81):
		var p:=Vector2(100.+i*.125,-3.287)
		main.append([p.x,p.y,layers_at(p)])
	var ramp:=[]
	var ramp_axis:=[]
	var old:=xy(c.ramp_old_south_boundary_enu)
	for i in range(-8,9):
		var p:=Vector2(old.x,-100.+i*.125)
		ramp.append([p.x,p.y,layers_at(p)])
		var lane:=old+Vector2(.960,.279).normalized()*i*.125
		ramp_axis.append([lane.x,lane.y,layers_at(lane)])
	var road=sweep(c.wheel_course_en,[-4.6,-3.35,-2.35,-1.15,0.,1.15,2.35,3.35,4.6],.45)
	var terminal=sweep(c.receiving_way_near_node_en,[-2.,0.,2.],.5)
	var foot: Array=c.ways["734116598"].en
	var approach:=[]
	for f: Array in foot:
		if xy(f).distance_to(Vector2(113.064,-18.922))<30.:approach.append(f)
	var result:={"engine":Engine.get_version_info().string,"scene":scene.scene_file_path,"physics_hz":Engine.physics_ticks_per_second,
		"road_width_tracks":rings,"east_west_profile":main,"centreline_sections":road,"mapped_join_on_176034707":terminal,
		"mapped_footpath_734116598":sweep(approach,[0.],.6) if approach.size()>1 else [],"old_lower_and_active_ramp_1256840008":ramp,
		"along_ramp_1256840008":ramp_axis,"active_materials":active_materials("City/OuterDistrict500/ResidentialRoad734"),
		"curbs_at_original_end":kerb_tracks((a+b)*.5,across,forwards)}
	FileAccess.open(output.path_join("surface.json"),FileAccess.WRITE).store_string(JSON.stringify(result))
	FileAccess.open(output.path_join("nearby-nodes.json"),FileAccess.WRITE).store_string(JSON.stringify(neighbors(c.mapped_outer_path_en)," "))
	if "--mesh-input" in OS.get_cmdline_user_args():
		FileAccess.open(output.path_join("geometry.json"),FileAccess.WRITE).store_string(JSON.stringify(native_ground_meshes()))
	print("RESIDENTIAL_SEAM_SURVEY ",road.size()," road stations; ",rings.size()*33," joint samples; ",ramp.size()," ramp control samples")
	quit(0)
