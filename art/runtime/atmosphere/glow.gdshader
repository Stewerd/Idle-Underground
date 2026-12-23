// Soft additive halos. One MultiMesh draw: instance colour is the tint, custom.x flicker phase, custom.y flicker depth.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
varying vec3 tint;
void vertex() {
	float t = TIME + INSTANCE_CUSTOM.x * 40.0;
	float f = 1.0 - INSTANCE_CUSTOM.y * (.5 + .3 * sin(t * 7.0) + .2 * sin(t * 17.3));
	tint = COLOR.rgb * f;
}
void fragment() {
	float d = length(UV - .5) * 2.0; float a = max(0.0, 1.0 - d);
	ALBEDO = tint; ALPHA = a * a * a;
}
