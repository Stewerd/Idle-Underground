// Drifting mist band between scenery layers.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0, .72, .66, .7);
uniform float drift = .006;
void fragment() {
	float n = texture(noise, vec2(UV.x * 2.0 + TIME * drift, UV.y * .5)).r;
	float v = smoothstep(0.0, .45, UV.y) * smoothstep(1.0, .55, UV.y);
	float h = smoothstep(0.0, .12, UV.x) * smoothstep(1.0, .88, UV.x);
	ALBEDO = tint.rgb; ALPHA = clamp(v * h * (.35 + n) * tint.a, 0.0, 1.0);
}
