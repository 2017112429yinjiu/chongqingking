extends "rides.gd"
## Observe the articulated wheels and actual collider without changing the route or the inputs.
var wheel_frames: Array = []
var leg_index := 0

func position_enh(p: Vector3) -> Array:
	return [p.x, -p.z, p.y]

func axle(wheel: Node3D) -> Dictionary:
	var p := wheel.global_position
	var bed := support(p, .15, 1.6)
	return {"centre_enu": position_enh(p), "floor": bed,
		"height_above_bed": p.y - float(bed.y) if bed.has("y") else null}

func observe_wheels() -> void:
	var p: Vector3 = bike.global_position
	var contacts: Array = []
	for index in bike.get_slide_collision_count():
		var hit: KinematicCollision3D = bike.get_slide_collision(index)
		contacts.append({"body":str(hit.get_collider().get_parent().name), "enu":position_enh(hit.get_position()),
			"normal_enu":position_enh(hit.get_normal())})
	wheel_frames.append({"position":position_enh(p), "on_floor":bike.is_on_floor(), "contacts":contacts,
		"front":axle(bike.articulation.front_wheel), "rear":axle(bike.articulation.rear_wheel),
		"velocity":position_enh(bike.velocity), "obstacle":bike.last_obstacle.duplicate(true)})

func drive(points: Array, allowed: Array, _trace_merge := false, max_ticks := 1800) -> Dictionary:
	var leg := leg_index
	leg_index += 1
	wheel_frames = []
	physics_frame.connect(observe_wheels)
	var measured := await super.drive(points, allowed, true, max_ticks)
	physics_frame.disconnect(observe_wheels)
	# The parent settles for 22 ticks before taking input, then rests for 28 on exit.
	var file := FileAccess.open(output.path_join("wheels-%s.json" % ["upper-out","upper-back","lower-out","lower-back"][leg]), FileAccess.WRITE)
	file.store_string(JSON.stringify({"pre_settle":22,"post_settle":28,"route":points,"allowed":allowed,
		"frames":wheel_frames,"unsupported_input_ticks":measured.merge_frames}))
	return measured
