// Expanding ring of light as thin geometry, so a wave metres wide costs almost no fill. Used by crystal_wake and crystal_charge.
// The mesh is a unit circle strip: VERTEX is the direction, UV.x runs around, UV.y goes 0 (trailing) to 1 (leading edge).
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float radius = 1.0;
uniform float width = .4;
uniform float alpha = 1.0;
uniform vec3 tint = vec3(1.0);     // linear
uniform vec3 edge = vec3(1.0);     // linear, the bright leading line
varying vec3 at;
void vertex() { VERTEX = VERTEX * max(radius + (UV.y - 1.0) * width, 0.0); at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = texture(noise, vec2(UV.x * 3.0, UV.y * .12 + TIME * .05)).g;
	float tail = pow(UV.y, 2.2) * smoothstep(1.0, .93, UV.y); float line = smoothstep(.80, .92, UV.y) * smoothstep(1.0, .94, UV.y);
	ALBEDO = tint * tail * (.5 + 1.1 * n) + edge * line * (.6 + n) * 1.3;
	// Stays inside the mine room: x -5 to 5, y -4 to 0, front at z 1.5.
	ALPHA = alpha * smoothstep(5.0, 4.3, abs(at.x)) * smoothstep(-.35, -1.0, at.y) * smoothstep(-4.05, -3.95, at.y) * smoothstep(1.5, 1.2, at.z);
}
