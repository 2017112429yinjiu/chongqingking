shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D gate_view : source_color, filter_linear, repeat_disable;

void fragment() {
	ALBEDO = texture(gate_view, SCREEN_UV).rgb;
}
