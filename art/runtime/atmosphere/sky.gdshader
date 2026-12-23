// Sunset sky card. One noise fetch per cloud layer; UV.y 0 is the horizon.
shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 horizon : source_color = vec3(1.0, .80, .58);
uniform vec3 low : source_color = vec3(1.0, .60, .42);
uniform vec3 mid : source_color = vec3(.80, .42, .52);
uniform vec3 high : source_color = vec3(.24, .27, .56);
uniform vec2 sun = vec2(.502, .199);
uniform vec2 extent = vec2(60.0, 12.0); // metres
void fragment() {
	vec2 uv = vec2(UV.x, 1.0 - UV.y);
	vec3 c = mix(horizon, low, smoothstep(.06, .17, uv.y));
	c = mix(c, mid, smoothstep(.15, .29, uv.y));
	c = mix(c, high, smoothstep(.27, .52, uv.y));
	vec2 m = (uv - sun) * extent;
	float d = length(m);
	float n1 = texture(noise, vec2(uv.x * 5.0 + TIME * .0025, uv.y * 4.2)).r;
	float n2 = texture(noise, vec2(uv.x * 9.0 - TIME * .004, uv.y * 10.0 + .3)).r;
	float cl = smoothstep(.50, .74, n1 * .68 + n2 * .32 + .10 * sin(uv.y * 48.0));
	vec3 lit = mix(vec3(1.0, .62, .52), vec3(1.0, .86, .62), exp(-d * .22));
	c = mix(c, mix(mid * .85, lit, clamp(n2 * 1.7 - .25, 0.0, 1.0)), cl * .78);
	float ray = texture(noise, vec2(atan(m.y, m.x) * .9 + TIME * .004, .5)).r;
	c += vec3(1.0, .62, .36) * exp(-d * .75) * (.42 + .4 * ray);
	c = mix(c, vec3(1.45, 1.12, .70), smoothstep(.36, .29, d));
	float star = step(.9965, fract(sin(dot(floor(uv * extent * 9.0), vec2(12.9898, 78.233))) * 43758.5)) * smoothstep(.36, .6, uv.y);
	ALBEDO = c + star * (.5 + .5 * sin(TIME * 2.0 + uv.x * 400.0));
}
