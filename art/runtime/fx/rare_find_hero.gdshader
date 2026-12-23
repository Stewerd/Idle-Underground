// Cut stone, gold and carved sandstone for the discovery effects. Unlit, one pass, no texture: all light is worked out from the facet normal in view space,
// so a turning gem flashes facet by facet. COLOR.a picks the surface: 0 stone, 1/3 metal, 2/3 glowing, 1 gem. UV and UV2 hold distances to hard edges (see fxfacet.py).
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
uniform vec3 rim : source_color = vec3(1.0);        // colour of the light behind the object
uniform vec3 crust_color : source_color = vec3(.8, .62, .42);
uniform float crust = 0.0;                          // 1 fully buried in sand, 0 clean; wears off from the top
uniform float glint = -2.0;                         // position of the sweeping reflection, metres from the centre
uniform float flash = 0.0;                          // 1 white hot
uniform float glow = 1.6;                           // brightness of glowing parts
uniform float rainbow = 0.0;                        // oxide colours that slide over the facets
uniform float edge_width = .0042;
varying vec3 local;
varying vec3 eye;
varying vec3 from_centre;

void vertex() {
	local = VERTEX;
	eye = normalize(transpose(mat3(MODELVIEW_MATRIX)) * vec3(0.0, 0.0, 1.0));
	from_centre = mat3(MODELVIEW_MATRIX) * VERTEX;
}

void fragment() {
	vec3 n = normalize(NORMAL); vec3 base = COLOR.rgb;
	float gem = smoothstep(.8, .9, COLOR.a); float hot = smoothstep(.45, .55, COLOR.a) * (1.0 - gem); float metal = smoothstep(.15, .25, COLOR.a) * (1.0 - hot) * (1.0 - gem);
	float d = min(min(UV.x, UV.y), min(UV2.x, UV2.y)); float aa = fwidth(d) + .0004;
	float edge = 1.0 - smoothstep(edge_width, edge_width + aa, d);
	vec3 r = vec3(2.0 * n.z * n.x, 2.0 * n.z * n.y, 2.0 * n.z * n.z - 1.0);
	float key = dot(n, vec3(-.46, .74, .49)); float spec = pow(max(dot(r, vec3(-.46, .74, .49)), 0.0), 18.0); float back = pow(1.0 - clamp(n.z, 0.0, 1.0), 2.5);
	// carved stone and metal
	vec3 lit = base * (vec3(.34, .27, .27) + vec3(1.0, .93, .80) * smoothstep(-.35, 1.0, key));
	float band = smoothstep(-.15, .1, sin(r.y * 4.2 + r.x * 2.2 + .6));
	vec3 c = mix(lit, base * (.22 + .95 * smoothstep(-.3, .9, key) + .45 * band) + vec3(1.0, .93, .8) * spec * .9, metal);
	c = mix(c, base * 1.4 + .035, edge * (.35 + .4 * metal) * smoothstep(-.6, .4, key));
	// gem: hard bands of tone from the facet, a second set of facets seen inside, dark heart, hot rims
	float tone = .5 + .5 * sin(dot(r, vec3(3.7, 4.9, 2.1)) + .8); tone = smoothstep(.12, .88, tone);
	vec3 inside = local * 15.0 - eye * (6.0 + 3.0 * dot(n, vec3(.3, .8, .5)));
	float shard = step(0.0, sin(dot(inside, vec3(.9, .4, .3)))) + step(0.0, sin(dot(inside, vec3(-.5, .8, .4)))) + step(.2, sin(dot(inside, vec3(.2, -.6, .9))));
	vec3 deep = base * base * .38;
	vec3 g = mix(deep, base * 1.05, tone * .80 + .08) * (.55 + .28 * shard) + base * base * smoothstep(.1, 1.0, key) * .30;
	g += (vec3(.55) + base * .6) * smoothstep(.55, .9, spec) + mix(base, rim, .3) * back * .40;
	g = mix(g, base * 1.35 + .10, edge * (.35 + .55 * tone));
	c = mix(c, g, gem);
	vec3 oxide = .55 + .55 * cos(6.283 * (vec3(0.0, .33, .67) + n.x * .35 + n.y * .5 + local.y * 1.4)); c = mix(c, c * (.35 + 1.3 * oxide), rainbow * (1.0 - hot));
	c = mix(c, base * glow * (.72 + .28 * clamp(n.z, 0.0, 1.0)) , hot);
	c += rim * base * back * .5 * (1.0 - hot) * (1.0 - gem);
	float sweep = from_centre.x * .8 + from_centre.y * .6 - glint;
	c += (base * .5 + .8) * (exp(-sweep * sweep * 900.0) + .35 * exp(-pow(sweep + .085, 2.0) * 3000.0)) * mix(.5, 1.1, max(gem, metal)) * step(-1.5, glint);
	if (crust > .001) {
		float lump = .5 + .25 * sin(local.x * 41.0 + 3.0 * sin(local.y * 23.0)) + .25 * sin(local.y * 37.0 + local.z * 29.0);
		float cover = crust * 1.5 - .25 - (local.y + .38) * .62 + (lump - .5) * .28;
		vec3 sand = crust_color * (.38 + .72 * smoothstep(-.4, 1.0, key)) * (.86 + .2 * lump);
		c = mix(c, vec3(1.0, .60, .22) * 1.3, smoothstep(-.05, 0.0, cover)); c = mix(c, sand, smoothstep(0.0, .02, cover));
	}
	ALBEDO = mix(c, vec3(1.9) * mix(rim, vec3(1.0), .6), flash);
}
