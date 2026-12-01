using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR;
using XRUsage = UnityEngine.XR.CommonUsages;

namespace Wizzard
{
    // Geometry and slot dimensions use the same metre-scale Blender tray as the Quest Browser edition.
    internal sealed class BarkInventory : IDisposable
    {
        [Serializable] sealed class Kit { public BellwakeRoomMesh[] parts; public string[] relicNames; }
        static readonly string[] Gear = { "TollSword", "FerryShield", "ReedStaff", "MarketPear" };
        readonly Dictionary<string,Mesh> meshes = new Dictionary<string,Mesh>();
        readonly Transform[] items = new Transform[4];
        readonly string[] labels = new string[4];
        readonly bool[] grips = new bool[2];
        readonly List<Mesh> relicMeshes = new List<Mesh>();
        readonly GorillaPlayer rig;
        readonly BellwakeTrade trade;
        Transform root, tray;
        TextMesh title, caption;
        Material paint, relicPaint;
        string[] names;
        BellwakeJourney story;
        GloamWatch watch;
        int page, pages, earned, slot = -1, hand;
        bool stickHeld, triggerHeld, inVR;
        int flipStep, flipPage;
        float flipTime;
        bool swapped;
        readonly Action ring;
        public bool Open => root && root.gameObject.activeSelf;

        internal BarkInventory(GorillaPlayer rig, BellwakeTrade trade, Action ring) { this.rig=rig; this.trade=trade; this.ring=ring; }
        static bool Down(int side, InputFeatureUsage<bool> key) =>
            InputDevices.GetDeviceAtXRNode(side==0 ? XRNode.LeftHand : XRNode.RightHand)
                .TryGetFeatureValue(key,out bool down) && down;
        static Vector3 Centre(int i) => new Vector3((i%2==0 ? -1 : 1)*.106f, (i<2 ? .067f : -.063f), .006f);
        static Material Painted(string path)
        {
            var map=Resources.Load<Texture2D>(path);
            return new Material(Shader.Find("Wizzard/HousePaint")) { mainTexture=map };
        }
        Transform Model(string label, Mesh mesh, Material material)
        {
            var go=new GameObject(label);
            go.transform.SetParent(tray,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial=material;
            return go.transform;
        }
        TextMesh Label(float y)
        {
            var go=new GameObject("Carved lettering");
            go.transform.SetParent(tray,false);
            go.transform.localPosition=new Vector3(0,y,-.015f);
            var text=go.AddComponent<TextMesh>();
            text.anchor=TextAnchor.MiddleCenter; text.alignment=TextAlignment.Center;
            text.fontSize=44; text.characterSize=.0029f;
            text.color=new Color32(255,235,184,255);
            return text;
        }
        void Build()
        {
            var source=Resources.Load<TextAsset>("Bellwake/Pack/BarkCase");
            var kit=JsonUtility.FromJson<Kit>(source.text);
            names=kit.relicNames;
            foreach (var part in kit.parts) meshes.Add(part.name,part.PaintedMesh(part.name));
            Resources.UnloadAsset(source);
            root=new GameObject("Courier's bark case").transform;
            tray=new GameObject("Turning tray").transform; tray.SetParent(root,false);
            paint=Painted("Bellwake/Pack/CasePaint");
            Model("Recessed timber tray",meshes["Tray"],paint);
            for (int i=0;i<2;i++)
            {
                var tab=Model("Page tab",meshes["Arrow"],paint);
                tab.localPosition=new Vector3(i==0 ? -.203f : .203f,-.148f,-.002f);
                if (i==0) tab.localRotation=Quaternion.Euler(0,0,180);
            }
            title=Label(.147f); caption=Label(-.146f);
        }
        void Begin(BellwakeJourney current, GloamWatch folio)
        {
            if (!root) Build();
            story=current; watch=folio; inVR=XRSettings.isDeviceActive;
            var progress=story.pilgrimage;
            earned=progress==null ? 0 : progress.done ? names.Length : Mathf.Clamp(progress.dungeon,0,names.Length);
            pages=3+(earned+3)/4;
            Quaternion gaze=inVR ? Quaternion.Euler(0,rig.head.eulerAngles.y,0) : rig.head.rotation;
            root.SetPositionAndRotation(rig.head.position + gaze*Vector3.forward*(inVR ? .42f : .56f)
                + Vector3.down*(inVR ? .15f : 0),gaze*Quaternion.Euler(inVR ? 13:0,0,0));
            root.gameObject.SetActive(true);
            rig.Packing=true; rig.MovementLocked=true; trade.PackGear(true);
            grips[0]=grips[1]=true; triggerHeld=true;
            flipStep=0; Show(0);
        }
        void Item(int i,string label,string key)
        {
            labels[i]=label;
            items[i]=Model(label,meshes[key],paint);
            items[i].localPosition=Centre(i);
            items[i].localRotation=Quaternion.Euler(10,0,0);
        }
        void OwnedGear(int i)
        {
            if (!story.satchel.Owns(i)) return;
            var holder=new GameObject(Gear[i]).transform; holder.SetParent(tray,false);
            var prop=BellwakeModels.Wayfarer(Gear[i],holder).transform;
            // World-aligned bounds distort when the case faces a different direction.
            var bounds=new Bounds(); bool first=true;
            foreach(var filter in prop.GetComponentsInChildren<MeshFilter>())
            {
                var b=filter.sharedMesh.bounds;
                for(int c=0;c<8;c++)
                {
                    var v=b.center+Vector3.Scale(b.extents,new Vector3((c&1)==0?-1:1,(c&2)==0?-1:1,(c&4)==0?-1:1));
                    var point=holder.InverseTransformPoint(filter.transform.TransformPoint(v));
                    if(first){bounds=new Bounds(point,Vector3.zero);first=false;} else bounds.Encapsulate(point);
                }
            }
            float scale=.084f/Mathf.Max(.001f,bounds.size.x,bounds.size.y,bounds.size.z);
            prop.localPosition=(prop.localPosition-bounds.center)*scale; prop.localScale*=scale;
            labels[i]=BellwakeSatchel.Goods[i]; items[i]=holder; holder.localPosition=Centre(i);
        }
        void Relic(int i,int id)
        {
            var source=Resources.Load<TextAsset>("Bellwake/Pilgrimage/Relics/"+id.ToString("00"));
            var mesh=JsonUtility.FromJson<BellwakeRoomMesh>(source.text).PaintedMesh(names[id]);
            Resources.UnloadAsset(source); relicMeshes.Add(mesh);
            if (!relicPaint) relicPaint=Painted("Bellwake/Pilgrimage/Art/PilgrimPaint");
            var b=mesh.bounds;
            float scale=.078f/Mathf.Max(b.size.x,b.size.y,b.size.z);
            var points=mesh.vertices;
            for(int j=0;j<points.Length;j++) points[j]=(points[j]-b.center)*scale;
            mesh.vertices=points; mesh.RecalculateBounds();
            items[i]=Model(names[id],mesh,relicPaint); items[i].localPosition=Centre(i); labels[i]=names[id];
        }
        string PageCaption => (page+1)+" / "+pages+(inVR ? "  ·  Grip to lift" : "  ·  1–4 to lift");
        void ReturnItem()
        {
            if(slot<0)return;
            var item=items[slot]; item.SetParent(tray,false);
            item.localPosition=Centre(slot); item.localRotation=page<2 ? Quaternion.Euler(10,0,0) : Quaternion.identity;
            slot=-1; caption.text=PageCaption;
        }
        void Clear()
        {
            ReturnItem();
            for(int i=0;i<4;i++) if(items[i])
            {
                items[i].gameObject.SetActive(false); UnityEngine.Object.Destroy(items[i].gameObject); items[i]=null;
            }
            foreach(var mesh in relicMeshes) UnityEngine.Object.Destroy(mesh);
            relicMeshes.Clear();
        }
        void Turn(int step)
        {
            ReturnItem();
            int from=flipStep==0 ? page : flipPage;
            if(flipStep!=0 && !swapped) Show(from);
            flipPage=(from+step+pages)%pages;
            flipStep=step; flipTime=0; swapped=false;
        }
        void Show(int index)
        {
            Clear(); page=(index+pages)%pages;
            tray.localRotation=Quaternion.identity;
            title.text=page==0 ? "Courier's case" : page==1 ? "The Gloam Watch" : page==2 ? "Wayfarer's tools" : "Watershed keepsakes";
            caption.text=PageCaption;
            if(page==0)
            {
                Item(0,"Witness book","Book"); Item(1,"Courier bell","Bell");
                if(story.letters!=0) Item(2,"Witness leaves","Leaf");
                if(story.gloamWatch==7) Item(3,"Watchlight","Lamp");
            }
            else if(page==1)
            {
                for(int i=0;i<watch.pages.Length;i++) if((story.gloamWatch&watch.pages[i].bit)!=0) Item(i,watch.pages[i].title,"Slip");
                if(story.gloamCoda) Item(3,watch.coda.title,"Slip");
            }
            else if(page==2) { for(int i=0;i<4;i++) OwnedGear(i); }
            else for(int i=0,id=(page-3)*4;i<4&&id+i<earned;i++) Relic(i,id+i);
        }
        void Take(int i,int side)
        {
            ReturnItem(); if(!items[i])return;
            slot=i; hand=side; caption.text=labels[i]+(page==2 ? " · Stow to equip" : page==0 && i==1 ? (inVR ? " · Trigger to ring" : " · E to ring") : "");
            if (inVR)
            {
                items[i].SetParent(side==0?rig.leftHand:rig.rightHand,false);
                items[i].localPosition=new Vector3(side==0 ? .038f : -.038f,.073f,.052f);
                items[i].localRotation=Quaternion.Euler(15,0,side==0 ? 7 : -7);
            }
            else items[i].localPosition=Centre(i)+Vector3.back*.105f;
        }
        public bool Tick(bool allowed,BellwakeJourney current,GloamWatch folio)
        {
            var key=Keyboard.current;
            bool stick=Down(0,XRUsage.primary2DAxisClick)||Down(1,XRUsage.primary2DAxisClick);
            bool toggle=stick&&!stickHeld || key!=null&&key.iKey.wasPressedThisFrame;
            stickHeld=stick;
            if (!Open)
            {
                if(!allowed||!toggle)return false;
                Begin(current,folio); return true;
            }
            if(toggle || key!=null&&key.escapeKey.wasPressedThisFrame || inVR!=XRSettings.isDeviceActive || !Application.isFocused)
            {
                if(toggle && slot>=0 && page==2) trade.EquipFromCase(slot);
                Clear(); root.gameObject.SetActive(false);
                rig.Packing=false; rig.MovementLocked=false; trade.PackGear(false);
                return true;
            }
            bool trigger=Down(0,XRUsage.triggerButton) || Down(1,XRUsage.triggerButton);
            if(page==0 && slot==1 && ((trigger&&!triggerHeld) || key!=null&&key.eKey.wasPressedThisFrame))ring();
            triggerHeld=trigger;
            if(flipStep!=0)
            {
                flipTime=Mathf.Clamp01(flipTime+Time.unscaledDeltaTime/.36f);
                float t=Mathf.SmoothStep(0,1,flipTime);
                if(t>=.5f && !swapped){ Show(flipPage); swapped=true; }
                tray.localRotation=Quaternion.Euler(0,-flipStep*180*(swapped ? t-1:t),0);
                if(flipTime>=1) flipStep=0;
            }
            if(!inVR && key!=null)
            {
                if(key.leftArrowKey.wasPressedThisFrame)Turn(-1);
                if(key.rightArrowKey.wasPressedThisFrame)Turn(1);
                for(int i=0;i<4;i++) if(flipStep==0 && key[(Key)((int)Key.Digit1+i)].wasPressedThisFrame)
                {
                    if(slot==i)ReturnItem(); else Take(i,-1);
                }
                if(slot>=0)items[slot].Rotate(0,45*Time.unscaledDeltaTime,0);
            }
            if(inVR)for(int side=0;side<2;side++)
            {
                bool down=!rig.HeadObstructed && rig.PalmTracked(side) && Down(side,XRUsage.gripButton);
                if(slot>=0 && hand==side && !down)ReturnItem();
                else if(slot<0 && flipStep==0 && down&&!grips[side])
                {
                    var p=tray.InverseTransformPoint((side==0 ? rig.leftHand : rig.rightHand).position);
                    if(Mathf.Abs(p.z)<.072f)
                    {
                        if(Mathf.Abs(p.y+.148f)<.035f && Mathf.Abs(Mathf.Abs(p.x)-.203f)<.04f) Turn(Math.Sign(p.x));
                        else for(int i=0;i<4;i++){var offset=p-Centre(i); if(Mathf.Abs(offset.x)<.083f&&Mathf.Abs(offset.y)<.05f)Take(i,side);}
                    }
                }
                grips[side]=down;
            }
            return true;
        }
        public void Dispose()
        {
            Clear();
            if(root) UnityEngine.Object.Destroy(root.gameObject);
            foreach(var mesh in meshes.Values)UnityEngine.Object.Destroy(mesh);
            if(paint)UnityEngine.Object.Destroy(paint);
            if(relicPaint)UnityEngine.Object.Destroy(relicPaint);
        }
    }
}
