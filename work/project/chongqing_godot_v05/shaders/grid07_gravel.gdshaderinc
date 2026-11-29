// Transition measured on the southern edge of the original 200 m terrain.
// At every measured cross-section the smooth edge stays on the paved side.
uniform sampler2D grid07_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grid07_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grid07_rough : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 grid07_color : source_color = vec4(1.0);
uniform vec4 grid07_rough_channel = vec4(1.0,0.0,0.0,0.0);
uniform vec2 grid07_uv_scale = vec2(1.0);
uniform vec2 grid07_uv_offset = vec2(0.0);
uniform float grid07_roughness = 1.0;
uniform float grid07_normal_amount = 1.0;
uniform float grid07_metallic = 0.0;
uniform float grid07_specular = 0.5;

float grid07_edge_north(float e) {
	return -95.0 - smoothstep(-96.0,-92.0,e) - smoothstep(-92.0,-85.0,e)
		- smoothstep(-85.0,-77.0,e) - smoothstep(-77.0,-68.0,e) - smoothstep(-68.0,-62.0,e);
}

void grid07_gravel(vec3 verge_world, inout vec3 verge_colour, inout float verge_roughness, inout vec3 verge_normal_map,
		inout float verge_normal_depth, inout float verge_metallic, inout float verge_specular, inout float verge_ao) {
	float north = -verge_world.z;
	if (verge_world.x >= -100.001 && verge_world.x < -62.0 && north > -100.001 && north < -94.94) {
		float edge = grid07_edge_north(verge_world.x);
		float blend = 1.0 - smoothstep(edge,edge+0.035,north);
		if (blend > 0.0) {
			// Original gravel triangle UVs fit (E/1.8, 1-N/1.8) with residual < 0.000003.
			vec2 uv = (verge_world.xz / 1.8 + vec2(0.0,1.0)) * grid07_uv_scale + grid07_uv_offset;
			verge_colour = mix(verge_colour, texture(grid07_albedo,uv).rgb * grid07_color.rgb, blend);
			verge_roughness = mix(verge_roughness, dot(texture(grid07_rough,uv),grid07_rough_channel)*grid07_roughness, blend);
			verge_normal_map = mix(verge_normal_map,texture(grid07_normal,uv).rgb,blend);
			verge_normal_depth = mix(verge_normal_depth,grid07_normal_amount,blend);
			verge_metallic = mix(verge_metallic,grid07_metallic,blend);
			verge_specular = mix(verge_specular,grid07_specular,blend);
			verge_ao = mix(verge_ao,1.0,blend);
		}
	}
}
