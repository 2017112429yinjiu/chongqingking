extends RefCounted

const Ink=preload("res://body_ink.gd")
const THEME_COUNT:=3
const SLOT_COUNT:=6
const DEFAULT_NAMES:=["营业厅","茶庄","钟表行"]
# Initial samples follow the building finishes. Each stored well is editable.
const TEA_SWATCHES: Array[Color]=[Color("#654638"),Color("#d2c3a0"),Color("#637252"),Color("#916942"),Color("#733f38"),Color("#333c34")]
const CLOCK_SWATCHES: Array[Color]=[Color("#334b4d"),Color("#bc9b62"),Color("#e2d8bd"),Color("#594941"),Color("#858b83"),Color("#263539")]
var directory: String
var books: Array[Dictionary]=[]
var current:=0

func _init(folder: String="user://paint/department_store") -> void:
	directory=folder
	for book in THEME_COUNT:
		var slots: Array[PackedFloat32Array]=[]
		var initial: Array=[Ink.PALETTE,TEA_SWATCHES,CLOCK_SWATCHES][book]
		for color: Color in initial:
			slots.append(PackedFloat32Array([color.h,color.s,color.v,1,Ink.DEFAULT_FINISH.x,Ink.DEFAULT_FINISH.y,0]))
		books.append({"name":DEFAULT_NAMES[book],"active":0,"slots":slots})
		restore(book)
	var latest:=ConfigFile.new()
	if latest.load(directory.path_join("last.cfg"))==OK:
		var index=latest.get_value("palette","book",0)
		if index is int and index>=0 and index<THEME_COUNT: current=index

func path(book: int) -> String:
	return directory.path_join("theme_%d.json" % book)

func equipped() -> PackedFloat32Array:
	return books[current].slots[books[current].active]

func set_swatch(values: PackedFloat32Array) -> void:
	books[current].slots[books[current].active]=values.duplicate()

static func pigment(values: PackedFloat32Array) -> Color:
	return Color.from_hsv(values[0],values[1],values[2],values[3])

func save_book() -> Error:
	var result:=DirAccess.make_dir_recursive_absolute(directory)
	if result!=OK: return result
	var b:=books[current]
	var rows: Array=[]
	for row in b.slots: rows.append(Array(row))
	var target:=path(current)
	var temporary:=target+".%d.tmp" % OS.get_process_id()
	var file:=FileAccess.open(temporary,FileAccess.WRITE)
	if not file: return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version":1,"name":b.name,"active":b.active,"slots":rows}))
	file.flush()
	result=file.get_error()
	file.close()
	if result==OK: result=DirAccess.rename_absolute(temporary,target)
	if result!=OK:
		DirAccess.remove_absolute(temporary)
		return result
	var latest:=ConfigFile.new()
	latest.set_value("palette","book",current)
	return latest.save(directory.path_join("last.cfg"))

func restore(book: int) -> bool:
	var target:=path(book)
	if not FileAccess.file_exists(target): return false
	var record=JSON.parse_string(FileAccess.get_file_as_string(target))
	if not record is Dictionary or record.get("version")!=1 or not record.get("name") is String: return false
	var rows=record.get("slots")
	if not rows is Array or rows.size()!=SLOT_COUNT: return false
	var slots: Array[PackedFloat32Array]=[]
	for row in rows:
		if not row is Array or row.size()!=7: return false
		for v in row:
			if not (v is float or v is int) or not is_finite(v) or v<0 or v>1: return false
		slots.append(PackedFloat32Array(row))
	var active=record.get("active")
	if not (active is float or active is int) or active!=int(active) or active<0 or active>=SLOT_COUNT: return false
	books[book]={"name":record.name.strip_edges().left(16),"slots":slots,"active":int(active)}
	return true
