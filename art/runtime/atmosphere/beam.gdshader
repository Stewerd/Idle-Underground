// Light shaft card: bright at the top edge, drifting dust, soft sides.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 tint : source_color = vec3(1.0, .72, .50);
uniform float power = .5;
void fragment() {
	float side = smoothstep(0.0, .35, UV.x) * smoothstep(1.0, .65, UV.x);
	float streak = .45 + .9 * texture(noise, vec2(UV.x * .55 + TIME * .008, .2 + UV.y * .04)).g;
	float dust = .75 + .5 * texture(noise, vec2(UV.x * .6, UV.y * .8 - TIME * .02)).r;
	ALBEDO = tint; ALPHA = side * streak * dust * pow(1.0 - UV.y, 1.35) * power;
}
