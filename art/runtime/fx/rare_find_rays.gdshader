// Fan of light behind a discovery: two sets of soft wedges turning against each other. Faces the camera. Additive.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec4 tint = vec4(1.0);      // linear; alpha is the strength
uniform vec3 heart = vec3(1.0);     // linear colour close to the middle
uniform float count = 9.0;
uniform float turn = 0.0;
uniform float reach = 1.0;          // 0..1, how far the rays have grown
uniform float soft = 0.0;           // 1 for a calm lamp-like glow

void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(INV_VIEW_MATRIX[0].xyz * s, 0.0), vec4(INV_VIEW_MATRIX[1].xyz * s, 0.0), vec4(INV_VIEW_MATRIX[2].xyz, 0.0), MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float a = atan(p.y, p.x);
	float w = .5 + .5 * sin(a * 3.0 + turn * .7);
	float one = pow(.5 + .5 * cos(a * count + turn * count), 5.0) * (.45 + .55 * w);
	float two = pow(.5 + .5 * cos(a * (count - 2.0) - turn * .6 * (count - 2.0) + 1.0), 8.0) * (1.15 - .55 * w);
	float rays = mix(max(one, two * .8), .45 + .35 * one, soft);
	float len = reach * (.72 + .28 * w); float fall = clamp(1.0 - r / max(len, .001), 0.0, 1.0);
	float core = exp(-r * r * 22.0);
	ALBEDO = mix(tint.rgb, heart, clamp(fall * fall * .7 + core * .3, 0.0, 1.0));
	ALPHA = clamp((rays * pow(fall, 1.5) * smoothstep(.02, .16, r) + core * .55 * min(reach * 2.0, 1.0)) * tint.a, 0.0, 1.0);
}
