// Cloth fixed at u = 0, waving toward u = 1.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
void vertex() {
	float k = UV.x * UV.x; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += sin(TIME * 4.2 - UV.x * 5.0 + w.x * 2.0) * .05 * k;
	VERTEX.z += sin(TIME * 3.4 - UV.x * 6.0 + w.x * 3.0) * .09 * k;
}
void fragment() { ALBEDO = COLOR.rgb * (.82 + .3 * sin(UV.x * 9.0 - TIME * 4.0) * UV.x); ROUGHNESS = .9; }
