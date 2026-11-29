extends "../../continuous_site_walk.gd"
## Start on the registered public footway, stop beyond the mapped merge and turn back.
func site_plan() -> Dictionary:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/east-road-seam-09b.json"))
	var points: Array = plan.footway_stations_enu
	var stations := []
	for p: Array in points:
		stations.append(p.slice(0,2))
	return {"stations":stations,"id":"core_to_jiefang_footway","street_focus":points[3],
		"destination_y":points[-1][2],"return_focus":points[-4]}
