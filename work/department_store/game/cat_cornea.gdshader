shader_type spatial;

// Reflections of the shop windows on the wet cornea. Both eyes share the
// same room-space directions; the reflection moves with the curved surface.
uniform sampler2D iris : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() {
	vec2 uv = UV - vec2(0.49, 0.50);
	float center = 1.0 - smoothstep(0.18, 0.50, length(uv));
	uv.x *= 1.0 - center * 0.23;
	vec3 dye = texture(iris, uv + vec2(0.49, 0.50)).rgb;
	ALBEDO = dye * vec3(1.24, 1.19, 1.04);
	ROUGHNESS = 0.17;
	SPECULAR = 0.65;
	vec3 reflection = normalize(mat3(INV_VIEW_MATRIX) * reflect(-VIEW, normalize(NORMAL)));
	// A broad pane and a weaker opposite strip keep the iris readable under
	// the store's diffuse skylight. Their brightness covers only the reflection.
	float window = smoothstep(0.959, 0.983, dot(reflection, normalize(vec3(-0.34, 0.52, -0.80))));
	vec3 front = normalize(VIEW + vec3(-0.17, 0.12, 0.0));
	float softbox = smoothstep(0.990, 0.999, dot(normalize(NORMAL), front));
	float opposite = smoothstep(0.990, 0.998, dot(reflection, normalize(vec3(0.66, 0.59, 0.44))));
	EMISSION = vec3(0.98, 0.97, 0.89) * (max(window * 0.32, softbox * 0.59) + opposite * 0.18);
}
