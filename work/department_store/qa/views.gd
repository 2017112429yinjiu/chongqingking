extends SceneTree


func _initialize() -> void:
	call_deferred("capture")


func capture() -> void:
	var output := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(output)
	change_scene_to_file("res://walk.tscn")
	await scene_changed
	current_scene.get_node("HUD").hide()
	var camera := Camera3D.new()
	current_scene.add_child(camera)
	camera.current = true
	camera.fov = 72
	var views := [
		["01_duty",Vector3(-21.25,1.63,10.85),Vector3(-26,1.45,7.4)],
		["02_goods",Vector3(-19.1,1.63,10.1),Vector3(-1.0,2.4,2.8)],
		["03_receiving",Vector3(19.9,1.63,6.15),Vector3(17.9,1.2,10.2)],
		["04_service",Vector3(27.9,1.63,-2.05),Vector3(24.1,1.55,-6.7)],
		["05_high_door",Vector3(-29.65,5.83,-7.55),Vector3(-25.5,5.48,-10.45)],
		["06_tea",Vector3(4.6,5.83,-4.00),Vector3(-3.6,5.26,-8.25)],
		["07_water",Vector3(16.05,5.83,8.1),Vector3(18.65,5.19,10.65)],
		["08_gallery",Vector3(6.65,5.83,1.22),Vector3(-3.6,2.99,7.7)],
		["09_low_exterior",Vector3(-36,10.6,38),Vector3(-4,3.9,4.8)],
		["10_high_exterior",Vector3(-41,13,-32),Vector3(-11,4.9,-7)],
		["11_duty_joint_hall",Vector3(-22.95,1.63,10.55),Vector3(-24.84,1.17,11.77)],
		["12_duty_joint_inside",Vector3(-26.60,1.63,10.40),Vector3(-24.84,1.17,11.77)],
		["13_west_gallery_end",Vector3(-21.2,5.83,10.32),Vector3(-20,5.12,11.92)],
		["14_east_gallery_end",Vector3(11.15,5.83,10.42),Vector3(10,5.14,11.92)],
		["15_inside_counter",Vector3(-13.52,1.23,10.0),Vector3(-15.0,.59,8.5)],
		["16_delivery_bays",Vector3(21,1.63,6.45),Vector3(16.4,1.0,3.95)],
		["17_gallery_wall",Vector3(7.45,5.83,.95),Vector3(1.6,4.85,-2.4)],
		["18_housewares",Vector3(-17.6,1.63,-1.9),Vector3(-7,1.1,-6.6)],
		["19_dispatch",Vector3(24.3,1.63,5.85),Vector3(28.4,.97,3.45)],
		["20_tea_stock",Vector3(13.7,5.83,7.9),Vector3(16.9,5.12,4.65)],
		["21_weighing",Vector3(19.02,1.63,7.36),Vector3(16.87,.52,9.52)],
		["22_packing",Vector3(27.15,1.63,-1.62),Vector3(29.16,.29,-3.22)],
		["23_umbrella",Vector3(-28.46,1.63,3.70),Vector3(-30.55,.31,2.32)],
		["24_tea_break",Vector3(-5.75,5.83,-3.30),Vector3(-7.04,4.88,-4.90)],
		["25_drying_floor",Vector3(16.17,5.83,7.73),Vector3(17.82,4.54,10.35)],
		["26_sales_counter",Vector3(-12.85,1.63,6.42),Vector3(-14.89,.38,8.22)],
		["27_piece_goods",Vector3(-11.08,1.63,3.42),Vector3(-12.93,1.30,.68)],
		["28_wireless",Vector3(5.53,1.63,2.98),Vector3(1.72,1.30,.49)],
		["29_goods_inwards",Vector3(15.23,1.63,-1.78),Vector3(18.45,1.49,-5.25)],
		["30_gallery_bar",Vector3(-21.72,5.83,7.05),Vector3(-24.92,5.56,2.85)],
		["31_window_seats",Vector3(10.98,5.83,-4.86),Vector3(15.29,5.29,-9.03)],
		["32_left_luggage",Vector3(-24.69,1.63,1.37),Vector3(-28.39,1.22,4.27)],
		["33_sewing",Vector3(-7.69,1.63,9.77),Vector3(-10.67,1.03,10.91)],
		["34_counter_seating",Vector3(-22.16,5.83,6.25),Vector3(-26.12,5.05,3.86)],
		["35_window_tea",Vector3(11.44,5.83,-2.26),Vector3(16.48,5.04,-6.10)],
		["36_copper_kettles",Vector3(-28.48,5.83,6.56),Vector3(-30.81,5.28,8.72)],
		["37_tea_service",Vector3(19.91,5.83,-6.82),Vector3(16.94,5.21,-3.87)],
		["38_booth_tables",Vector3(16.00,5.83,-7.78),Vector3(16.01,4.99,-4.70)],
		["39_west_booth_tea",Vector3(-28.84,5.83,10.66),Vector3(-25.68,5.06,8.25)],
		["40_cloth_service",Vector3(-9.85,1.63,3.28),Vector3(-13.1,1.04,1.12)],
		["41_appliance_service",Vector3(5.28,1.63,3.25),Vector3(1.63,1.10,.95)],
		["42_incoming_west",Vector3(20.68,1.63,-.86),Vector3(17.25,1.15,-4.42)],
		["43_incoming_east",Vector3(26.49,1.63,-1.52),Vector3(29.02,1.19,-5.84)],
		["44_entrance_green",Vector3(-21.67,1.63,7.35),Vector3(-18.9,.66,10.79)],
		["45_enamel_stock",Vector3(-9.9,1.63,-.97),Vector3(-9.0,.67,-3.49)],
		["46_tea_refill",Vector3(13.92,5.83,7.93),Vector3(15.0,4.98,5.38)],
		["47_service_delivery",Vector3(26.1,5.83,.42),Vector3(29.13,4.92,-.67)],
		["48_checkout_bin",Vector3(4.31,1.63,9.58),Vector3(3.48,.61,11.26)],
		["49_clock_department",Vector3(-20.7,10.03,-2.24),Vector3(-15.75,9.72,-8.6)],
		["50_periodicals",Vector3(-9.65,10.03,3.83),Vector3(-1.2,9.57,-3.09)],
		["51_luggage",Vector3(20.45,10.03,-1.69),Vector3(14.25,9.65,-7.43)],
		["52_umbrella",Vector3(20.26,10.03,3.59),Vector3(16.94,9.43,.78)],
		["53_ground_goods",Vector3(6.49,1.63,-4.63),Vector3(9.51,1.03,-8.34)],
		["54_upstairs_papers",Vector3(15.49,5.83,2.95),Vector3(19.42,5.23,1.72)],
		["55_clock_showroom",Vector3(-19.72,10.03,3.87),Vector3(-15.7,9.70,.54)],
		["56_repair_tools",Vector3(-17.04,10.03,-2.85),Vector3(-17.68,9.64,-5.52)],
		["57_magazine_bins",Vector3(-8.28,10.03,-1.64),Vector3(-5.99,9.10,-4.23)],
		["58_luggage_scale",Vector3(18.51,10.03,-1.76),Vector3(16.09,9.24,-5.13)],
		["59_window_trunks",Vector3(10.81,10.03,9.28),Vector3(14.22,9.17,6.96)],
		["60_umbrella_display",Vector3(18.23,10.03,3.11),Vector3(16.84,9.26,.76)],
	]
	var saved := 0
	for view: Array in views:
		var number := int(str(view[0]).left(2))
		if "--ground-stock-views" in OS.get_cmdline_user_args() and (number<40 or number>43):
			continue
		if "--disguise-views" in OS.get_cmdline_user_args() and (number<44 or number>48):
			continue
		if "--market-views" in OS.get_cmdline_user_args() and (number<49 or number>54):
			continue
		if "--merch-views" in OS.get_cmdline_user_args() and number<55:
			continue
		camera.fov = 52 if "exterior" in str(view[0]) else 66
		camera.position = view[1]
		camera.look_at(view[2])
		for i in range(5):
			await RenderingServer.frame_post_draw
		var path := output.path_join(str(view[0])+".jpg")
		if root.get_texture().get_image().save_jpg(path,.92) != OK:
			quit(1)
			return
		saved+=1
	print("Saved ",saved," engine views in ",output)
	quit()
