// Quiet dark pool behind a discovery, so its colours stand out from a busy room. Faces the camera.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 tint = vec4(0.0, 0.0, 0.0, 1.0);
uniform float roll = 0.0;           // unused, set by effect.gd's fade()
void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(INV_VIEW_MATRIX[0].xyz * s, 0.0), vec4(INV_VIEW_MATRIX[1].xyz * s, 0.0), vec4(INV_VIEW_MATRIX[2].xyz, 0.0), MODEL_MATRIX[3]);
}
void fragment() { float r = length(UV * 2.0 - 1.0) + roll * 0.0; ALBEDO = tint.rgb; ALPHA = tint.a * smoothstep(1.0, .12, r); }
