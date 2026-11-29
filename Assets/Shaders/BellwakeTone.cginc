#ifndef WIZZARD_BELLWAKE_TONE
#define WIZZARD_BELLWAKE_TONE
half _BellwakeNight, _BellwakeDusk;
half3 WizzardSurfaceLight(half3 paint, half shade, half glow, half window)
{
    half3 evening = lerp(half3(1,1,1),half3(1.04,.93,.83),_BellwakeDusk);
    half3 moon = lerp(evening,half3(.48,.62,.77),_BellwakeNight * (1-glow));
    half3 lit = paint * lerp(shade,1.30,glow) * moon;
    // The dark mullions and dappled paint survive in the illuminated glass.
    half3 lantern = paint * half3(1.30,.95,.60) + half3(.10,.043,.01)*paint.r;
    return lerp(lit,lantern,window * _BellwakeNight);
}
#endif
