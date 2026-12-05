shader_type sky;

uniform sampler2D hillside : source_color, filter_linear_mipmap, repeat_enable;

void sky() {
	vec2 uv = SKY_COORDS;
	// The store stands below the opposite hillside. Lift the distant
	// rooflines while keeping the zenith and nadir at their original poles.
	uv.y += 0.065 * sin(PI * uv.y);
	COLOR = texture(hillside, uv).rgb;
}
