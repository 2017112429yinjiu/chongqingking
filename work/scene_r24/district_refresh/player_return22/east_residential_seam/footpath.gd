extends "../../continuous_site_walk.gd"
## Follow the public mapped footpath across the residential road and return on foot.
func site_plan() -> Dictionary:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/residential-734116595.json"))
	var points: Array = plan.footpath_crossing
	var stations := []
	for p: Array in points:
		stations.append(p.slice(0,2))
	var inward: Array = points[4].duplicate()
	var outward: Array = points[3].duplicate()
	inward[2] += 1.30
	outward[2] += 1.30
	return {"stations":stations,"id":"residential734_public_footpath","street_focus":inward,
		"destination_y":points[-1][2],"return_focus":outward}
