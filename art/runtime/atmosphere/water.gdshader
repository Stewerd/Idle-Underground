// Falling water on sheets with 0..1 UVs; v = 1 is the lip.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float speed = .35;
void fragment() {
	float a = texture(noise, vec2(UV.x * .45, UV.y * .35 - TIME * speed * -.6)).g;
	float b = texture(noise, vec2(UV.x * .9 + .3, UV.y * .55 + TIME * speed)).g;
	float foam = smoothstep(.95, .55, UV.y * .0 + a * .55 + b * .6);
	vec3 deep = COLOR.rgb * .62; vec3 lit = COLOR.rgb * 1.25 + .10;
	ALBEDO = mix(lit, deep, foam) + vec3(.35) * smoothstep(.62, .85, a * b * 2.0);
}
