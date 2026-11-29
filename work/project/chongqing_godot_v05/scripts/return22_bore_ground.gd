extends RefCounted

# Preserve the road median north of the mouth. In the last eleven metres of
# the central pavement the original terrain descends through the fitted bore.
static func height_at(p: Vector3, route: Array) -> float:
	if p.z <= 89.6 or p.z > 100.04 or absf(p.x+39.) >= 11.6:
		return p.y
	var deck := Vector3.ZERO
	for i in range(1,route.size()):
		var a: Array=route[i-1]
		var b: Array=route[i]
		if a[0]<-55. or -float(a[1])>p.z or -float(b[1])<p.z:continue
		var f := inverse_lerp(-float(a[1]),-float(b[1]),p.z)
		deck=Vector3(lerpf(a[0],b[0],f),lerpf(a[2],b[2],f),p.z)
		break
	if deck==Vector3.ZERO:return p.y
	var width := absf(p.x-deck.x)
	var blend := (1.-smoothstep(3.88,10.8,width))*smoothstep(89.60,93.60,p.z)
	return lerpf(p.y,maxf(p.y,deck.y+5.56),blend)

static func install(city: Node3D, route_file: String) -> void:
	var pavement := city.get_node("COL_Terrain_200m_pavement") as MeshInstance3D
	var route: Array=JSON.parse_string(FileAccess.get_file_as_string(route_file)).centreline_enu
	var original := pavement.mesh as ArrayMesh
	var surfaces: Array=original.get("_surfaces").duplicate()
	var changed := 0
	for i in original.get_surface_count():
		var arrays := original.surface_get_arrays(i)
		var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var edits := 0
		for index in vertices.size():
			var v:=vertices[index]
			if v.z<89.6 or v.z>100.04 or absf(v.x+39.)>11.6:continue
			var h:=height_at(v,route)
			if h<=v.y+.0001:continue
			var normal:=normals[index]
			var dx:=-normal.x/maxf(.15,normal.y)
			var dz:=-normal.z/maxf(.15,normal.y)
			var east:=height_at(v+Vector3(.05,dx*.05,0),route)-height_at(v-Vector3(.05,dx*.05,0),route)
			var south:=height_at(v+Vector3(0,dz*.05,.05),route)-height_at(v-Vector3(0,dz*.05,.05),route)
			normals[index]=Vector3(-east/.1,1.,-south/.1).normalized()
			vertices[index]=Vector3(v.x,h,v.z)
			edits+=1
		if edits==0:continue
		changed+=edits
		arrays[Mesh.ARRAY_VERTEX]=vertices
		arrays[Mesh.ARRAY_NORMAL]=normals
		var updated:=ArrayMesh.new()
		updated.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		var surface: Dictionary=updated.get("_surfaces")[0]
		for key in ["lods","name","material"]:
			if surfaces[i].has(key):surface[key]=surfaces[i][key]
		surfaces[i]=surface
	var fitted:=ArrayMesh.new()
	fitted.set("_surfaces",surfaces)
	pavement.mesh=fitted
	pavement.set_meta("registered_bore_overburden_vertices",changed)
