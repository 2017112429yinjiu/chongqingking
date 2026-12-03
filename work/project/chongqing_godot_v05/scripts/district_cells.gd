extends Node3D
## Threaded geometry cache for the 500 m district. Authored static bodies stay in the physics world.
const Asset := preload("res://scripts/district_cell_asset.gd")
const ARCHIVE := "res://assets/district_500/district-cells.zip"
const ROOT := "res://.cq_district_cells/"
const R002_BASE_MANIFEST := "87463e2fd3efac8d2c0c547bc5f325ee9b03c62c2135a9c968cb344a2b48fbfa"
const R002_PATCH := "res://assets/district_500/zhongxing-r002-cells.zip"
const R066_BASE_MANIFEST := "e5867fe9a54ee3e06bab78fb2c91a9c8c77618338d4921c41c92d795ac55e052"
const R066_PATCH := "res://assets/district_500/matijie-r066-cells.zip"
const SHOP_BASE_MANIFEST := "2d90154302b6c24a6c79aa2fd1fe0311d4275de13d1ae4e0f6da6940f8497014"
const SHOP_PATCH := "res://assets/district_500/liangting-shop-cells.zip"
const SIDEWALK_BASE_MANIFEST := "175b27b8499bd9377db4d5c12d65315e5c9df6b6559782ca7ee95aa7cf692b3b"
const SIDEWALK_PATCH := "res://assets/district_500/school-sidewalk-cells.zip"
const PODIUM09_BASE_MANIFEST := "3e86f949bde1a5f2dbeea06d4468ba3eef1643b068aa9044d8a9176b02af5b1a"
const PODIUM09_PATCH := "res://assets/district_500/podium09-cells.zip"
const CORNER10_BASE_MANIFEST := "16531bf566f466b7a6830f9911e703cc9226efbfe8ddf268f3fa5e2e24ef9547"
const CORNER10_PATCH := "res://assets/district_500/corner10-cells.zip"
const COURT_BASE_MANIFEST := "69f4c3ac72ca12db4204c2cb1dbf05136bdc9a0ad1eee08b1eea40b021d57e62"
const COURT_PATCH := "res://assets/district_500/school-court-cells.zip"
const GUOCO_LOW_BASE_MANIFEST := "c9772348a5b91343aea3838b6fbf309317a6c695a71a8f1914ef5fb3a0b6eb86"
const GUOCO_LOW_PATCH := "res://assets/district_500/guoco-low-street-cells.zip"
const DEC03_BASE_MANIFEST := "d560c67bde8f7abd03b40aad7cf0041cc7c49207e1f2ade3dd4e7d94d7ee625a"
const DEC03_PATCH := "res://assets/district_500/dec03-street-cells.zip"
const ONE_CAMPUS_BASE_MANIFEST := "e4fb8afce757e176d36887d5d02450aa78586b81896163eefda8fb37c99808f2"
const ONE_CAMPUS_PATCH := "res://assets/district_500/one-campus-cells.zip"
const HIGH_LIMIT := 5
const RESIDENT_LIMIT := 8
const LOAD_LIMIT := 2
const BYTE_LIMIT := 240 * 1024 * 1024
const ATTACH_PER_FRAME := 8
const ATTACH_BUDGET_US := 1800
var cells: Array = []
var active: Array = []
var pending := {}
var resident := {}
var high := {}
var preparing := {}
var initial_authored := {}
var streaming_started := false
var last_used := {}
var epoch := 0
var game: Node3D
var last_focus := Vector3.INF
var last_view := Basis.IDENTITY
var last_projection := Projection.IDENTITY
var last_camera: Camera3D
var last_cell := -1
var ranking: Array = []
const DISTANCE_BAND_M := 12.0
var hits := 0
var misses := 0
var evictions := 0
var errors: Array = []
var async_ms: Array = []
var peak_resident := 0
var peak_bytes := 0
var peak_attached := 0
var source_cells_reused := 0
var streamed_cells := 0

static func archive_path() -> String:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--qa-cell-archive="):
			return arg.trim_prefix("--qa-cell-archive=")
	return ARCHIVE

func install(scene: Node3D) -> bool:
	game=scene
	var archive := archive_path()
	if not FileAccess.file_exists(archive) or not ProjectSettings.load_resource_pack(archive,false):
		return false
	# The market moves in one baked cell. A newer full bake already owns its matching meshes.
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == R002_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(R002_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == R066_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(R066_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == SHOP_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(SHOP_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == SIDEWALK_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(SIDEWALK_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == PODIUM09_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(PODIUM09_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == CORNER10_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(CORNER10_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == COURT_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(COURT_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == GUOCO_LOW_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(GUOCO_LOW_PATCH,true):
			return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == DEC03_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(DEC03_PATCH,true):return false
	if archive == ARCHIVE and FileAccess.get_sha256(ROOT+"manifest.json") == ONE_CAMPUS_BASE_MANIFEST:
		if not ProjectSettings.load_resource_pack(ONE_CAMPUS_PATCH,true):return false
	var guide: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(ROOT+"manifest.json"))
	if guide.get("version",0)!=1 or guide.get("cells",[]).size()!=25:return false
	# Resolve all paths before changing a single mesh. An incompatible pack leaves authored art available.
	for spec: Dictionary in guide.cells:
		var instances: Array=[]
		var source_slots: Array[WeakRef] = []
		var render_bounds := AABB()
		for row: Array in spec.instances:
			var part:=scene.get_node_or_null(NodePath(row[0])) as MeshInstance3D
			if not part or not part.mesh:
				push_warning("District cell source path has changed: "+str(row[0]))
				return false
			var world_bounds := part.global_transform * part.get_aabb()
			render_bounds = world_bounds if instances.is_empty() else render_bounds.merge(world_bounds)
			var base: Array=[]
			var overrides: Array=[]
			for s in part.mesh.get_surface_count():
				base.append(part.mesh.surface_get_material(s))
				overrides.append(part.get_surface_override_material(s))
			var slot := int(row[1])
			if slot >= source_slots.size():source_slots.resize(slot+1)
			if not source_slots[slot]:source_slots[slot]=weakref(part.mesh)
			instances.append([part,slot,base,overrides])
		var proxy:=MeshInstance3D.new()
		proxy.name="FarCell%02d"%int(spec.id)
		add_child(proxy)
		if not spec.far_slots.is_empty():
			proxy.mesh=load(ROOT+"far%d.res"%int(spec.id)) as ArrayMesh
			if not proxy.mesh:return false
			for s in spec.far_slots.size():
				var ref: Array=spec.far_slots[s]
				var owner_part:=scene.get_node_or_null(NodePath(ref[0])) as MeshInstance3D
				if not owner_part:return false
				proxy.set_surface_override_material(s,owner_part.get_active_material(int(ref[1])))
		proxy.hide()
		cells.append({"id":int(spec.id),"nodes":instances,"proxy":proxy,"bytes":int(spec.geometry_bytes),
			"source_slots":source_slots,"bounds":render_bounds,"center":Vector2(-200+(int(spec.id)%5)*100,-200+floori(float(spec.id)/5)*100)})
	set_process(true)
	return true

func begin_streaming(camera: Camera3D) -> void:
	# Keep the first five cells visible at authored detail until their external meshes arrive.
	# This also covers the first game frame after launching straight at a service counter.
	request_focus(camera)
	for c: Dictionary in cells:
		if c.id in active:
			initial_authored[c.id] = true
			continue
		for item: Array in c.nodes:
			var part: MeshInstance3D = item[0]
			part.mesh = null
		c.proxy.show()
	streaming_started = true

static func frustum_class(bounds: AABB, planes: Array[Plane]) -> int:
	# Godot frustum normals point outward. Project a box onto each normal to
	# test its nearest and furthest corners without discarding edge crossings.
	var middle := bounds.get_center()
	var half_size := bounds.size * 0.5
	var state := 0  # enclosed, intersecting, outside
	for plane: Plane in planes:
		var radius := plane.normal.abs().dot(half_size)
		var center_distance := plane.distance_to(middle)
		if center_distance > radius + 0.0001:
			return 2
		if center_distance + radius > 0.0001:
			state = 1
	return state

static func occupied_cell(point: Vector3) -> int:
	return clampi(floori((point.x+250.0)/100.0),0,4)+5*clampi(floori((-point.z+250.0)/100.0),0,4)

static func ranks_before(a: Dictionary, b: Dictionary) -> bool:
	if a.band != b.band:return a.band < b.band
	if a.visibility != b.visibility:return a.visibility < b.visibility
	if absf(a.m-b.m) > 0.00001:return a.m < b.m
	return a.id < b.id

func request_focus(camera: Camera3D) -> void:
	var transform := camera.get_camera_transform()
	var point := transform.origin
	var position_en := Vector2(point.x,-point.z)
	var planes := camera.get_frustum()
	ranking = []
	for cell: Dictionary in cells:
		var difference: Vector2 = cell.center-position_en
		var metres := (difference.abs()-Vector2(50,50)).max(Vector2.ZERO).length()
		# Touching cells stay sharp on either side of an edge. Within a ring of
		# comparable physical distances, favour visible authored geometry.
		var band := -1 if metres < 0.001 else floori(metres/DISTANCE_BAND_M)
		ranking.append({"id":cell.id,"m":metres,"band":band,"visibility":frustum_class(cell.bounds,planes)})
	ranking.sort_custom(ranks_before)
	var next: Array=[]
	for i in HIGH_LIMIT:next.append(int(ranking[i].id))
	epoch+=1
	for id: int in initial_authored.keys():
		if id not in next:release_high(id)
	for id: int in high.keys():
		if id not in next:release_high(id)
	for id: int in preparing.keys():
		if id not in next:release_high(id)
	for id: int in next:
		if id not in active:
			if resident.has(id):hits+=1
			else:misses+=1
		last_used[id]=epoch
	active=next
	last_focus=point
	last_view=transform.basis
	last_projection=camera.get_camera_projection()
	last_camera=camera
	last_cell=occupied_cell(point)

func release_high(id:int) -> void:
	var c: Dictionary=cells[id]
	c.proxy.show()
	for item: Array in c.nodes:
		var part: MeshInstance3D=item[0]
		part.mesh=null
		part.show()
	high.erase(id)
	preparing.erase(id)
	initial_authored.erase(id)

func resident_bytes() -> int:
	var n:=0
	for id: int in resident:n+=int(cells[id].bytes)
	return n

func trim_cache(incoming:int=0, extra:int=0) -> bool:
	while resident.size()+extra>RESIDENT_LIMIT or resident_bytes()+incoming>BYTE_LIMIT:
		var candidate:=-1
		for id: int in resident:
			if id in active or preparing.has(id):continue
			if candidate<0 or int(last_used.get(id,0))<int(last_used.get(candidate,0)):candidate=id
		if candidate<0:return false
		resident.erase(candidate)
		evictions+=1
	return true

# PackedScene resources and shared meshes can survive detaching the visible instances.
# Reuse an entire surviving cell without uploading the same vertex buffers twice.
func surviving_cell(c: Dictionary) -> Asset:
	var asset := Asset.new()
	for ref: WeakRef in c.source_slots:
		var mesh := ref.get_ref() as ArrayMesh
		if not mesh:return null
		asset.meshes.append(mesh)
	return asset

func tick_cache() -> void:
	for id: int in pending.keys():
		var path:=ROOT+"near%d.res"%id
		var status:=ResourceLoader.load_threaded_get_status(path)
		if status==ResourceLoader.THREAD_LOAD_IN_PROGRESS:continue
		if status==ResourceLoader.THREAD_LOAD_LOADED:
			var loaded:=ResourceLoader.load_threaded_get(path) as Asset
			if loaded and trim_cache(cells[id].bytes,1):
				resident[id]=loaded
				async_ms.append([id,(Time.get_ticks_usec()-int(pending[id]))*.001])
		else:errors.append([id,int(status)])
		pending.erase(id)
	for id: int in active:
		if resident.has(id) or pending.has(id) or pending.size()>=LOAD_LIMIT:continue
		var keep := surviving_cell(cells[id])
		if keep and trim_cache(cells[id].bytes,1):
			resident[id]=keep
			source_cells_reused+=1
			continue
		var path := ROOT + "near%d.res" % id
		# The headless dummy renderer can create the same mesh RID from two loader threads.
		# Load one missing cell on the main thread, then attach it with the usual budget.
		if DisplayServer.get_name() == "headless":
			var started := Time.get_ticks_usec()
			var loaded := ResourceLoader.load(path, "Resource") as Asset
			if loaded == null:
				errors.append([id, ERR_CANT_OPEN])
			elif trim_cache(cells[id].bytes, 1):
				resident[id] = loaded
				async_ms.append([id, (Time.get_ticks_usec() - started) * 0.001])
				streamed_cells += 1
			break
		var result:=ResourceLoader.load_threaded_request(path,"Resource",false)
		if result==OK:
			pending[id]=Time.get_ticks_usec()
			streamed_cells+=1
		else:errors.append([id,int(result)])
	var attached:=0
	var start:=Time.get_ticks_usec()
	for id: int in active:
		if high.has(id) or not resident.has(id):continue
		var c: Dictionary=cells[id]
		var index:=int(preparing.get(id,0))
		var source: Asset=resident[id]
		while index<c.nodes.size() and attached<ATTACH_PER_FRAME and (attached==0 or Time.get_ticks_usec()-start<ATTACH_BUDGET_US):
			var item: Array=c.nodes[index]
			var part: MeshInstance3D=item[0]
			var mesh := (c.source_slots[item[1]] as WeakRef).get_ref() as ArrayMesh
			if not mesh:mesh=source.meshes[item[1]]
			if not initial_authored.has(id):part.hide()
			if part.mesh!=mesh:part.mesh=mesh
			for s in mesh.get_surface_count():
				if mesh.surface_get_material(s)!=item[2][s]:mesh.surface_set_material(s,item[2][s])
				if item[3][s]:part.set_surface_override_material(s,item[3][s])
			index+=1
			attached+=1
		if index==c.nodes.size():
			for item: Array in c.nodes:item[0].show()
			c.proxy.hide()
			high[id]=true
			initial_authored.erase(id)
			preparing.erase(id)
		else:preparing[id]=index
		if attached>=ATTACH_PER_FRAME or Time.get_ticks_usec()-start>=ATTACH_BUDGET_US:break
	peak_resident=maxi(peak_resident,resident.size())
	peak_bytes=maxi(peak_bytes,resident_bytes())
	peak_attached=maxi(peak_attached,attached)

func _process(_delta:float)->void:
	if cells.size()!=25 or not is_instance_valid(game):return
	var camera:=game.get_viewport().get_camera_3d()
	if not camera:return
	var view := camera.get_camera_transform()
	if not streaming_started:
		begin_streaming(camera)
	elif camera!=last_camera or occupied_cell(view.origin)!=last_cell or view.origin.distance_squared_to(last_focus)>16.0 or view.basis.z.dot(last_view.z)<0.996 or view.basis.y.dot(last_view.y)<0.996 or camera.get_camera_projection()!=last_projection:
		request_focus(camera)
	tick_cache()

func snapshot() -> Dictionary:
	return {"high":high.keys(),"wanted":active.duplicate(),"resident":resident.keys(),"pending":pending.keys(),
		"ranking":ranking.duplicate(true),"cache_hits":hits,"cache_misses":misses,"evictions":evictions,"resident_geometry_estimate_bytes":resident_bytes(),
		"source_cells_reused":source_cells_reused,"streamed_cells":streamed_cells,
		"peak_bytes":peak_bytes,"peak_resident":peak_resident,"peak_high_limit":HIGH_LIMIT,
		"peak_attached_in_frame":peak_attached,"loads_ms":async_ms.duplicate(),"errors":errors.duplicate()}
