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
	elif "--r061-west-join-walk" in OS.get_cmdline_user_args():
		# Leave the published lower spawn on foot and cross the E58 threshold in both directions.
		# The three western stations are the same first-shift physical probes used by rides.gd.
		route = [entry[0]]
		var western_stations: Array = data.routes_enu.lower.duplicate()
		western_stations.reverse()
		for station: Array in western_stations:
			if float(station[0]) < float(entry[0][0]):
				route.append(station)
		route.append_array([[59.0, -185.77032, -5.72976], [55.0, -185.33371, -5.75446],
			[52.0, -185.00626, -5.65654]])
		id = "binjiang-r061-west-join"
	var first: Array=route[0]
	var last: Array=route[-1]
	var middle: Array=route[floori(float(route.size())*.5)]
	return {"id":id,"stations":route,"destination_y":last[2],
		"street_focus":entry[1],"destination_focus":[middle[0],middle[1],middle[2]+1.65],
		"site_focus":[middle[0],middle[1],middle[2]+1.65],"return_focus":[first[0],first[1],first[2]+1.65]}
