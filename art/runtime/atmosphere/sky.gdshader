// Sunset sky card. One noise fetch per cloud layer; UV.y 0 is the horizon.
shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 horizon : source_color = vec3(1.0, .80, .58);
uniform vec3 low : source_color = vec3(1.0, .55, .48);
uniform vec3 mid : source_color = vec3(.72, .38, .60);
uniform vec3 high : source_color = vec3(.20, .24, .52);
uniform vec2 sun = vec2(.52, .30);
uniform vec2 extent = vec2(60.0, 12.0); // metres
void fragment() {
	vec2 uv = vec2(UV.x, 1.0 - UV.y);
	vec3 c = mix(horizon, low, smoothstep(.10, .34, uv.y));
	c = mix(c, mid, smoothstep(.30, .55, uv.y));
	c = mix(c, high, smoothstep(.50, .92, uv.y));
	vec2 m = (uv - sun) * extent;
	float d = length(m);
	float n1 = texture(noise, vec2(uv.x * 3.2 + TIME * .0025, uv.y * 2.6)).r;
	float n2 = texture(noise, vec2(uv.x * 6.0 - TIME * .004, uv.y * 6.5 + .3)).r;
	float cl = smoothstep(.50, .74, n1 * .68 + n2 * .32 + .10 * sin(uv.y * 26.0));
	vec3 lit = mix(vec3(1.0, .62, .52), vec3(1.0, .90, .74), exp(-d * .22));
	c = mix(c, mix(mid * .85, lit, clamp(n2 * 1.7 - .25, 0.0, 1.0)), cl * .78);
	float ray = texture(noise, vec2(atan(m.y, m.x) * .9 + TIME * .004, .5)).r;
	c += vec3(1.0, .62, .36) * exp(-d * .42) * (.55 + .4 * ray);
	c = mix(c, vec3(1.35, 1.18, .92), smoothstep(.92, .84, d));
	float star = step(.9965, fract(sin(dot(floor(uv * extent * 9.0), vec2(12.9898, 78.233))) * 43758.5)) * smoothstep(.62, .95, uv.y);
	ALBEDO = c + star * (.5 + .5 * sin(TIME * 2.0 + uv.x * 400.0));
}
