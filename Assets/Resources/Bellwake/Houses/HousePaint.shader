Shader "Wizzard/HousePaint" {
 Properties {
 _MainTex ("Paint",2D)="white"{}
 _Tint ("Paint exposure",Vector)=(1,1,1,1)
 _PilgrimAtlas ("Pilgrimage atlas layout",Float)=0
 _ShelterRoom ("Shelter layout",Float)=0
 }
 SubShader { Tags {"RenderType"="Opaque"} Cull Off Pass {
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile_instancing
 #pragma multi_compile_local _ BELLWAKE_SHELTER
 #include "UnityCG.cginc"
 #if defined(BELLWAKE_SHELTER)
 #include "../../../Shaders/BellwakeShelter.cginc"
 half _ShelterRoom, _BellwakeNight;
 #endif
 struct Input {float4 vertex:POSITION;float2 uv:TEXCOORD0;fixed4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
 struct Output {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;fixed4 color:COLOR;UNITY_VERTEX_OUTPUT_STEREO};
 sampler2D _MainTex;
 half3 _Tint;
 half _PilgrimAtlas;
 Output vert(Input v){
     Output o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_OUTPUT(Output,o);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
     o.pos=UnityObjectToClipPos(v.vertex);o.uv=v.uv;
     #if defined(BELLWAKE_SHELTER)
     float3 roomPos=float3(v.vertex.xy,-v.vertex.z);
     half night=1.0-smoothstep(-.25,.32,(.87-_BellwakeNight)/.11);
     half3 shelter=BellwakeShelterLight(roomPos,v.uv,v.color.r,_ShelterRoom,night,_SinTime.zy);
     #if defined(UNITY_COLORSPACE_GAMMA)
     // A multiplicative exposure in linear colour needs a smaller multiplier in gamma.
     shelter=sqrt(shelter);
     #endif
     o.color=half4(shelter,v.color.a);
     #else
     half3 tint=_Tint;
     if (_PilgrimAtlas>.5)
     {
         // Every region uses the same pair of swatch rows. The lower half of
         // the atlas holds the starry horizons and lettered signs at full value.
         float2 tile=floor(float2(v.uv.x,1-v.uv.y)*16);
         bool lower=fmod(tile.y,2.0)>0;
         bool lamp=(!lower && tile.x==6) || (lower && (tile.x==0 || tile.x==2 || tile.x==14));
         bool path=!lower && (tile.x==0 || tile.x==9 || tile.x==14);
         if (tile.y>=8) tint=1;
         else if (lamp) tint=half3(1.20,1.05,.85);
         else if (path) tint=lerp(tint,half3(1,1,.98),.26);
     }
     o.color=fixed4(v.color.rgb*tint,v.color.a);
     #endif
     return o;
 }
 fixed4 frag(Output i):SV_Target {UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);return fixed4(tex2D(_MainTex,i.uv).rgb*i.color.rgb,1);}
 ENDCG
 } } }
