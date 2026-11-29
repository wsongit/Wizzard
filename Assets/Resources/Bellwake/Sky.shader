Shader "Wizzard/BellwakeSky" {
 Properties { _Panorama ("Painted sky", Cube) = "" {} _Stars ("Star field", Cube) = "" {} }
 SubShader { Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
 Cull Off ZWrite Off
 Pass { CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile_instancing
 #pragma multi_compile_local __ BELLWAKE_OUTDOOR_SKY
 #include "UnityCG.cginc"
 struct V { float4 vertex:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
 struct F { float4 pos:SV_POSITION; float3 dir:TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
 samplerCUBE _Panorama, _Stars;
 half _BellwakeNight, _BellwakeDusk;
 float3 _BellwakeMoonDir;
 F vert(V v){
     F o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_OUTPUT(F,o);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
     o.pos=UnityObjectToClipPos(v.vertex);o.dir=v.vertex.xyz;return o;
 }
 fixed4 frag(F i):SV_Target {
     UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
     float3 d=normalize(i.dir);
     half3 sky=texCUBE(_Panorama,d).rgb;
     #ifdef BELLWAKE_OUTDOOR_SKY
     // The panorama already carries its painted night values. Keep the forest
     // silhouettes, then place the moon and star chart above the treetops.
     half horizon=1-saturate(2*abs(d.y));
     sky=sky*lerp(1.0,.91,_BellwakeNight)+half3(.025,.013,.017)*horizon*_BellwakeDusk;
     float facing=dot(d,_BellwakeMoonDir);
     half above=smoothstep(.50,.56,d.y);
     float disc=smoothstep(.99949,.99968,facing);
     float halo=smoothstep(.983,1.0,facing);
     float silverRing=smoothstep(.988,.991,facing)*(1-smoothstep(.991,.994,facing));
     half clearSky=1-smoothstep(.20,.47,dot(sky,half3(.21,.72,.07)));
     sky+=above*(texCUBE(_Stars,d).rgb*(.65*_BellwakeNight)*clearSky*(1-disc)
         +halo*halo*half3(.061,.077,.113)+silverRing*half3(.026,.033,.044)+disc*half3(.76,.80,.76));
     #else
     sky*=half3(.80,.71,.71);
     #endif
     return half4(sky,1);
 }
 ENDCG } }
}
