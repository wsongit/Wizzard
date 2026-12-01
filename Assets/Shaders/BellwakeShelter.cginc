// Vertex lighting for the two rooms where the night watch keeps a fire or lamp.
// Coordinates follow the exported room JSON: +Z faces the street door. The two
// waves are sin(seconds/2) and sin(seconds/4), shared by both eyes in a frame.
float3 BellwakeShelterLight(float3 p, float2 uv, float face, float roomKind, float night, float2 waves)
{
    float tile = floor(8.0 * uv.x) + 8.0 * floor(4.0 * (1.0 - uv.y));
    // Baked light from the writing desk and the two pairs of leaded windows.
    float3 desk = p - float3(0.0, 1.38, -2.52);
    float3 pane = float3(abs(p.x) - 3.94, p.y - 2.04, abs(p.z) - 1.43);
    float deskLight = 1.0 / (1.0 + .42 * dot(desk, desk));
    float windowLight = 1.0 / (1.0 + .52 * dot(pane, pane));
    float3 shade = float3(.56,.49,.47) - night * float3(.14,.14,.10);
    shade += deskLight * float3(.77,.58,.36) + windowLight * float3(.12,.15,.24);
    if (tile == 23.0) return float3(.94,.94,1.03) - night * float3(.14,.11,.05);

    bool bakehouse = roomKind < 1.5;
    float3 source = bakehouse ? float3(-2.72,1.09,-1.13) : float3(-3.30,1.98,-2.83);
    float3 delta = p - source;
    float reach = 1.0 / (1.0 + (bakehouse ? .74 : 1.04) * dot(delta, delta));
    // Two broad overlapping areas keep the light moving across the peel/rack.
    // Distant floor and street-door values stay steady throughout the cycle.
    float motion = clamp((reach-.30)/.70, 0.0, 1.0);
    float drift = .58 * waves.x + (.36 + .08*clamp(delta.x,-1.0,1.0)) * waves.y;
    shade += reach * (bakehouse ? float3(.98,.42,.14) : float3(1.04,.61,.22));
    shade += motion * drift * (bakehouse ? float3(.16,.084,.026) : float3(.14,.086,.027));
    if (bakehouse && (tile == 8.0 || tile == 15.0))
        return float3(1.68,1.07,.77) + drift*float3(.22,.17,.065);
    if (!bakehouse && tile == 13.0) {
        if (uv.x < .6875) return float3(1.59,1.23,.84) + drift*float3(.17,.13,.05);
        // Broad glint across the upper part of the painted reflector.
        float rim = clamp((p.y-1.51) + .72*(p.x-2.83),0.0,1.0);
        return float3(1.01,1.08,1.11) + rim * waves.y * float3(.13,.12,.09);
    }
    return shade * face;
}
