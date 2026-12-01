extends RefCounted
## Keep the registered residential towers in place. The older public market front, its usable hall and stock share one frame.
const PLAN := "res://assets/district_500/zhongxing-r002.json"

static func frame(plan: Dictionary) -> Transform3D:
	var axis: Array = plan.facade_axis_en
	var north := Vector3(axis[0],0.,-float(axis[1])).normalized()
	var basis := Basis(Vector3(-north.z,0.,north.x),Vector3.UP,-north)
	var old: Array = plan.original_bay_en
	var anchor: Array = plan.join_to_arcade_en
	var origin := Vector3(anchor[0],plan.hall_vertical_offset_m,-float(anchor[1]))
	return Transform3D(basis,origin-basis*Vector3(old[0],0.,-float(old[1])))

static func position(enu: Array, adjustment: Transform3D) -> Array:
	var p := adjustment*Vector3(enu[0],enu[2] if enu.size()>2 else 0.,-float(enu[1]))
	return [p.x,-p.z,p.y] if enu.size()>2 else [p.x,-p.z]

static func orient_parts(group: Node3D, names: Array, adjustment: Transform3D) -> void:
	for name_in_group: String in names:
		if name_in_group in ["Huihuigou_Registered_Tower_Outlines","Huihuigou_Recessed_Balconies"]:
			continue
		var part := group.find_child(name_in_group,true,false) as Node3D
		if part != null:
			part.transform=adjustment*part.transform

static func visit_plan(plan: Dictionary, adjustment: Transform3D) -> Dictionary:
	var transformed := plan.duplicate(true)
	for path_key in ["route_east_north","side_route_east_north"]:
		var points := []
		for p: Array in plan[path_key]:
			points.append(position(p,adjustment))
		# The old fixture started on the transit bay after registration. Enter from the public flags.
		if not adjustment.is_equal_approx(Transform3D.IDENTITY):
			points[0]=position([218.80,184.50],adjustment)
		transformed[path_key]=points
	for key in ["street_eye_target_east_north_up","return_eye_target_east_north_up"]:
		transformed[key]=position(plan[key],adjustment)
	for key in ["inside_eye_east_north_up","inside_target_east_north_up","threshold_eye_east_north_up","threshold_target_east_north_up"]:
		transformed.interior_art[key]=position(plan.interior_art[key],adjustment)
	transformed.hall_floor_m+=adjustment.origin.y
	transformed.side_landing_floor_m+=adjustment.origin.y
	return transformed
