extends RefCounted

const Actor = preload("res://shop_actor.gd")
const SETTINGS = preload("res://nearby_score.json")
static var radius: float=SETTINGS.data.radius_m
static var height_limit: float=SETTINGS.data.max_height_difference_m
static var meters_per_point: float=SETTINGS.data.meters_per_point
const SIGHT_HEIGHT := Vector3.UP * 0.35
const SCENERY_LAYER := 1

## Called on the host after movement. Multiple opponents qualify the same stride only once.
static func record(actor: Actor, participants: Dictionary, space: PhysicsDirectSpaceState3D) -> void:
	var travel := Vector2(actor.step_motion.x,actor.step_motion.z).length()
	if travel<=0.001 or actor.locked or actor.hp<=0: return
	for other: Actor in participants.values():
		if actor.hunter==other.hunter or other.hp<=0: continue
		var offset := other.position-actor.position
		if absf(offset.y)>height_limit or offset.length_squared()>radius*radius: continue
		var sight := PhysicsRayQueryParameters3D.create(actor.position+SIGHT_HEIGHT,other.position+SIGHT_HEIGHT,SCENERY_LAYER)
		if not space.intersect_ray(sight).is_empty(): continue
		actor.close_distance+=travel
		var earned:=floori(actor.close_distance/meters_per_point)
		actor.close_points+=earned
		actor.close_distance-=earned*meters_per_point
		return
