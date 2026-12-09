extends Node3D

const MODEL := preload("res://store_cat.glb")
var legs: Array[Node3D] = []
var tail: Node3D
var head: Node3D
var previous := Vector3.ZERO
var stride := 0.0
var gait := 0.0
var idle := 0.0

func _ready() -> void:
	var model := MODEL.instantiate()
	add_child(model)
	for part in ["ForeLeft","HindRight","ForeRight","HindLeft"]:
		legs.append(model.find_child(part,true,false))
	tail=model.find_child("RingTail",true,false)
	head=model.find_child("CatHead",true,false)
	previous=global_position

func _process(delta: float) -> void:
	var travel:=global_position-previous
	previous=global_position
	var distance:=Vector2(travel.x,travel.z).length()
	var moving:=distance>.001 and distance<.85
	gait=move_toward(gait,1.0 if moving else 0.0,delta*10)
	if moving: stride=fmod(stride+distance*11,TAU)
	idle=fmod(idle+delta*2.2,TAU)
	for i in legs.size():
		legs[i].rotation.x=sin(stride)*gait*(.48 if i<2 else -.48)
	tail.rotation.z=.14*sin(idle)+.12*gait*sin(stride)
	head.rotation.x=.048*gait*cos(stride*2)+.014*sin(idle)
