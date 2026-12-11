extends SceneTree

const Score=preload("res://nearby_score.gd")
const Actor=preload("res://shop_actor.gd")
var actors: Dictionary={}
var scene:=Node3D.new()
var report: Dictionary={}
var mover: Actor
var opponent: Actor

func _initialize() -> void: call_deferred("run")

func player(id: int, hunter: bool) -> Actor:
	var actor:=Actor.new()
	scene.add_child(actor)
	actor.setup(id,{})
	actor.hunter=hunter
	actors[id]=actor
	return actor

func stride() -> void:
	Score.record(mover,actors,scene.get_world_3d().direct_space_state)

func sample(name_: String, meters: float, height: float, expected: int) -> void:
	opponent.position=Vector3(meters,height,0)
	mover.close_points=0
	mover.close_distance=0
	mover.step_motion=Vector3(4,0,0)
	stride()
	report[name_]=mover.close_points==expected

func run() -> void:
	root.add_child(scene)
	mover=player(1,true)
	opponent=player(2,false)
	await physics_frame
	sample("newly eligible at nine meters",9,0,1)
	sample("ten meter boundary included",10,0,1)
	sample("just outside radius excluded",10.01,0,0)
	sample("height limit included",8,1.8,1)
	sample("different elevation excluded",8,1.81,0)
	mover.hunter=false
	opponent.hunter=true
	sample("hider also earns",9,0,1)
	opponent.hp=0
	sample("eliminated opponent excluded",9,0,0)
	opponent.hp=60
	opponent.hunter=false
	sample("teammate excluded",9,0,0)
	opponent.hunter=true
	mover.locked=true
	sample("settled body excluded",9,0,0)
	mover.locked=false
	var another:=player(3,true)
	another.position=Vector3(7,0,0)
	sample("two opponents count once",9,0,1)
	mover.step_motion=Vector3(0,3,0)
	stride()
	report["vertical movement earns nothing"]=mover.close_points==1 and mover.close_distance==0
	mover.close_points=0
	mover.step_motion=Vector3(2.25,0,0)
	stride()
	stride()
	report["partial strides carry into a single point"]=mover.close_points==1 and is_equal_approx(mover.close_distance,.5)
	var wall:=StaticBody3D.new()
	wall.position=Vector3(3,1,0)
	var collider:=CollisionShape3D.new()
	var box:=BoxShape3D.new()
	box.size=Vector3(.2,3,2)
	collider.shape=box
	wall.add_child(collider)
	scene.add_child(wall)
	await physics_frame
	await physics_frame
	sample("both enemies behind partition",9,0,0)
	var out:=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	FileAccess.open(out.path_join("proximity.json"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print(report)
	scene.queue_free()
	await process_frame
	quit(1 if false in report.values() else 0)
