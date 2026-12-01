extends "../../continuous_site_walk.gd"
## Follow the actual explorer from its normal published street entrance to the turnaround and back.
func site_plan() -> Dictionary:
	var data: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/district_500/acceptance-r061.json"))
	var upper := "--refresh-plot=binjiang-r061" in OS.get_cmdline_user_args()
	var id: String="binjiang-r061" if upper else "binjiang-r061-lower"
	var entry: Array=data.player_points[id]
	var route: Array=data.walk_route_enu
	if upper:
		route=[entry[0]]
		for p: Array in data.routes_enu.upper:
			if float(p[0])>123. and float(p[0])<176.:
				route.append(p)
	var first: Array=route[0]
	var last: Array=route[-1]
	var middle: Array=route[floori(float(route.size())*.5)]
	return {"id":id,"stations":route,"destination_y":last[2],
		"street_focus":entry[1],"destination_focus":[middle[0],middle[1],middle[2]+1.65],
		"site_focus":[middle[0],middle[1],middle[2]+1.65],"return_focus":[first[0],first[1],first[2]+1.65]}
