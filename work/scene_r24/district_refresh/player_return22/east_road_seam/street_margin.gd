extends "res://../../scene_r24/day_one/verify.gd"
## Read actual imported roots, trunk shapes, distant canopy anchors and original public flags.
const NAMES=["Outer500_Plant_016","Outer500_Plant_065","Outer500_Plant_236","Outer500_Plant_260"]

func enu(p: Vector3) -> Array:
	return [p.x,-p.z,p.y]

func floor_below(p: Vector3, trunks: StaticBody3D) -> Dictionary:
	var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*1.15,p-Vector3.UP*2.2,1)
	ray.exclude=[trunks.get_rid()]
	var h:=scene.get_world_3d().direct_space_state.intersect_ray(ray)
	if h.is_empty():return {}
	return {"owner":str(h.collider.get_parent().name),"up":h.position.y,"normal_up":h.normal.y}

func nearby_trunks(trunks: StaticBody3D, p: Vector3) -> Array:
	var result:=[]
	for child in trunks.get_children():
		var cs:=child as CollisionShape3D
		if not cs or not cs.shape is CylinderShape3D:continue
		var centre:=cs.global_position
		if Vector2(centre.x-p.x,centre.z-p.z).length()<.015:
			result.append({"bottom":centre.y-cs.shape.height*.5,"height":cs.shape.height,"radius":cs.shape.radius})
	return result

func inspect_tree(mesh: MeshInstance3D, trunks: StaticBody3D, canopies: Array) -> Dictionary:
	var pivot:=mesh.global_position
	var minimum:=INF
	var vertices:=PackedVector3Array()
	for surface in mesh.mesh.get_surface_count():
		var coords:PackedVector3Array=mesh.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
		for v in coords:
			var world:=mesh.global_transform*v
			minimum=minf(minimum,world.y)
			vertices.append(world)
	var unique:={}
	for pos in vertices:
		if pos.y<=minimum+.048:unique[pos.snapped(Vector3.ONE*.00001)]=pos
	var records:=[]
	var low:=INF
	var high:=-INF
	var earth:=true
	for pos: Vector3 in unique.values():
		var h:=floor_below(pos,trunks)
		earth=earth and str(h.get("owner","")).begins_with("COL_Outer500_Surface_")
		var difference:float=pos.y-h.up if h.has("up") else 999.
		low=minf(low,difference);high=maxf(high,difference)
		records.append({"base_enu":enu(pos),"contact":h,"root_minus_soil_m":difference})
	var readable:=DisplayServer.get_name()!="headless"
	var anchors:=0
	for patch: MultiMeshInstance3D in canopies:
		for i in patch.multimesh.instance_count:
			var at:Vector3=patch.global_transform*patch.multimesh.get_instance_transform(i).origin
			if at.distance_to(pivot)<.012:anchors+=1
	var solid:=nearby_trunks(trunks,pivot)
	var floor_hit:=floor_below(pivot,trunks)
	var upright:=solid.size()==1 and floor_hit.has("up") and absf(solid[0].bottom-float(floor_hit.up))<.018
	return {"name":mesh.name,"visible":mesh.is_visible_in_tree(),"visual_enu":enu(pivot),"soil":floor_hit,
		"root_samples":records,"max_root_minus_soil_m":high,"min_root_minus_soil_m":low,
		"trunk":solid,"canopy_patches":canopies.size(),"canopy_transforms_readable":readable,
		"distant_canopies_at_visual_base":anchors if readable else null,
		"pass":mesh.is_visible_in_tree() and earth and high<.006 and low>-.31 and upright and (anchors==1 or not readable)}

func verify() -> void:
	output=OS.get_environment("CQ_QA_DIR")
	scene=load("res://first_shift.tscn").instantiate()
	root.add_child(scene);current_scene=scene
	while not scene.get("gameplay"):await physics_frame
	await frames(16)
	var area:Node3D=scene.get_node("City/OuterDistrict500")
	var trunks:StaticBody3D=area.get_node("OuterDistrictTreeTrunks")
	var canopies:=area.find_children("Hillside_*","MultiMeshInstance3D",false,false)
	var plots:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/jiefang-public-02-24-25-26.json"))
	var trees:={}
	var flags:=[]
	var fixtures:=[]
	for name:String in NAMES:
		var plant:=area.find_child(name,true,false) as MeshInstance3D
		var result:=inspect_tree(plant,trunks,canopies)
		trees[name]=result
		check(name,result["pass"],{"roots":result.root_samples.size(),"highest":result.max_root_minus_soil_m,
			"canopies":result.distant_canopies_at_visual_base})
	for station:Array in plots.walks["24"]:
		var xyz:=Vector3(station[0],station[2],-float(station[1]))
		var actual:=floor_below(xyz,trunks)
		var supported:bool=actual.get("owner","")=="COL_Jiefang24_PublicFlags" and absf(actual.up-xyz.y)<.075
		flags.append({"station":station,"contact":actual,"pass":supported})
		check("24_original_flag_"+str(flags.size()),supported,actual)
	var fixture_file:=OS.get_environment("CQ_KERB_CHECK")
	if not fixture_file.is_empty():
		var reference:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(fixture_file))
		for item:Dictionary in reference["items"]:
			var ok:bool=item.footprint_over_road_m2<.00001
			var corners:=[]
			for corner:Dictionary in item.corners:
				var p:Array=corner.foot_enu
				var actual:=floor_below(Vector3(p[0],p[2],-float(p[1])),trunks)
				var gap:float=float(p[2])-float(actual.get("up",-900.))
				ok=ok and actual.get("owner","")==corner.new_owner and absf(actual.get("up",-900.)-corner.new_surface_up)<.018 and gap>-.095 and gap<.04
				corners.append({"foot_enu":p,"actual":actual,"foot_minus_surface_m":gap})
			fixtures.append({"type":item.type,"corners":corners,"pass":ok})
			check("24_"+str(item.type)+"_"+str(fixtures.size()),ok,corners)
	FileAccess.open(output.path_join("existing-street-margin.json"),FileAccess.WRITE).store_string(JSON.stringify({
		"engine":Engine.get_version_info().string,"scene":scene.scene_file_path,"trees":trees,"existing_24_walk":flags,
		"existing_24_posts_and_planters":fixtures,"checks":checks}," "))
	quit(2 if ever_failed else 0)
