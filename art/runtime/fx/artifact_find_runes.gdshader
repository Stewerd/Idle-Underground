// Ring of signs that light up in turn. UV.x is the order (0..1), UV.y is 0 for signs and 1 for the dial lines. Additive.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 tint = vec4(1.0);
uniform vec3 heart = vec3(1.0);
uniform float lit = 0.0;            // 0..1.2, how far round the ring
uniform float flare = 0.0;          // all signs together
void fragment() {
	float since = (lit - UV.x) * 6.0; float on = clamp(since * 3.0, 0.0, 1.0); float fresh = on * exp(-max(since, 0.0) * 1.8);
	float line = step(.5, UV.y);
	ALBEDO = mix(tint.rgb * 1.7, heart * 2.0, clamp(fresh + flare, 0.0, 1.0)); ALPHA = on * mix(.95, .42, line) * tint.a;
}
