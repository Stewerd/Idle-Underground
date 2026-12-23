// Glowing fissures on a ribbon mesh: a dark broken edge with light inside. UV.x is the distance from the heart of the crack (0..1), UV.y runs across the ribbon.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 hot : source_color = vec4(1.0);
uniform vec4 halo : source_color = vec4(1.0);
uniform float reach = 0.0;      // how far the crack has opened
uniform float heat = 1.0;

void fragment() {
	float open = 1.0 - smoothstep(reach - .06, reach, UV.x);
	float across = abs(UV.y * 2.0 - 1.0);
	float edge = 1.0 - smoothstep(.40, .52, across);
	float inside = 1.0 - smoothstep(.16, .30, across);
	float soft = pow(1.0 - across, 2.0) * (1.0 - edge * .6);
	float core = (1.0 - smoothstep(.0, .16, across)) * smoothstep(1.0, .1, UV.x);
	vec3 fire = mix(halo.rgb * 1.7, hot.rgb * 2.4, core);
	ALBEDO = (fire * inside + halo.rgb * soft * .35) * heat * open;
	ALPHA = edge * open * .85;
}
