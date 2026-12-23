// Strands of light that run into the crystal, all in one draw. The mesh holds curved centre lines: NORMAL is the tangent, UV.x runs 0 (far) to 1 (crystal), UV.y across, COLOR.r the strand's delay, COLOR.g its hue.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float head = 0.0;          // 0 to 1.6: how far the light has run
uniform float width = .05;
uniform float alpha = 1.0;
uniform vec3 near_tint = vec3(1.0);
uniform vec3 far_tint = vec3(1.0);
varying float run;
varying float mix_hue;
void vertex() {
	run = head * 1.7 - COLOR.r * .7; mix_hue = COLOR.g;
	vec3 view = (inverse(MODEL_MATRIX) * vec4(INV_VIEW_MATRIX[2].xyz, 0.0)).xyz; float taper = .35 + .65 * sin(3.14159 * min(UV.x * .9 + .1, 1.0));
	VERTEX += normalize(cross(NORMAL, view)) * (UV.y - .5) * width * taper + vec3(0.0, sin(UV.x * 9.0 + TIME * 5.0 + COLOR.r * 20.0) * .03 * (1.0 - UV.x), 0.0);
}
void fragment() {
	float d = run - UV.x; float lit = smoothstep(0.0, .035, d) * smoothstep(.62, .0, d);       // bright head, long tail
	float tip = smoothstep(.10, .02, d) * smoothstep(0.0, .02, d); float side = 1.0 - abs(UV.y - .5) * 2.0;
	vec3 c = mix(far_tint, near_tint, clamp(UV.x + mix_hue - .5, 0.0, 1.0));
	ALBEDO = c * (side * side * lit * 1.5 + pow(side, 5.0) * (lit + tip * 2.5) * 1.6); ALPHA = alpha * smoothstep(0.0, .08, UV.x);
}
