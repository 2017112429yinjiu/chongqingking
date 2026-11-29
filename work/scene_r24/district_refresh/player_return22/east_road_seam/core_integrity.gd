extends SceneTree
## Validate the single mesh edit against the project importer including UVs, colours and LOD indices.
func _initialize() -> void:
	call_deferred("verify")

func compare_mesh(a: ArrayMesh,b: ArrayMesh,spec: Dictionary) -> Dictionary:
	var mismatched := []; var edits := []; var attributes := 0; var positions := 0
	var old_lods := ImporterMesh.from_mesh(a);var new_lods := ImporterMesh.from_mesh(b)
	var lod_count := 0;var differences := {}
	for s in a.get_surface_count():
		var aa := a.surface_get_arrays(s);var bb := b.surface_get_arrays(s)
		var old_positions:PackedVector3Array=aa[Mesh.ARRAY_VERTEX]
		var new_positions:PackedVector3Array=bb[Mesh.ARRAY_VERTEX]
		if old_positions.size()!=new_positions.size():
			mismatched.append("position count")
			continue
		positions+=old_positions.size()
		for i in old_positions.size():
			if old_positions[i]!=new_positions[i]:
				var p:=old_positions[i];var q:=new_positions[i]
				edits.append([s,i,p.x,-p.z,p.y,q.y])
				if p.x!=q.x or p.z!=q.z or absf(p.x-spec.east)>.004 or absf(-p.z-spec.north)>.004 or absf(q.y-spec.new_up)>.001:
					mismatched.append("unexpected position change")
		for channel in range(1,Mesh.ARRAY_MAX):
			if aa[channel]==null and bb[channel]==null: continue
			attributes+=1
			if aa[channel]!=bb[channel]:
				differences[str(channel)]=true
				mismatched.append("attribute "+str(channel))
		if a.surface_get_material(s)!=b.surface_get_material(s) or a.surface_get_primitive_type(s)!=b.surface_get_primitive_type(s):
			mismatched.append("material or primitive")
		if old_lods.get_surface_lod_count(s)!=new_lods.get_surface_lod_count(s):mismatched.append("lod count")
		for lod in old_lods.get_surface_lod_count(s):
			lod_count+=1
			if old_lods.get_surface_lod_indices(s,lod)!=new_lods.get_surface_lod_indices(s,lod) or old_lods.get_surface_lod_size(s,lod)!=new_lods.get_surface_lod_size(s,lod):
				mismatched.append("lod "+str(lod))
	return {"positions":positions,"edit_entries":edits,"other_channels_compared":attributes,"lod_index_buffers":lod_count,
		"mismatched":mismatched,"changed_channels":differences}

func verify() -> void:
	var city:=load("res://assets/chongqing_district.glb").instantiate() as Node3D
	var original:=city.get_node("COL_Terrain_200m_pavement") as MeshInstance3D
	var before:=original.mesh as ArrayMesh
	var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/east-road-seam-09b.json"))
	preload("res://scripts/east_road_core_tip.gd").install(city,plan.core_ground_tip)
	var after:=original.mesh as ArrayMesh
	var study:={"visible":compare_mesh(before,after,plan.core_ground_tip)}
	if before.shadow_mesh and after.shadow_mesh:study["shadow"]=compare_mesh(before.shadow_mesh,after.shadow_mesh,plan.core_ground_tip)
	var passed:=true
	for row:Dictionary in study.values():passed=passed and row.mismatched.is_empty() and not row.edit_entries.is_empty()
	FileAccess.open(OS.get_environment("CQ_QA_DIR").path_join("core-mesh-check.json"),FileAccess.WRITE).store_string(JSON.stringify({"pass":passed,"meshes":study}," "))
	city.free()
	quit(0 if passed else 2)
