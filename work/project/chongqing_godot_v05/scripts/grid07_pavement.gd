extends RefCounted
## Match the continuous gravel verge to its adjacent original material, on one core pavement surface.
static func install(city: Node3D) -> void:
	var paving := city.get_node("COL_Terrain_200m_pavement") as MeshInstance3D
	var soil := city.get_node("COL_Terrain_200m_gravel_ground") as MeshInstance3D
	var gravel := soil.get_active_material(0) as BaseMaterial3D
	assert(gravel and gravel.albedo_texture, "Missing original gravel material")
	for i in paving.mesh.get_surface_count():
		var original := paving.get_active_material(i) as ShaderMaterial
		if not original or original.resource_name != "R19_CQ03_PBR_pavement":
			continue
		var local := ShaderMaterial.new()
		local.shader = preload("res://shaders/grid07_pavement.gdshader")
		local.resource_name = "Original paving with the southern gravel verge"
		for info: Dictionary in original.shader.get_shader_uniform_list():
			var value = original.get_shader_parameter(info.name)
			if value != null:
				local.set_shader_parameter(info.name,value)
		local.set_shader_parameter("grid07_albedo",gravel.albedo_texture)
		local.set_shader_parameter("grid07_normal",gravel.normal_texture)
		local.set_shader_parameter("grid07_rough",gravel.roughness_texture)
		local.set_shader_parameter("grid07_color",gravel.albedo_color)
		local.set_shader_parameter("grid07_uv_scale",Vector2(gravel.uv1_scale.x,gravel.uv1_scale.y))
		local.set_shader_parameter("grid07_uv_offset",Vector2(gravel.uv1_offset.x,gravel.uv1_offset.y))
		local.set_shader_parameter("grid07_roughness",gravel.roughness)
		local.set_shader_parameter("grid07_normal_amount",gravel.normal_scale if gravel.normal_enabled else 0.0)
		local.set_shader_parameter("grid07_metallic",gravel.metallic)
		local.set_shader_parameter("grid07_specular",gravel.metallic_specular)
		var channel := Vector4(.333333,.333333,.333333,0)
		if gravel.roughness_texture_channel < 4:
			channel = Vector4.ZERO
			channel[gravel.roughness_texture_channel] = 1.0
		local.set_shader_parameter("grid07_rough_channel",channel)
		paving.set_surface_override_material(i,local)
		return
	push_error("Southern gravel verge could not resolve its original paving")
