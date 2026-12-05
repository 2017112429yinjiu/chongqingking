extends SceneTree

func _initialize():
	var out := FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	out.store_line(Engine.get_license_text())
	for component in Engine.get_copyright_info():
		out.store_line("\n"+component.name)
		for detail in component.parts:
			out.store_line("\n".join(detail.copyright))
			out.store_line(detail.license)
	var licenses := Engine.get_license_info()
	for license_name in licenses:
		out.store_line("\n"+license_name+"\n"+licenses[license_name])
	out.close()
	quit()
