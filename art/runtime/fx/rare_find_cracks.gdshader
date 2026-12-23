// Light running out along cracks. UV.x is the way out from the centre, UV.y goes across the crack. Additive.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 tint = vec4(1.0);
uniform vec3 heart = vec3(1.0);
uniform float grow = 0.0;
void fragment() {
	float across = 1.0 - abs(UV.y * 2.0 - 1.0); float on = smoothstep(grow, grow - .12, UV.x);
	float head = exp(-pow((UV.x - grow + .06) * 14.0, 2.0));
	ALBEDO = mix(tint.rgb, heart, across * .8) * (1.7 + 2.0 * head); ALPHA = on * smoothstep(0.0, .5, across) * tint.a;
}
