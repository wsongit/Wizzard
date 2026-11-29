using UnityEngine;
using System.Collections.Generic;

namespace Wizzard
{
    public sealed class BellwakeDaylight : MonoBehaviour
    {
        BellwakeSatchel clock;
        Color daylightFog;
        public Color Horizon => daylightFog;
        float next;
        bool outdoor=true;
        [System.Serializable]
        sealed class OutdoorSkies
        {
            public string[] valleys, woods, shores, marshes;
        }
        static HashSet<string> skies;
        public static bool IsOutdoor(Cubemap panorama)
        {
            if (!panorama) return false;
            if (skies==null)
            {
                var config=Resources.Load<TextAsset>("Bellwake/OutdoorSkies");
                var profile=JsonUtility.FromJson<OutdoorSkies>(config.text);
                skies=new HashSet<string>(profile.valleys);
                skies.UnionWith(profile.woods);skies.UnionWith(profile.shores);skies.UnionWith(profile.marshes);
            }
            return skies.Contains(panorama.name);
        }
        public float Night { get; private set; }
        public static void SetPanorama(Material material,Cubemap sky)
        {
            material.SetTexture("_Panorama",sky);
            bool outside=IsOutdoor(sky);
            if(outside)material.EnableKeyword("BELLWAKE_OUTDOOR_SKY");
            else material.DisableKeyword("BELLWAKE_OUTDOOR_SKY");
            // The star chart belongs to the sky material for this journey. Changing districts
            // releases their panoramas without loading the same small chart at each gate.
            if(outside && !material.GetTexture("_Stars"))
                material.SetTexture("_Stars",Resources.Load<Cubemap>("Bellwake/Skies/HillStars"));
        }
        // The bell clock still drives schedules. Its 24 hours move the moon through a
        // shallow arc over the woods, from blue hour to the deepest part of the night.
        static Vector3 SetSkyClock(float arc, float phase, bool outside)
        {
            var moon=new Vector3(Mathf.Cos(arc),.80f-.12f*phase,phase).normalized;
            Shader.SetGlobalVector("_BellwakeMoonDir",moon);
            Shader.SetGlobalFloat("_BellwakeNight",outside ? .87f-.11f*phase : .10f);
            Shader.SetGlobalFloat("_BellwakeDusk",outside ? .23f*(1+phase) : 1f);
            return moon;
        }
        public static void LightOpening(Light light)
        {
            const float minutes=420;
            float arc=(minutes/1440f-.25f)*2*Mathf.PI;
            Vector3 moon=SetSkyClock(arc,Mathf.Sin(arc),true);
            light.transform.rotation=Quaternion.LookRotation(-moon,Vector3.up);
            light.color=new Color(.74f,.82f,.96f);
            light.intensity=.62f;
            RenderSettings.ambientLight=new Color(.30f,.36f,.45f);
            RenderSettings.fogColor=new Color(.38f,.43f,.51f);
        }
        public void Bind(BellwakeSatchel value) { clock=value; }
        public void SetHorizon(Color color,bool outside=true) { daylightFog=color; outdoor=outside; Apply(); }
        void Update()
        {
            if(clock==null || !Application.isFocused)return;
            // A complete day takes 16 active minutes. Keep the clock with this save file.
            clock.minutes=Mathf.Repeat(clock.minutes+Time.deltaTime*1.5f,1440);
            if(Time.time<next)return;
            next=Time.time+.25f;Apply();
        }
        void Apply()
        {
            if(clock==null)return;
            float arc=(clock.minutes/1440f-.25f)*2*Mathf.PI;
            float phase=Mathf.Sin(arc);
            Vector3 moon=SetSkyClock(arc,phase,outdoor);
            // Yard routines and the timepiece follow the same sunrise/sunset as saved games.
            Night=outdoor ? 1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(-.25f,.32f,phase)) : 0;
            var sun=RenderSettings.sun;
            if(sun!=null)
            {
                sun.transform.rotation=outdoor ? Quaternion.LookRotation(-moon,Vector3.up) : Quaternion.Euler(51,-33,0);
                sun.color=outdoor ? new Color(.70f,.79f,1f) : new Color(1f,.80f,.58f);
                sun.intensity=outdoor ? .56f+.08f*phase : .80f;
            }
            Color mist=Color.Lerp(new Color(.30f,.35f,.44f),new Color(.38f,.43f,.51f),.5f+.5f*phase);
            RenderSettings.fogColor=outdoor ? Color.Lerp(mist,daylightFog,.09f) :
                Color.Lerp(new Color(.23f,.19f,.24f),daylightFog,.15f);
            RenderSettings.ambientLight=outdoor ? new Color(.30f,.36f,.45f) : new Color(.46f,.38f,.32f);
            var view=Camera.main;
            if(view!=null && view.clearFlags==CameraClearFlags.SolidColor)
                view.backgroundColor=RenderSettings.fogColor;
        }
        void OnDestroy(){Shader.SetGlobalFloat("_BellwakeNight",0);Shader.SetGlobalFloat("_BellwakeDusk",0);}
    }
}
