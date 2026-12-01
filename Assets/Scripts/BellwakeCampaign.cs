using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR;
using XRUsage = UnityEngine.XR.CommonUsages;

namespace Wizzard
{
    public sealed class BellwakeCampaign : MonoBehaviour
    {
        public static bool IsCollisionSurface(string part)
        {
            return part.StartsWith("FieldCell_",StringComparison.Ordinal) || part=="Terrain" || part=="Rim" || part=="Set" || part=="C_Solids";
        }
        public bool OpeningReady { get; private set; }
        [Serializable]
        sealed class GroundPrints
        {
            public string[] field, earth, snow;
            public int Profile(string key)
            {
                if (Array.IndexOf(field,key) >= 0) return 0;
                if (Array.IndexOf(earth,key) >= 0) return 1;
                return Array.IndexOf(snow,key) >= 0 ? 3 : 2;
            }
        }
        GroundPrints groundPrints;
        Texture2D groundBrush;
        string SaveKey;
        BellwakeTrade trade;
        BarkInventory inventory;
        BellwakeVitals vitals;
        BellwakeDaylight daylight;
        const string Path = "Bellwake/";
        static readonly string[] Tones = { "Leaf", "Ember", "Tide" };
        static readonly string[] Horizon = { "B7C6D5", "A4B890", "AEC4B6", "BA917B", "908BA6" };
        readonly Dictionary<string, Transform> nodes = new Dictionary<string, Transform>();
        readonly Dictionary<string, TextMesh> points = new Dictionary<string, TextMesh>();
        readonly Dictionary<string, Material> paints = new Dictionary<string, Material>();
        readonly Dictionary<string, Quaternion> rest = new Dictionary<string, Quaternion>();
        readonly XrPress use = new XrPress(), journal = new XrPress(), whistle = new XrPress(), watershed = new XrPress(), albumKey = new XrPress();
        readonly XrPress watchKey = new XrPress();
        GloamWatch watch;
        int watchIndex = -1;
        AudioClip watchChime, watchPaper;
        GameObject watchlight;
        const float WatchReach = 3.2f;
        Transform watchInscription;
        Renderer watchScript;
        readonly WatershedAlbum relicAlbum = new WatershedAlbum();
        string requestedPrint;
        bool printLoading;
        static readonly string[] KeeperSeals = { "A_Key0", "A_Key1", "A_Key2" };
        static readonly string[] KeeperCues = { "KeeperCue0", "KeeperCue1", "KeeperCue2" };
        int keeperPitch = -1;
        float keeperFlash;
        Texture2D currentPrint;
        BellwakeJourney story;
        PassageAtlas atlas;
        WorksPlan worksPlan;
        WorksStation observation;
        readonly Dictionary<string, AudioSource> forestVoices = new Dictionary<string, AudioSource>();
        AudioSource forestVoice;
        struct GroveCell
        {
            public Renderer near, far;
            public Bounds bounds;
        }
        readonly List<GroveCell> grove = new List<GroveCell>();
        Vector3 lastGroveEye;
        bool haveGroveEye;
        void SetGroveDetail(Vector3 eye)
        {
            if (haveGroveEye && (eye-lastGroveEye).sqrMagnitude < .25f) return;
            lastGroveEye=eye;
            haveGroveEye=true;
            foreach (var cell in grove)
            {
                bool near = cell.bounds.SqrDistance(eye) < (cell.near.enabled ? 15*15 : 11*11);
                if (cell.near.enabled == near && cell.far.enabled != near) continue;
                cell.near.enabled = near;
                cell.far.enabled = !near;
            }
        }
        AudioClip[] beechStrikes;
        static readonly string[] BeechNotes = {"BeechHigh","BeechMiddle","BeechLow"};
        void StopObserving()
        {
            if (forestVoice != null) forestVoice.Stop();
            forestVoice = null;
            observation = null;
        }
        float voyageFraction, motionLeft;
        bool InWorks => story.works!=null && story.works.active;
        WorksVisual[] fixtures=Array.Empty<WorksVisual>();
        Vector3[] fixtureLocations;
        Vector3 railAxis;
        readonly float[] drumAngles=new float[3];
        Quaternion[] fixtureAngles;
        BellwakePilotFlight[] pilotFlights;
        BellwakePassage Route => story.passage;
        bool InPassage => Route != null && Route.active;
        bool HasFloodBook => !InWorks && (story.room == 4 || story.ending != 0) && story.works.Remembered(worksPlan,"landed");
        float RoomRadius => InWorks && story.works.Room.halfSpan > 0 ? story.works.Room.halfSpan : 20f;
        string RoomTitle => InWorks ? story.works.Room.title : InPassage ? Route.region.title : BellwakeJourney.Titles[story.room];
        string Objective => !InWorks && !InPassage && story.room==0 && !story.commissioned && story.works.invited
            ? story.works.Signal("paperCredit")>0 ? "Take the printed programme back to Tavi." : "Visit the blue playhouse door beside Tavi’s market stall."
            : InWorks ? story.works.Objective() : InPassage ? Route.Objective() : story.Objective();
        BellwakeDisplay display;
        BellwakeHouses houses;
        PilgrimChamber pilgrimChamber;
        GorillaPlayer player;
        GameObject set, meadow, sign;
        MossbellVillage village;
        AudioSource score, notes;
        bool applicationPaused, applicationFocused = true;
        Coroutine rehearsal;
        sealed class SoundingSurface
        {
            public string station;
            public Vector3 centre;
            public float radius;
            public readonly bool[] armed = new bool[2];
        }
        readonly List<SoundingSurface> instruments = new List<SoundingSurface>();
        readonly Vector3[] lastPalm = new Vector3[2];
        readonly bool[] hadPalm = new bool[2];
        string lastSounded;
        float lastStrokeAt;
        readonly AudioClip[] chimes = new AudioClip[4];
        Material sky, curtain;
        Renderer curtainRenderer;
        Camera cam;
        string focus, lastHint, savedCheckpoint;
        Transform struck;
        Quaternion strikeRest;
        Vector3 waveScale;
        float strikeAt, gestureUntil;
        int lastSecond = -1;
        float messageUntil, pulseUntil, restartUntil, cameraCheck;
        bool loading, outdoors, journalOpen;
        int journalPage, roadPage;
        BellwakeFrameSample profiler;
        Vector3 spawn;
        Quaternion facing;

        sealed class XrPress
        {
            bool previous;
            public bool Read(InputFeatureUsage<bool> usage, bool leftOnly = false, bool rightOnly = false)
            {
                var left = InputDevices.GetDeviceAtXRNode(XRNode.LeftHand);
                var right = InputDevices.GetDeviceAtXRNode(XRNode.RightHand);
                bool down = (!rightOnly && left.TryGetFeatureValue(usage, out bool a) && a) ||
                            (!leftOnly && right.TryGetFeatureValue(usage, out bool b) && b);
                bool pressed = down && !previous;
                previous = down;
                return pressed;
            }
        }
        public void Initialize(GorillaPlayer rig, string saveKey)
        {
            SaveKey = saveKey;
            player = rig;
            cam = rig.head.GetComponent<Camera>();
            display = new BellwakeDisplay(rig.head);
            story = BellwakeCheckpoint.Read(SaveKey, out savedCheckpoint);
            atlas = JsonUtility.FromJson<PassageAtlas>(Resources.Load<TextAsset>(Path + "Passages").text);
            worksPlan=JsonUtility.FromJson<WorksPlan>(Resources.Load<TextAsset>(Path+"Underworks").text);
            var watchSource = Resources.Load<TextAsset>(Path + "GloamWatch");
            watch = JsonUtility.FromJson<GloamWatch>(watchSource.text);
            Resources.UnloadAsset(watchSource);
            PrepareRoute();
            if (Debug.isDebugBuild)
            {
                profiler = gameObject.AddComponent<BellwakeFrameSample>();
                profiler.enabled = false;
            }
            sky = new Material(Shader.Find("Wizzard/BellwakeSky"));
            initialStars=Resources.LoadAsync<Cubemap>(Path+"Skies/HillStars");
            score = gameObject.AddComponent<AudioSource>();
            score.loop = true;
            score.playOnAwake = false;
            score.volume = .32f;
            houses = new BellwakeHouses(rig, display, score);
            applicationFocused = Application.isFocused;
            houses.SuspendAudio(applicationPaused || !applicationFocused);
            notes = gameObject.AddComponent<AudioSource>();
            notes.playOnAwake = false;
            notes.volume = .57f;
            for (int i = 0; i < 4; i++)
                chimes[i] = Resources.Load<AudioClip>(Path + "Audio/" + (i == 3 ? "Toll" : Tones[i]));
            var cover = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Destroy(cover.GetComponent<Collider>());
            cover.transform.SetParent(rig.head, false);
            cover.transform.localPosition = Vector3.forward * .3f;
            cover.transform.localScale = Vector3.one * 5;
            curtain = new Material(Shader.Find("Wizzard/VillageFade"));
            curtain.renderQueue = 4950;
            curtainRenderer = cover.GetComponent<Renderer>();
            curtainRenderer.sharedMaterial = curtain;
            curtainRenderer.enabled = false;
            vitals=new BellwakeVitals(rig.head);
            trade=gameObject.AddComponent<BellwakeTrade>();
            trade.Initialize(rig,story.satchel,Save,(title,text)=>Say(title,text,5),display.Face,ShowPurchase,houses.StallSign);
            inventory=new BarkInventory(player,trade,()=>notes.PlayOneShot(chimes[0]));
            daylight=gameObject.AddComponent<BellwakeDaylight>();
            daylight.Bind(story.satchel);
            StartCoroutine(EnterRoom());
        }
        void PrepareRoute()
        {
            SyncWatchlight();
            if (story.satchel==null) story.satchel=new BellwakeSatchel();
            if (trade!=null) trade.Bind(story.satchel);
            if (daylight!=null) daylight.Bind(story.satchel);
            if (Route == null) story.passage = new BellwakePassage();
            if(story.works==null) story.works=new BellwakeWorks();
            int savedChamber=story.works.chamber;
            var chamber = savedChamber >= 0 && savedChamber < worksPlan.rooms.Length ? worksPlan.rooms[savedChamber] : null;
            bool eligible = chamber != null && (chamber.homeRoom>0 ? (story.room==chamber.homeRoom && story.ending==0) || (chamber.key=="RowanHollow" && story.room==0 && story.works.returnTicket) : chamber.prologue ? story.room == 0 :
                chamber.middle ? story.room==2 || (story.room==0 && story.works.returnTicket) : chamber.early ? story.room == 1 && story.ending == 0 : story.room == 3 && story.Solved);
            if (!eligible) story.works.active = false;
            story.works.Bind(worksPlan);
            // Old or interrupted checkpoints can still contain a district which is no longer in the atlas.
            if (string.IsNullOrEmpty(story.lastDistrict) || DistrictTitle(story.lastDistrict, out _) == null)
            {
                story.lastDistrict = story.meadowJourney ? "Bellmarket" : null;
                story.onRoad = false;
            }
            if (!story.onRoad || story.roadVisit == "LongMeadow" ||
                (!string.IsNullOrEmpty(story.roadVisit) && DistrictTitle(story.roadVisit, out _) == null))
                story.roadVisit = null;
            int slots=BellwakeJourney.Rooms.Length+atlas.regions.Length+1+worksPlan.rooms.Length;
            if (story.secondsByPlace==null || story.secondsByPlace.Length<slots)
                Array.Resize(ref story.secondsByPlace, slots);
            Route.completed = Mathf.Clamp(Mathf.Max(Route.completed,story.room),0,atlas.regions.Length);
            if (Route.completed != story.room || story.ending != 0 || story.room >= atlas.regions.Length)
                Route.active=false;
        }
        bool checkingTravel;
        void Save()
        {
            if (checkingTravel) return;
            string checkpoint = JsonUtility.ToJson(story);
            if (checkpoint == savedCheckpoint)
                return;
            BellwakeCheckpoint.Write(SaveKey, checkpoint, savedCheckpoint);
            PlayerPrefs.Save();
            savedCheckpoint = checkpoint;
        }
        bool speaking;
        void Speak(string title, string words)
        {
            speaking = true;
            player.ConversationActive = true;
            player.MovementLocked = true;
            curtain.renderQueue = 3800;
            curtain.color = new Color(0, 0, 0, .52f);
            curtainRenderer.enabled = true;
            lastHint = null;
            messageUntil = float.PositiveInfinity;
            display.BeginDialogue(title + "   ·   E / trigger", words);
        }
        void EndDialogue()
        {
            speaking = false;
            player.ConversationActive = false;
            player.MovementLocked = false;
            curtainRenderer.enabled = false;
            curtain.renderQueue = 4950;
            messageUntil = 0;
            lastHint = null;
            display.Hide();
        }
        void Say(string title, string words, float seconds = 11f)
        {
            lastHint = null;
            messageUntil = Time.unscaledTime + seconds;
            display.Say(title, words);
        }
        ResourceRequest initialStars;
        AudioClip purchaseChime;
        void ShowPurchase(int shelf)
        {
            display.StampPurchase(shelf);
            if (!purchaseChime) purchaseChime=Resources.Load<AudioClip>(Path+"Audio/FareChime");
            if (purchaseChime) notes.PlayOneShot(purchaseChime,.72f);
        }
        IEnumerator Fade(float from, float to)
        {
            if (to < from) OpeningReady = true;
            curtainRenderer.enabled = true;
            for (float t = 0; t < .24f; t += Time.unscaledDeltaTime)
            {
                curtain.color = new Color(0, 0, 0, Mathf.Lerp(from, to, t / .24f));
                yield return null;
            }
            curtain.color = new Color(0, 0, 0, to);
            curtainRenderer.enabled = to > 0;
        }
        IEnumerator ReleaseArea(string nextMusic=null)
        {
            houses.Clear();
            watchIndex = -1;
            watchInscription = null;
            watchScript = null;
            relicAlbum.Close();
            trade.enabled = true;
            trade.Leave();
            CancelRehearsal();
            instruments.Clear();
            hadPalm[0] = hadPalm[1] = false;
            lastSounded = null;
            guide = null;
            flight.Clear();
            CloseBookPrint();
            fixtures=Array.Empty<WorksVisual>();
            motionLeft=0;
            StopObserving();
            forestVoices.Clear();
            grove.Clear();
            haveGroveEye=false;
            beechStrikes = null;
            uncoveredFind=null;
            handFork=null; pilotFlights=null; forkRang=-10f;
            roadPage=0;
            movingTrail = null;
            focus = lastHint = null;
            struck = null;
            if (Route != null) { Route.book = null; Route.region = null; }
            nodes.Clear();
            points.Clear();
            rest.Clear();
            if(score.clip!=null && score.clip.name!=nextMusic)
            {
                score.Stop();
                score.clip=null;
            }
            BellwakeDaylight.SetPanorama(sky,null);
            if (set != null) { set.SetActive(false); Destroy(set); set = null; }
            if (village != null) { village.enabled = false; Destroy(village); village = null; }
            if (meadow != null) { meadow.SetActive(false); Destroy(meadow); meadow = null; sign = null; }
            foreach (var material in paints.Values) Destroy(material);
            paints.Clear();
            // Destroy is deferred until the frame ends. Drop references before the engine sweep.
            yield return null;
            yield return Resources.UnloadUnusedAssets();
        }
        string DistrictTitle(string key, out string theme)
        {
            var work=Array.Find(worksPlan.rooms, r=>r.key==key);
            if(work!=null) { theme=work.theme; return work.title; }
            theme=key;
            var region=Array.Find(atlas.regions,r=>r.key==key);
            if(region!=null) return region.title;
            int index=Array.IndexOf(BellwakeJourney.Rooms,key);
            if(index>=0) return BellwakeJourney.Titles[index];
            theme="Bellmarket";
            return key == "LongMeadow" ? "Long Meadow" : null;
        }
        IEnumerator LoadRoadSet(string key, string theme, bool visit)
        {
            yield return ReleaseArea("Bellmarket");
            var song=score.clip==null ? Resources.LoadAsync<AudioClip>(Path+"Audio/Bellmarket") : null;
            var request=Resources.LoadAsync<GameObject>(Path+"Rooms/"+key);
            var panorama=Resources.LoadAsync<Cubemap>(Path+"Skies/"+theme);
            yield return request;
            var model=(GameObject)request.asset;
            yield return LoadPaints(model);
            set=Instantiate(model);
            set.name=key;
            foreach (var part in set.GetComponentsInChildren<Transform>(true))
            {
                nodes[part.name]=part;
                var renderer=part.GetComponent<MeshRenderer>();
                if(renderer==null) continue;
                bool solid=IsCollisionSurface(part.name);
                if(part.name=="C_Solids" || (visit && !solid && !part.name.StartsWith("Speaker") &&
                    part.name!="Surroundings" && !part.name.StartsWith("GroveNear") && part.name!="BanksidePlants" && part.name!="MillWheel" && part.name!="WatchScript" && !BellwakeMarketLife.IsMovingPart(part.name))) renderer.enabled=false;
                else Paint(renderer);
                if(!solid) continue;
                part.gameObject.layer=MeadowWorld.GroundLayer;
                if(!part.TryGetComponent<MeshCollider>(out var collider))
                    part.gameObject.AddComponent<MeshCollider>().sharedMesh=part.GetComponent<MeshFilter>().sharedMesh;
            }
            PrepareMovingScenery(key);
            yield return panorama;
            ApplyLook((Cubemap)panorama.asset);
            if(song!=null)
            {
                yield return song;
                score.clip=(AudioClip)song.asset;
                score.Play();
            }
            if(!visit)
            {
                RenderSettings.fogStartDistance=125;
                RenderSettings.fogEndDistance=370;
            }
        }
        bool WatchButton()
        {
            return watchKey.Read(XRUsage.gripButton, rightOnly: true) ||
                   (Keyboard.current != null && Keyboard.current.gKey.wasPressedThisFrame);
        }
        bool AlbumButton()
        {
            return albumKey.Read(XRUsage.primary2DAxisClick) || (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame);
        }
        bool WatershedButton()
        {
            return watershed.Read(XRUsage.secondaryButton) || (Keyboard.current != null && Keyboard.current.vKey.wasPressedThisFrame);
        }
        bool AtWatershedDesk => !outdoors && !InWorks && !InPassage && !houses.Inside && story.CanVisitWatershed;
        bool RoadUse()
        {
            bool pressed = use.Read(XRUsage.triggerButton) ||
                (Keyboard.current != null && Keyboard.current.eKey.wasPressedThisFrame);
            return pressed && !player.HeadObstructed;
        }
        static bool TryFieldFloor(MeshCollider terrain, Vector3 feet, out RaycastHit hit)
        {
            hit = default;
            var bounds = terrain.bounds;
            if (!(feet.x >= bounds.min.x && feet.x <= bounds.max.x &&
                  feet.z >= bounds.min.z && feet.z <= bounds.max.z)) return false;
            var ray = new Ray(new Vector3(feet.x, bounds.max.y + 1, feet.z), Vector3.down);
            return terrain.Raycast(ray, out hit, bounds.size.y + 2);
        }
        static bool AboveField(MeshCollider terrain, Vector3 feet)
        {
            return !float.IsNaN(feet.y) && !float.IsInfinity(feet.y) &&
                   TryFieldFloor(terrain, feet, out var floor) && feet.y >= floor.point.y-.2f;
        }
        static bool TryRoadFoot(Vector3 feet, out RaycastHit foot)
        {
            return Physics.Raycast(feet + Vector3.up * .32f, Vector3.down, out foot, .72f,
                                   1 << MeadowWorld.GroundLayer, QueryTriggerInteraction.Ignore) && foot.normal.y > .55f;
        }
        static Vector3 RoadGateLanding(MeshCollider terrain, Vector3 gate)
        {
            var landing = gate + Vector3.forward*2.4f;
            if (!TryFieldFloor(terrain, landing, out var ground)) return gate;
            landing.y = ground.point.y + .08f;
            return landing;
        }
        bool CanTalkOnVisit(Transform marker)
        {
            if (marker == null || player.HeadObstructed) return false;
            Vector3 delta = marker.position - player.head.position;
            float distance = delta.magnitude;
            if (distance > (marker == watchInscription ? WatchReach : 4.1f) || Vector3.Dot(player.head.forward, delta.normalized) < .64f)
                return false;
            return !Physics.Raycast(player.head.position, delta.normalized, Mathf.Max(0, distance - .45f),
                                    player.surfaces, QueryTriggerInteraction.Ignore);
        }
        void ReadOnVisit(GloamPage testimony)
        {
            string kept = KeepWatchPage(testimony);
            if (kept != null) Save();
            Speak(kept ?? testimony.speaker, testimony.text);
        }
        void CloseVisitorWatch()
        {
            watchIndex = -1;
            journalOpen = false;
            player.MovementLocked = false;
            CloseBookPrint();
            display.Hide();
        }
        IEnumerator WalkHighroad(string destination)
        {
            var title=DistrictTitle(destination,out _);
            while (true)
            {
                string returnGate = story.roadVisit;
                if (!string.IsNullOrEmpty(returnGate))
                {
                    string name=DistrictTitle(story.roadVisit,out string theme);
                    yield return LoadRoadSet(story.roadVisit,theme,true);
                    if (profiler != null) profiler.Begin(name);
                    var entrance=nodes["Spawn"].position;
                    player.Teleport(entrance,Quaternion.LookRotation(nodes["Look"].position-entrance));
                    Physics.SyncTransforms();
                    trade.Arrive(story.roadVisit,set,entrance,nodes["Terrain"],display.Label,nodes.Values);
                    yield return Fade(1,0);
                    display.Arrival(name);
                    player.MovementLocked=false;
                    var testimony = watch.InDistrict(story.roadVisit);
                    bool carving = watchInscription != null;
                    nodes.TryGetValue("A_Talk", out Transform host);
                    if (carving) host = watchInscription;
                    string guest = carving ? "Etched cup" : testimony?.speaker;
                    TextMesh hostName = guest != null && host != null ? display.Label(host, guest) : null;
                    float nextHint=0;
                    while(true)
                    {
                        if (PackFrame()) { yield return null; continue; }
                        CountPlayFrame(ref story.highroadSeconds);
                        var offset = entrance - player.transform.position;
                        var distance = Mathf.Sqrt(offset.x*offset.x + offset.z*offset.z);
                        bool atDoor = distance < 2.6f && Mathf.Abs(offset.y) < 2f;
                        bool useDoor=RoadUse();
                        bool book = journal.Read(XRUsage.primaryButton) ||
                            (Keyboard.current != null && (Keyboard.current.jKey.wasPressedThisFrame ||
                             (journalOpen && Keyboard.current.escapeKey.wasPressedThisFrame)));
                        bool readWatch = WatchButton();
                        bool previous = whistle.Read(XRUsage.gripButton, true) ||
                            (Keyboard.current != null && Keyboard.current.qKey.wasPressedThisFrame);
                        if (speaking)
                        {
                            display.TickDialogue(BellwakeTitle.LettersPerSecond);
                            if (book || (useDoor && !display.Typing)) EndDialogue();
                            else if (useDoor) display.FinishDialogue();
                            if (!book) { yield return null; continue; }
                        }
                        if (!houses.Inside && story.gloamWatch != 0 && (book || journalOpen))
                        {
                            if (journalOpen && (book || readWatch)) CloseVisitorWatch();
                            else
                            {
                                bool opening = !journalOpen;
                                journalOpen = true;
                                player.MovementLocked = true;
                                HandleWatch(opening,useDoor,previous,CloseVisitorWatch);
                            }
                            nextHint = 0;
                            yield return null;
                            continue;
                        }
                        bool nearby = hostName != null && !houses.Inside &&
                                      (host.position - player.head.position).sqrMagnitude < 81f;
                        if (hostName != null)
                        {
                            if (hostName.gameObject.activeSelf != nearby) hostName.gameObject.SetActive(nearby);
                            if (nearby) display.Face(hostName);
                        }
                        bool canTalk = nearby && CanTalkOnVisit(host);
                        if (VisitDoor(useDoor,canTalk ? host : null)) { yield return null; continue; }
                        if (canTalk && useDoor)
                        {
                            if (carving) ReadInscription();
                            else ReadOnVisit(testimony);
                            nextHint = 0;
                            yield return null;
                            continue;
                        }
                        if(atDoor && useDoor) break;
                        if(Time.unscaledTime>=nextHint)
                        {
                            string hint = canTalk ? (carving ? "E / trigger · Examine the cup" : "E / trigger · Talk to " + guest) :
                                atDoor ? "E / trigger · Return to the highroad" :
                                "Highroad entrance · " + Mathf.CeilToInt(offset.magnitude) + " m";
                            if (story.gloamWatch != 0) hint += "\nJ / A or X · The Gloam Watch";
                            display.Say(name,hint);
                            nextHint=Time.unscaledTime+.5f;
                        }
                        yield return null;
                    }
                    player.MovementLocked=true;
                    yield return Fade(0,1);
                    if (profiler != null) profiler.StartTravel();
                    story.roadVisit="";
                }
                yield return LoadRoadSet("Highroad","Bellmarket",false);
                var target=nodes["Road"+destination];
                var sideGates = new Dictionary<string,Vector3>();
                foreach (var pair in nodes)
                    if (pair.Key.StartsWith("Road", StringComparison.Ordinal) && pair.Key != "RoadLongMeadow" && pair.Value != target)
                        sideGates.Add(pair.Key.Substring(4), pair.Value.position);
                var origin=nodes["Road"+story.lastDistrict].position;
                var terrain = nodes["Terrain"].GetComponent<MeshCollider>();
                var savedPosition = string.IsNullOrEmpty(returnGate)
                    ? new Vector3(story.roadX, story.roadY, story.roadZ)
                    : RoadGateLanding(terrain, nodes["Road" + returnGate].position);
                bool restoring = story.onRoad && story.fieldSurvey == 1 && AboveField(terrain, savedPosition);
                var here = restoring ? savedPosition : origin;
                story.fieldSurvey=1;
                var cells=set.AddComponent<BellwakeField>();
                yield return cells.Open(here, player.head, LoadPaints, Paint);
                if (restoring)
                {
                    // Scenery may have moved since the checkpoint. Test support after its cell is loaded.
                    Physics.SyncTransforms();
                    RaycastHit support;
                    if (TryRoadFoot(here, out support)) here.y = support.point.y + .08f;
                    else
                    {
                        here = origin;
                        yield return cells.Refresh(here);
                    }
                }
                var direction=target.position-here; direction.y=0;
                player.Teleport(here,direction.sqrMagnitude>.001f ? Quaternion.LookRotation(direction) : Quaternion.identity);
                Physics.SyncTransforms();
                trade.Arrive("Highroad",set,here,nodes["Terrain"],display.Label,nodes.Values);
                cells.Follow();
                if (profiler != null) profiler.Begin("Bellwake Highroad", cells);
                var label=display.Label(target,title);
                label.transform.position=target.position+Vector3.up*4.2f;
                label.gameObject.SetActive(true);
                story.onRoad=true;
                story.roadX=here.x; story.roadY=here.y; story.roadZ=here.z;
                Save();
                yield return Fade(1,0);
                display.Arrival("Bellwake Highroad");
                player.MovementLocked=false;
                float nextUpdate=0, nextCheckpoint=0, nextClockSave=Time.unscaledTime+30f;
                while(true)
                {
                    if (PackFrame()) { yield return null; continue; }
                    CountPlayFrame(ref story.highroadSeconds);
                    bool action=RoadUse();
                    if (VisitDoor(action)) { yield return null; continue; }
                    var position=player.head.position;
                    position.y=player.transform.position.y;
                    var offset=target.position-position;
                    float height=Mathf.Abs(offset.y);
                    offset.y=0;
                    if(offset.sqrMagnitude<1.35f*1.35f && height<2f && !player.HeadObstructed) break;
                    string nearest=null;
                    foreach (var gate in sideGates)
                    {
                        var delta = gate.Value - position;
                        if(Mathf.Abs(delta.y)<2 && delta.x*delta.x+delta.z*delta.z<2.6f*2.6f)
                        { nearest = gate.Key; break; }
                    }
                    if(nearest!=null && action)
                    {
                        story.roadVisit=nearest;
                        Save();
                        break;
                    }
                    display.Face(label);
                    if(Time.unscaledTime>=nextUpdate)
                    {
                        nextUpdate=Time.unscaledTime+.75f;
                        if (Time.unscaledTime>=nextCheckpoint)
                        {
                            nextCheckpoint=Time.unscaledTime+3f;
                            var savedFeet = new Vector3(story.roadX, story.roadY, story.roadZ);
                            bool moved = (position - savedFeet).sqrMagnitude >= .25f;
                            RaycastHit foot;
                            if ((moved || Time.unscaledTime >= nextClockSave) && AboveField(terrain, position) &&
                                TryRoadFoot(position, out foot))
                            {
                                story.roadX=position.x; story.roadY=foot.point.y+.08f; story.roadZ=position.z;
                                nextClockSave=Time.unscaledTime+30f;
                                Save();
                            }
                        }
                        float angle=Vector3.SignedAngle(player.head.forward,offset,Vector3.up);
                        string heading=Mathf.Abs(angle)>135?"behind you":angle>30?"to your right":angle< -30?"to your left":"ahead";
                        display.Say("Bellwake Highroad",nearest==null ? title+"   ·   "+Mathf.CeilToInt(offset.magnitude)+" m "+heading :
                            "E / trigger · Enter "+DistrictTitle(nearest,out _));
                    }
                    yield return null;
                }
                player.MovementLocked=true;
                yield return Fade(0,1);
                display.Hide();
                if (profiler != null) profiler.StartTravel();
                if (string.IsNullOrEmpty(story.roadVisit)) break;
            }
        }
        IEnumerator EnterRoom()
        {
            loading = true;
            if (profiler != null)
                profiler.StartTravel();
            player.MovementLocked = true;
            journalOpen = false;
            focus = null;
            struck = null;
            try
            {
                yield return Fade(0, 1);
                if(initialStars!=null)
                {
                    yield return initialStars;
                    sky.SetTexture("_Stars",initialStars.asset as Cubemap);
                    initialStars=null;
                }
                PrepareRoute();
                string key = InWorks ? story.works.Room.key : InPassage ? atlas.regions[story.room].key : BellwakeJourney.Rooms[story.room];
                if(story.meadowJourney && !checkingTravel)
                {
                    if(story.lastDistrict!="LongMeadow") yield return WalkHighroad("LongMeadow");
                    story.lastDistrict="LongMeadow"; story.onRoad=false;
                    Save();
                    yield return EnterMeadow();
                    yield break;
                }
                if (!checkingTravel && !string.IsNullOrEmpty(story.lastDistrict) && story.lastDistrict!=key)
                    yield return WalkHighroad(key);
                story.lastDistrict=key;
                story.onRoad=false;
                if (!checkingTravel && !InWorks && !InPassage && story.NeedsPilgrimage)
                    yield return WalkPilgrimage();
                bool dawn = story.ending != 0 && !InWorks;
                string theme = dawn ? "Morning" : InWorks ? story.works.Room.theme : key;
                string music = InWorks && !string.IsNullOrEmpty(story.works.Room.score) ? story.works.Room.score : theme;
                yield return ReleaseArea(music);
                var request = Resources.LoadAsync<GameObject>(Path + "Rooms/" + key);
                var panorama = Resources.LoadAsync<Cubemap>(Path + "Skies/" + theme);
                var song = score.clip == null ? Resources.LoadAsync<AudioClip>(Path + "Audio/" + music) : null;
                Dictionary<string, ResourceRequest> pilotCalls = null;
                var forestLoads = new Dictionary<string, ResourceRequest>();
                if (InWorks)
                {
                    foreach (var station in story.works.Room.stations)
                        if (!string.IsNullOrEmpty(station.call) && !forestLoads.ContainsKey(station.sight))
                            forestLoads.Add(station.sight, Resources.LoadAsync<AudioClip>(Path + "Audio/" + station.call));
                    foreach (var visual in story.works.Room.visuals)
                    {
                        if (visual.kind != "perch") continue;
                        if (pilotCalls == null) pilotCalls = new Dictionary<string, ResourceRequest>();
                        pilotCalls.Add(visual.node, Resources.LoadAsync<AudioClip>(Path + "Audio/" + visual.node + "Call"));
                    }
                }
                if (InPassage)
                {
                    var charts=Resources.LoadAsync<TextAsset>(Path+"Charts/"+key);
                    yield return charts;
                    Route.Bind(atlas.regions[story.room],JsonUtility.FromJson<PassageBook>(((TextAsset)charts.asset).text));
                }
                yield return request;
                if (request.asset == null)
                    throw new InvalidOperationException("Missing Bellwake room " + key);
                yield return LoadPaints((GameObject)request.asset);
                outdoors = false;
                set = Instantiate((GameObject)request.asset);
                set.name = key;
                float sliceStart = Time.realtimeSinceStartup;
                foreach (var t in set.GetComponentsInChildren<Transform>(true))
                {
                    if (Time.realtimeSinceStartup - sliceStart >= .003f)
                    {
                        yield return null;
                        sliceStart = Time.realtimeSinceStartup;
                    }
                    nodes[t.name] = t;
                    if (t.name.StartsWith("Rotor") || t.name == "GreatBell" || t.name == "Familiar" ||
                        t.name.StartsWith("Speaker") || t.name.StartsWith("Keeper"))
                        rest[t.name] = t.rotation;
                    if (t.name == "HushWave")
                        waveScale = t.localScale;
                    var r = t.GetComponent<MeshRenderer>();
                    if (r == null)
                        continue;
                    if (t.name == "C_Solids")
                        r.enabled = false;
                    else
                        Paint(r);
                    if (IsCollisionSurface(t.name))
                    {
                        t.gameObject.layer = MeadowWorld.GroundLayer;
                        // Previously imported rooms can still enter play before an editor reimport.
                        if (!t.TryGetComponent<MeshCollider>(out var surface))
                        {
                            surface = t.gameObject.AddComponent<MeshCollider>();
                            surface.sharedMesh = t.GetComponent<MeshFilter>().sharedMesh;
                        }
                    }
                }
                PrepareMovingScenery(key);
                foreach (var pair in nodes)
                {
                    if (!pair.Key.StartsWith("GroveNear")) continue;
                    var near = pair.Value.GetComponent<Renderer>();
                    var far = nodes[pair.Key.Replace("Near","Far")].GetComponent<Renderer>();
                    grove.Add(new GroveCell {near=near,far=far,bounds=near.bounds});
                }
                foreach (var pair in nodes)
                {
                    if (!pair.Key.StartsWith("Hit_")) continue;
                    var stationName = pair.Key.Substring(4);
                    var centre = pair.Value.position;
                    instruments.Add(new SoundingSurface { station = "A_" + stationName, centre = centre,
                        radius = Vector3.Distance(centre, nodes["Edge_" + stationName].position) });
                }
                foreach (var pair in nodes)
                    if (pair.Key.StartsWith("A_") || pair.Key == "WatchInscription")
                        points.Add(pair.Key, display.Label(pair.Value, Label(pair.Key)));
                spawn = nodes["Spawn"].position;
                var dir = nodes["Look"].position - spawn;
                dir.y = 0;
                facing = Quaternion.LookRotation(dir);
                spawn = Arrival();
                SetGroveDetail(spawn);
                if (InWorks && story.works.Room.early) PrepareGuide();
                yield return panorama;
                ApplyLook((Cubemap)panorama.asset);
                if(InWorks)
                {
                    fixtures=story.works.Room.visuals;
                    if (nodes.TryGetValue("HandFork",out handFork) || nodes.TryGetValue("HandWhistle",out handFork)) handFork.localScale *= .49f;
                    if (nodes.TryGetValue("RailStart",out var railStart))
                        railAxis=(nodes["RailEnd"].position-railStart.position).normalized;
                    foreach (var v in fixtures)
                        if (!string.IsNullOrEmpty(v.mount)) nodes[v.node].SetParent(nodes[v.mount],true);
                    fixtureLocations=Array.ConvertAll(fixtures,v=>nodes[v.node].position);
                    fixtureAngles=Array.ConvertAll(fixtures,v=>nodes[v.node].rotation);
                    if (nodes.TryGetValue("Drum",out var drum))
                    {
                        Vector3 axis=nodes["Bearing0"].position-drum.position;
                        for(int j=0;j<3;j++)
                            drumAngles[j]=Vector3.SignedAngle(axis,nodes["Bearing"+j].position-drum.position,Vector3.up);
                    }
                    if (nodes.ContainsKey("Roost0"))
                    {
                        var roosts=new Transform[9];
                        for (int j=0;j<roosts.Length;j++) roosts[j]=nodes["Roost"+j];
                        pilotFlights=new BellwakePilotFlight[fixtures.Length];
                        for (int j=0;j<fixtures.Length;j++)
                        {
                            var v=fixtures[j];
                            if (v.kind != "perch") continue;
                            var call = pilotCalls[v.node];
                            if (!call.isDone) yield return call;
                            pilotFlights[j] = new BellwakePilotFlight(nodes[v.node], nodes[v.node + "Left"],
                                nodes[v.node + "Right"], roosts, nodes["MapNW"].position - nodes["MapSW"].position,
                                v.amount, (AudioClip)call.asset);
                        }
                    }
                    if (forestLoads.Count>0)
                    {
                        beechStrikes = new AudioClip[BeechNotes.Length];
                        for(int i=0;i<BeechNotes.Length;i++)
                        {
                            var strike = Resources.LoadAsync<AudioClip>(Path + "Audio/" + BeechNotes[i]);
                            yield return strike;
                            beechStrikes[i]=(AudioClip)strike.asset;
                        }
                    }
                    foreach (var pair in forestLoads)
                    {
                        yield return pair.Value;
                        var voice = nodes[pair.Key].gameObject.AddComponent<AudioSource>();
                        voice.playOnAwake = false;
                        voice.loop = true;
                        voice.spatialBlend = 1;
                        voice.minDistance = 65;
                        voice.maxDistance = 130;
                        voice.dopplerLevel = 0;
                        voice.volume = .76f;
                        voice.clip = (AudioClip)pair.Value.asset;
                        forestVoices.Add(pair.Key, voice);
                    }
                    AnimateWorks(true);
                }
                Sync();
                player.Teleport(spawn, facing);
                Physics.SyncTransforms();
                if (!checkingTravel) trade.Arrive(key,set,nodes["Spawn"].position,nodes["Terrain"],display.Label,nodes.Values);
                if(song!=null)
                {
                    yield return song;
                    score.clip=(AudioClip)song.asset;
                    score.Play();
                }
                pulseUntil = Time.unscaledTime + 32;
                Save();
                Say(dawn ? "Epilogue" : "Witness book",
                    dawn ? (story.ending == 1 ? "The long watch is over. For the first time, the whole market " +
                                                "takes its turn at " +
                                                    "the bell."
                                              : "At dawn the river sings with a human voice. Tavi has set two " +
                                                "places for breakfast.") +
                            (AtWatershedDesk ? "   •   Open the witness book (J / A or X) for a Watershed invitation." : "")
                    : InPassage || InWorks ? Objective
                    : story.room == 0 && !story.commissioned
                        ? story.works.invited ? Objective : "The morning bell failed to ring. Find Tavi on the path. Look at her and press E or a " +
                              "controller trigger."
                        : "Chapter " + (story.room == 0 ? "home" : story.room.ToString()) + "   /   " +
                              story.Objective(),
                    8);
                yield return Fade(1, 0);
                display.Arrival(RoomTitle);
                if (profiler != null)
                    profiler.Begin(key);
            }
            finally
            {
                loading = false;
                OpeningReady = true;
                player.MovementLocked = false;
                curtainRenderer.enabled = false;
            }
        }
        IEnumerator WalkPilgrimage()
        {
            yield return ReleaseArea();
            trade.enabled=false;
            outdoors=false;
            RenderSettings.skybox=null;
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=new Color(.12f,.13f,.17f);
            display.Hide();
            var request=Resources.LoadAsync<TextAsset>(PilgrimChamber.Root+"Journey");
            yield return request;
            var source=request.asset as TextAsset;
            if (!source) throw new InvalidOperationException("The pilgrimage catalogue is missing.");
            var catalogueJson=source.text;
            Resources.UnloadAsset(source);
            var parsing=System.Threading.Tasks.Task.Run(()=>JsonUtility.FromJson<PilgrimCatalogue>(catalogueJson));
            while (!parsing.IsCompleted) yield return null;
            var catalogue=parsing.GetAwaiter().GetResult();
            catalogueJson=null;
            if (story.pilgrimage==null) story.pilgrimage=new PilgrimCheckpoint();
            var progress=story.pilgrimage;
            progress.Bind(catalogue);
            void MarkCheckpoint()
            {
                if (progress.done) progress.excursion=false;
                progress.active=story.NeedsPilgrimage;
                Save();
            }
            pilgrimChamber=new PilgrimChamber(catalogue,progress,player,display,MarkCheckpoint,chimes);
            pilgrimChamber.WatchPrompt = WatchPrompt;
            Cubemap roadSky=null;
            float previousFar=cam.farClipPlane;
            try
            {
                while (story.NeedsPilgrimage)
                {
                    player.MovementLocked=true;
                    string theme=pilgrimChamber.Theme;
                    if (!score.clip || score.clip.name!=theme)
                    {
                        var priorScore=score.clip;
                        score.Stop();
                        score.clip=null;
                        if (priorScore) Resources.UnloadAsset(priorScore);
                        var music=Resources.LoadAsync<AudioClip>(Path+"Audio/"+theme);
                        yield return music;
                        score.clip=music.asset as AudioClip;
                        if (score.clip) score.Play();
                    }
                    string panorama=pilgrimChamber.Panorama;
                    if (roadSky && roadSky.name!=panorama)
                    {
                        BellwakeDaylight.SetPanorama(sky,null);
                        RenderSettings.skybox=null;
                        Resources.UnloadAsset(roadSky);
                        roadSky=null;
                    }
                    if (panorama!=null && !roadSky)
                    {
                        var horizon=Resources.LoadAsync<Cubemap>(Path+"Skies/"+panorama);
                        yield return horizon;
                        roadSky=horizon.asset as Cubemap;
                        BellwakeDaylight.SetPanorama(sky,roadSky);
                    }
                    bool openAir=pilgrimChamber.OpenAir;
                    RenderSettings.skybox=roadSky ? sky : null;
                    cam.clearFlags=roadSky ? CameraClearFlags.Skybox : CameraClearFlags.SolidColor;
                    // Survey fields have painted horizon geometry. All other chambers are enclosed.
                    daylight.SetHorizon(openAir ? new Color(.38f,.43f,.51f) : new Color(.23f,.19f,.24f),openAir);
                    RenderSettings.fogStartDistance=openAir ? 320 : 24;
                    RenderSettings.fogEndDistance=openAir ? 1150 : pilgrimChamber.FarPlane*1.5f;
                    cam.farClipPlane=pilgrimChamber.FarPlane;
                    yield return pilgrimChamber.PrepareArt();
                    pilgrimChamber.Open();
                    MarkCheckpoint();
                    yield return Fade(1,0);
                    player.MovementLocked=false;
                    display.Arrival(pilgrimChamber.Title);
                    if (profiler!=null) profiler.Begin("Pilgrimage/"+catalogue.dungeons[progress.dungeon].id);
                    while (true)
                    {
                        if (PackFrame()) { yield return null; continue; }
                        if (!pilgrimChamber.BookOpen) CountPlayFrame(ref progress.seconds[progress.dungeon]);
                        bool action=RoadUse();
                        bool book=journal.Read(XRUsage.primaryButton) ||
                            (Keyboard.current!=null && (Keyboard.current.jKey.wasPressedThisFrame ||
                             (pilgrimChamber.BookOpen && Keyboard.current.escapeKey.wasPressedThisFrame)));
                        bool previous=whistle.Read(XRUsage.gripButton,true) ||
                            (Keyboard.current!=null && Keyboard.current.qKey.wasPressedThisFrame);
                        bool depart=WatershedButton();
                        bool readAlbum=AlbumButton();
                        bool readWatch = WatchButton();
                        if (book)
                        {
                            relicAlbum.Close();
                            watchIndex = -1;
                            CloseBookPrint();
                        }
                        else if (pilgrimChamber.BookOpen &&
                                 (HandleWatch(readWatch,action,previous,pilgrimChamber.ShowPage) ||
                                  relicAlbum.Handle(progress,display,readAlbum,action,previous,pilgrimChamber.ShowPage)))
                        {
                            yield return null;
                            continue;
                        }
                        if (depart && pilgrimChamber.BookOpen && story.LeaveWatershed())
                        {
                            pilgrimChamber.MarkFieldCamp();
                            MarkCheckpoint();
                            break;
                        }
                        var next=pilgrimChamber.Tick(action,book,previous);
                        if (next!=PilgrimStep.Stay) break;
                        yield return null;
                    }
                    player.MovementLocked=true;
                    if (profiler!=null) profiler.StartTravel();
                    yield return Fade(0,1);
                }
            }
            finally
            {
                if (roadSky)
                {
                    BellwakeDaylight.SetPanorama(sky,null);
                    RenderSettings.skybox=null;
                    Resources.UnloadAsset(roadSky);
                }
                if (cam) cam.farClipPlane=previousFar;
                pilgrimChamber?.Dispose();
                pilgrimChamber=null;
            }
        }
        IEnumerator LoadPaints(GameObject model)
        {
            var pending = new Dictionary<string, ResourceRequest>();
            foreach (var renderer in model.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (renderer.name == "C_Solids") continue;
                foreach (var slot in renderer.sharedMaterials)
                {
                    if (slot == null || paints.ContainsKey(slot.name) || pending.ContainsKey(slot.name)) continue;
                    pending.Add(slot.name, Resources.LoadAsync<Texture2D>(Path + "Textures/" + slot.name));
                }
            }
            var shader = Shader.Find("Wizzard/BellwakePaint");
            foreach (var entry in pending)
            {
                if (!entry.Value.isDone) yield return entry.Value;
                var texture = entry.Value.asset as Texture2D;
                if (texture == null) throw new InvalidOperationException("Unmapped Bellwake paint " + entry.Key);
                var paint = new Material(shader) { name = entry.Key, mainTexture = texture };
                if (entry.Key == "WindowDark" || entry.Key == "WindowLight")
                    paint.SetFloat("_Window",entry.Key == "WindowLight" ? .95f : .60f);
                if (entry.Key.EndsWith("Ground",StringComparison.Ordinal) && entry.Key != "SillwaterOfficeGround")
                {
                    if (groundBrush == null) groundBrush = Resources.Load<Texture2D>(Path+"Textures/GroundBrush");
                    if (groundPrints == null) groundPrints = JsonUtility.FromJson<GroundPrints>(Resources.Load<TextAsset>(Path+"GroundPrints").text);
                    paint.EnableKeyword("BELLWAKE_GROUND");
                    paint.SetTexture("_GroundBrush",groundBrush);
                    paint.SetFloat("_GroundProfile",groundPrints.Profile(entry.Key.Substring(0,entry.Key.Length-"Ground".Length)));
                }
                if (entry.Key == "ShopWindows") paint.EnableKeyword("BELLWAKE_SHOP_WINDOW");
                if (entry.Key == "KilnFire")
                {
                    paint.EnableKeyword("BELLWAKE_KILN");
                    paint.SetFloat("_Glow", .76f);
                }
                if (entry.Key == "ResidentCloth" || entry.Key == "TaviAtelier")
                {
                    paint.EnableKeyword("BELLWAKE_PORTRAIT");
                    paint.SetFloat("_TaviPortrait", entry.Key == "TaviAtelier" ? 1f : 0f);
                }
                if (entry.Key == "RoadSorrel" || entry.Key == "BanksidePlants") paint.EnableKeyword("BELLWAKE_CUTOUT");
                if (entry.Key == "SeaGlass" || entry.Key == "Amber") paint.SetFloat("_Glow", .88f);
                paints.Add(entry.Key, paint);
            }
        }
        void Paint(Renderer renderer)
        {
            var slots = renderer.sharedMaterials;
            for (int i = 0; i < slots.Length; i++)
                if (slots[i] != null) slots[i] = paints[slots[i].name];
            renderer.sharedMaterials = slots;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        Vector3 Arrival()
        {
            string camp = InWorks ? story.works.camp : null;
            return !string.IsNullOrEmpty(camp) && camp.StartsWith("Rest") && nodes.TryGetValue(camp,out var at)
                ? at.position : nodes["Spawn"].position;
        }
        void PrepareMovingScenery(string key)
        {
            if (key == watch.coda.room && nodes.TryGetValue("WatchInscription", out watchInscription) &&
                nodes.TryGetValue("WatchScript", out var script))
            {
                watchScript = script.GetComponent<Renderer>();
                UpdateWatchScript();
            }
            houses.Bind(key, nodes, set.transform);
            if (key=="Bellmarket")
            {
                // Tavi stands just inside the western lantern's pool. Reuse the
                // warm glazing tint on her three animated parts without adding a light.
                var reflectedLight=new MaterialPropertyBlock();
                reflectedLight.SetFloat("_Window",.30f);
                reflectedLight.SetFloat("_Glow",.10f);
                foreach (string part in new[] {"Speaker","SpeakerArm","SpeakerHead"})
                    if (nodes.TryGetValue(part,out var bodyPart) && bodyPart.TryGetComponent<MeshRenderer>(out var renderer))
                        renderer.SetPropertyBlock(reflectedLight);
            }
            if (nodes.TryGetValue("MillWheel",out var wheel))
                wheel.gameObject.AddComponent<BellwakeWaterwheel>().Initialize(nodes["WheelAxle"].position-wheel.position,story);
            if (nodes.ContainsKey("MillSails"))
                set.AddComponent<BellwakeMarketLife>().Initialize(nodes,daylight,player.head);
        }
        void ApplyLook(Cubemap panorama)
        {
            int r = story.room;
            ColorUtility.TryParseHtmlString("#" + Horizon[r], out Color horizon);
            if (story.ending != 0)
                horizon = new Color(.94f, .79f, .61f);
            if (InWorks && !string.IsNullOrEmpty(story.works.Room.fog)) ColorUtility.TryParseHtmlString(story.works.Room.fog,out horizon);
            if (InWorks && story.works.Room.key == "Wrenfall") ColorUtility.TryParseHtmlString("#b7d2c2", out horizon);
            BellwakeDaylight.SetPanorama(sky,panorama);
            RenderSettings.skybox = sky;
            cam.clearFlags = CameraClearFlags.Skybox;
            RenderSettings.fog = true;
            daylight.SetHorizon(horizon,BellwakeDaylight.IsOutdoor(panorama));
            RenderSettings.fogStartDistance = RoomRadius * .9f;
            RenderSettings.fogEndDistance = RoomRadius * 3.4f;
        }
        string Label(string id)
        {
            if (id == "WatchInscription") return "Etched cup";
            if (InWorks && story.works.returnTicket && story.works.Room.key=="RowanHollow" && id=="A_Gate") return "Return to Bellmarket";
            if (InWorks) return story.works.returnTicket && story.works.Room.middle && id=="A_Gate" ? "Use your return ticket" : story.works.Station(id).label;
            if (InPassage) return Route.Label(id);
            switch (id)
            {
            case "A_MorningSong": return "Ina’s music box";
            case "A_Talk":
                return story.room == 4 && story.strikes == 3 ? "Ina" : BellwakeJourney.Speakers[story.room];
            case "A_Ina":
                return "Ina";
            case "A_RoadBook": return "Letters from the public road";
            case "A_Nameplate": return "Fourth hand";
            case "A_Roster":
                return "Watch roster";
            case "A_Letter":
                return "Witness leaf";
            case "A_Gate":
                return story.ending != 0 ? "Begin again" : "Way arch";
            case "A_WoodWalk": return "Rowan Hollow school path";
            case "A_FenPass": return "Drift Fen return fare";
            case "A_Packet": return "Sillwater packet counter";
            case "A_Playhouse": return "Paper theatre door";
            case "A_Meadow":
                return "Long Meadow";
            case "A_End0":
                return "Share the watch";
            case "A_End1":
                return "Free the voice";
            case "A_Lens":
                return "Casting cup";
            default:
                return story.KeyName(id[id.Length - 1] - '0');
            }
        }
        static void Active(Transform t, bool active)
        {
            if (t.gameObject.activeSelf != active)
                t.gameObject.SetActive(active);
        }
        void Toggle(string id, bool active)
        {
            if (nodes.TryGetValue(id, out var t))
                Active(t, active);
        }
        Vector3 trailStart;
        float trailTime;
        string movingTrail;
        Vector3 ChartPoint(int tile)
        {
            Vector3 nw=nodes["NW"].position;
            return nw + (nodes["NE"].position-nw)*(tile%7/6f) + (nodes["SW"].position-nw)*(tile/7/6f);
        }
        void AnimateWorks(bool snap)
        {
            float mix=snap?1:1-Mathf.Exp(-Time.deltaTime*8);
            for(int i=0;i<fixtures.Length;i++)
            {
                var v=fixtures[i];var t=nodes[v.node];int n=story.works.Signal(v.signal);
                if(v.kind=="perch") { pilotFlights[i].Update(n,story.works.Signal(v.visibleSignal)!=0,snap,Time.deltaTime); continue; }
                if(v.kind=="show") { Active(t,n==v.match && (string.IsNullOrEmpty(v.visibleSignal) || story.works.Signal(v.visibleSignal)!=0) && (v.node!="CrewAshore" || voyageFraction>=1)); continue; }
                if (v.kind=="pointer")
                {
                    t.rotation=Quaternion.Slerp(t.rotation,Quaternion.AngleAxis(drumAngles[n],Vector3.up)*fixtureAngles[i],mix);
                    continue;
                }
                if (v.kind=="slide")
                {
                    if (!string.IsNullOrEmpty(v.visibleSignal)) Active(t,story.works.Signal(v.visibleSignal)!=0);
                    float height=string.IsNullOrEmpty(v.stack) ? 0 : v.rise*story.works.Signal(v.stack);
                    var target=fixtureLocations[i]+railAxis*(v.amount*n)+Vector3.up*height;
                    t.position=Vector3.Lerp(t.position,target,mix);
                    continue;
                }
                if (v.kind == "voyage")
                {
                    voyageFraction = snap ? n : Mathf.MoveTowards(voyageFraction,n,Time.deltaTime/v.amount);
                    Vector3 turn = nodes[v.node+"Turn"].position;
                    Vector3 from = Vector3.Lerp(fixtureLocations[i],turn,voyageFraction);
                    Vector3 to = Vector3.Lerp(turn,nodes[v.node+"Berth"].position,voyageFraction);
                    t.position = Vector3.Lerp(from,to,voyageFraction);
                    continue;
                }
                if(v.kind=="lift") t.position=Vector3.Lerp(t.position,fixtureLocations[i]+Vector3.up*(v.amount*n),mix);
                else
                {
                    Vector3 axis=v.kind=="turn"?Vector3.up:facing*Vector3.forward;
                    t.rotation=Quaternion.Slerp(t.rotation,Quaternion.AngleAxis(n*v.amount,axis)*fixtureAngles[i],mix);
                }
            }
        }
        void Sync()
        {
            if(InWorks)
            {
                motionLeft = fixtures.Length==0 ? 0 : 1.65f;
                foreach(var v in fixtures)
                    if (v.kind=="perch") motionLeft=Mathf.Max(motionLeft,v.amount+.15f);
                    else if (v.kind=="voyage")
                        motionLeft=Mathf.Max(motionLeft,Mathf.Abs(story.works.Signal(v.signal)-voyageFraction)*v.amount+.1f);
                AnimateWorks(false); SyncFinds(); return;
            }
            if (InPassage)
            {
                int page=Route.Page;
                var paint=paints[Route.region.key+"Chart"];
                paint.mainTextureScale=new Vector2(1f/3,1f/3);
                paint.mainTextureOffset=new Vector2(page%3/3f,(2-page/3)/3f);
                nodes["Pawn"].position=ChartPoint(Route.Piece.p);
                Toggle("Cargo",Route.Piece.c>=0);
                if (Route.Piece.c>=0) nodes["Cargo"].position=ChartPoint(Route.Piece.c);
                Toggle("GateLight",Route.Done);
                return;
            }
            bool memorial=story.ending!=0 && story.works.Remembered(worksPlan,"named");
            bool publicRoad = story.ending!=0 && story.works.Signal("RainCourtArch")==1;
            Toggle("RoadBook",publicRoad);
            Toggle("A_RoadBook",publicRoad);
            Toggle("NightRoll",memorial);Toggle("A_Nameplate",memorial);
            bool gate = story.room == 0 ? story.commissioned : story.Solved && story.room < 4;
            Toggle("GateLight", gate);
            Toggle("Ina", story.ending == 2);
            Toggle("A_Ina", story.ending == 2);
            Toggle("Roster", story.ending == 1);
            Toggle("A_Roster", story.ending == 1);
            Toggle("HushWave", story.room == 4 && story.challenged && !story.Solved);
            for (int i = 0; i < 3; i++)
            {
                Toggle("Stray" + i, story.BeamCount == i + 1);
                Toggle("Call" + i, story.room == 4 && story.challenged && !story.Solved && story.CalledKey == i);
                Toggle("Flow" + i, (story.water & (1 << i)) != 0);
                Toggle("Choice" + i, story.room == 4 && story.strikes == 3);
                Toggle("A_End" + i, story.room == 4 && story.strikes == 3);
                if (story.room == 3)
                {
                    var t = nodes["Rotor" + i];
                    bool changed = (story.lenses & (1 << i)) != 0;
                    // Lenses 1 and 2 initially deflect outward. The last starts aimed away too.
                    bool quarter = !changed;
                    t.rotation = Quaternion.AngleAxis(quarter ? 90 : 0, Vector3.up) * rest[t.name];
                }
            }
            for (int i = 0; i < 4; i++)
                Toggle("Ray" + i, i < story.BeamCount);
            if (story.room == 4)
            {
                Toggle("A_Gate", false);
                points["A_Talk"].text = Label("A_Talk");
            }
        }
        void CountPlayFrame(ref float seconds)
        {
            float delta = Time.unscaledDeltaTime;
            if (Application.isFocused && !journalOpen && (story.ending == 0 || story.pilgrimage?.excursion == true) && delta > 0 && delta < 1)
                seconds += delta;
        }
        bool VisitDoor(bool action, Transform storyTarget = null)
        {
            bool wasInside = houses.Inside;
            bool handled = houses.Tick(action && !player.HeadObstructed, storyTarget);
            if (wasInside != houses.Inside) trade.enabled = !houses.Inside;
            if (handled) lastHint = null;
            return handled;
        }
        bool PackFrame()
        {
            bool allowed=!journalOpen && !speaking && !player.MovementLocked && !player.HeadObstructed &&
                !houses.Reading && (pilgrimChamber==null || !pilgrimChamber.BookOpen);
            if(!inventory.Tick(allowed,story,watch)) return false;
            // Consume world-action edges while hands are handling the inventory.
            use.Read(XRUsage.triggerButton); whistle.Read(XRUsage.gripButton,true);
            journal.Read(XRUsage.primaryButton); AlbumButton(); WatchButton(); WatershedButton();
            display.Hide(); lastHint=null; hadPalm[0]=hadPalm[1]=false;
            return true;
        }
        void Update()
        {
            if (player == null || inventory == null || loading || checkingTravel || PackFrame() || (player.MovementLocked && !speaking))
                return;
            int slot=outdoors ? BellwakeJourney.Rooms.Length+atlas.regions.Length :
                InWorks ? BellwakeJourney.Rooms.Length+atlas.regions.Length+1+story.works.chamber :
                InPassage ? BellwakeJourney.Rooms.Length+story.room : story.room;
            CountPlayFrame(ref story.secondsByPlace[slot]);
            bool action = use.Read(XRUsage.triggerButton) ||
                          (Keyboard.current != null && Keyboard.current.eKey.wasPressedThisFrame);
            bool book = journal.Read(XRUsage.primaryButton) ||
                        (Keyboard.current != null && Keyboard.current.jKey.wasPressedThisFrame);
            bool call = whistle.Read(XRUsage.gripButton, true) ||
                        (Keyboard.current != null && Keyboard.current.qKey.wasPressedThisFrame);
            if (speaking)
            {
                display.TickDialogue(BellwakeTitle.LettersPerSecond);
                pulseUntil += Time.unscaledDeltaTime;
                if (action && display.Typing) { display.FinishDialogue(); return; }
                if (action || book || (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame))
                    EndDialogue();
                if (!book) return;
                action = false;
            }
            if (player.HeadObstructed && !journalOpen)
            {
                action = false;
                call = false;
            }
            if ((houses.Inside || outdoors) && VisitDoor(action)) return;
            if (outdoors)
            {
                if (sign == null || !sign.activeInHierarchy ||
                    Vector3.Distance(player.head.position, sign.transform.position + Vector3.up) > 4.3f)
                {
                    if (lastHint == "trail")
                    {
                        display.Hide();
                        lastHint = null;
                    }
                    return;
                }
                if (lastHint != "trail")
                {
                    display.Say("Bellmarket trail", "Press E or a trigger to return to Bellwake.");
                    lastHint = "trail";
                }
                if (action)
                {
                    story.meadowJourney=false;
                    StartCoroutine(EnterRoom());
                }
                return;
            }
            if (set == null)
                return;
            if (book)
            {
                journalOpen = !journalOpen;
                watchIndex = -1;
                relicAlbum.Close();
                trade.enabled = !journalOpen;
                hadPalm[0] = hadPalm[1] = false;
                if (!journalOpen) CloseBookPrint();
                StopObserving();
                lastHint = null;
                messageUntil = 0;
                if (journalOpen)
                {
                    journalPage = -1;
                    ShowBook();
                }
            }
            if (grove.Count>0) SetGroveDetail(player.head.position);
            if (handFork!=null) PoseFork();
            bool visit = WatershedButton();
            bool readAlbum = AlbumButton();
            bool readWatch = WatchButton();
            if (journalOpen)
            {
                pulseUntil += Time.unscaledDeltaTime;
                if (HandleWatch(readWatch,action,call,ShowBook)) return;
                if (relicAlbum.Handle(story.pilgrimage,display,readAlbum,action,call,ShowBook)) return;
                if (visit && journalPage < 0 && AtWatershedDesk && story.VisitWatershed())
                {
                    CloseBookPrint();
                    Save();
                    StartCoroutine(EnterRoom());
                    return;
                }
                if (action)
                {
                    do
                    {
                        journalPage++;
                    } while (journalPage < 5 && (story.letters & (1 << journalPage)) == 0);
                    if (journalPage == 5 && (!InWorks || story.works.Room.homeRoom>0 || story.works.Room.early || story.works.Room.prologue || story.works.Room.middle)) journalPage++;
                    if (journalPage == 6 && !HasFloodBook) journalPage++;
                    if (journalPage == 7 && story.works.KitchenJournal().Length == 0) journalPage++;
                    if (journalPage == 8 && !story.works.Remembered(worksPlan, "parishSigned")) journalPage++;
                    if (journalPage == 9 && story.works.Signal("pilotNo")!=3) journalPage++;
                    if (journalPage == 10 && story.works.Signal("glassProof")!=3) journalPage++;
                    if (journalPage == 11 && story.works.Signal("dawnStep")!=10) journalPage++;
                    if (journalPage == 12 && !story.works.RestoredWood) journalPage++;
                    var accounts = worksPlan.reliefAccounts;
                    while (journalPage >= 13 && journalPage < 13 + accounts.Length &&
                           story.works.Signal(accounts[journalPage - 13].key + "Mark") == 0)
                        journalPage++;
                    if (journalPage >= 13 + accounts.Length) journalPage = -1;
                    ShowBook();
                }
                return;
            }
            if (guide != null) { if (call) CallGuide(); FlyGuide(); }
            else if (call && InWorks && story.works.Room.key=="DriftFen") SoundFork();
            FindFocus();
            Transform storyTarget = null;
            if (focus != null) nodes.TryGetValue(focus, out storyTarget);
            if (VisitDoor(action, storyTarget)) return;
            if (call && InWorks && story.works.Room.key=="GlassRookery")
            {
                forkRang=Time.unscaledTime;
                if (story.works.Signal("rookWarden")==0) Say("Pilot whistle","Orla keeps the whistle beside the south lodge.");
                else if (focus!=null && focus.Length==4 && focus.StartsWith("A_P") && char.IsDigit(focus[3])) { Interact(focus); action=false; }
                else Say("Pilot whistle","Face the numbered brass plate on a nearby perch, then whistle.",5);
            }
            AnimateSet();
            float now = Time.unscaledTime;
            if (instruments.Count != 0)
            {
                string left = PalmStrike(0, player.leftHand.position);
                string right = PalmStrike(1, player.rightHand.position);
                if (left != null) { Interact(left, 0); return; }
                if (right != null) { Interact(right, 1); return; }
            }
            if (action && focus != null)
            {
                Interact(focus);
                return;
            }
            if (story.room == 4 && story.challenged && !story.Solved && now >= pulseUntil)
            {
                var line = story.Miss();
                notes.PlayOneShot(chimes[3]);
                pulseUntil = now + 24;
                Sync();
                Save();
                Say("The hollow toll", line, 5);
            }
            if (observation != null && !string.IsNullOrEmpty(observation.call))
            {
                string hint=ListeningHint();
                if (lastHint!=hint)
                {
                    display.Say(observation.label,hint);
                    lastHint=hint;
                }
            }
            else if (now >= messageUntil)
            {
                bool fighting = story.room == 4 && story.challenged && !story.Solved;
                string id = focus ?? (fighting ? "toll" : "idle");
                int seconds = Mathf.Max(0, Mathf.CeilToInt(pulseUntil - now));
                if (id != lastHint || (fighting && seconds != lastSecond))
                {
                    lastSecond = seconds;
                    if (fighting)
                        display.Say(
                            "Answer " + story.KeyName(story.CalledKey) + "   /   " + seconds + "s",
                            (3 - story.wounds) + " breaths left. " +
                                (focus != null ? "Trigger or E   /   " + Label(focus) : "Find the glowing seal."));
                    else if (focus != null)
                        display.Say(Label(focus), nodes.ContainsKey("Hit_" + focus.Substring(2)) && XRSettings.isDeviceActive
                            ? "Strike with either palm or press a trigger." : "Trigger or E to interact   •   A/X or J for your journal");
                    else
                        display.Hide();
                    lastHint = id;
                }
            }
            if (now >= cameraCheck)
            {
                cameraCheck = now + .2f;
                // The playable terrain is square, with the spawn 14 metres behind its centre.
                Vector3 centre = nodes["Spawn"].position + facing * Vector3.forward * 14, p = player.head.position - centre;
                if (Mathf.Max(Mathf.Abs(p.x), Mathf.Abs(p.z)) > RoomRadius + .6f || p.y < -.5f)
                    player.Teleport(spawn, facing);
            }
        }
        Transform guide;
        readonly List<Vector3> flight = new List<Vector3>();
        Vector3 flightPosition;
        int flightLeg;
        Quaternion leftWingRest, rightWingRest;
        void PrepareGuide()
        {
            guide = new GameObject("Waywren").transform;
            guide.SetParent(set.transform, false);
            foreach (string part in new[] { "GuideBird", "GuideLeft", "GuideRight" })
                nodes[part].SetParent(guide, true);
            leftWingRest = nodes["GuideLeft"].localRotation;
            rightWingRest = nodes["GuideRight"].localRotation;
            guide.gameObject.SetActive(false);
        }
        Vector2 SurveyPosition(Vector3 position)
        {
            var origin = nodes["MapSW"].position;
            var east = nodes["MapSE"].position - origin;
            var north = nodes["MapNW"].position - origin;
            return new Vector2(Vector3.Dot(position-origin, east)/east.sqrMagnitude,
                               Vector3.Dot(position-origin, north)/north.sqrMagnitude);
        }
        string uncoveredFind;
        Transform handFork;
        float forkRang = -10f;
        void PoseFork()
        {
            bool vrMode = XRSettings.isDeviceActive;
            bool whistle=handFork.name=="HandWhistle";
            bool equipped = story.works.Signal(whistle?"rookWarden":"fenFork") != 0;
            Toggle(whistle?"BenchWhistle":"BenchFork", !equipped);
            bool visible = equipped && !journalOpen && (!vrMode || player.PalmTracked(0));
            Active(handFork,visible);
            if (!visible) return;
            Transform anchor = vrMode ? player.leftHand : player.head;
            Vector3 offset = vrMode ? new Vector3(0,.018f,.045f) : new Vector3(-.23f,-.32f,.47f);
            float age = Time.unscaledTime-forkRang;
            float shake = age<.85f ? 6.3f*Mathf.Exp(-age*5)*Mathf.Sin(age*49) : 0;
            handFork.SetPositionAndRotation(anchor.position+anchor.rotation*offset, anchor.rotation*Quaternion.Euler(vrMode?26:30,0,shake));
        }
        static readonly string[] relativeBearings = { "ahead", "ahead to your right", "to your right", "behind you to the right", "behind you", "behind you to the left", "to your left", "ahead to your left" };

        void SyncFinds()
        {
            foreach (var station in story.works.Room.stations)
            {
                if (string.IsNullOrEmpty(station.search)) continue;
                bool shown = station.id == uncoveredFind && story.works.Signal(station.evidence) == 0;
                Toggle(station.search, shown);
                Toggle(station.id, shown);
            }
        }

        void SoundFork()
        {
            const string title = "Willa’s sounding fork";
            if (story.works.Signal("fenFork")==0) { Say(title,"Willa has the fork at the ferry."); return; }
            forkRang=Time.unscaledTime;
            float nearest = float.PositiveInfinity;
            WorksStation match = null;
            Vector3 reply = default;
            foreach (var station in story.works.Room.stations)
            {
                if (string.IsNullOrEmpty(station.search) || story.works.Signal(station.evidence)!=0) continue;
                Vector3 delta = nodes[station.id].position-player.head.position;
                if (delta.sqrMagnitude >= nearest) continue;
                nearest=delta.sqrMagnitude; match=station; reply=delta;
            }
            if (match==null) { Say(title,"Four loads marked. Only the wind answers now."); return; }
            float distance=Mathf.Sqrt(nearest);
            bool found=distance<=3.35f && Mathf.Abs(reply.y)<2.4f;
            uncoveredFind=found ? match.id : null;
            SyncFinds();
            notes.PlayOneShot(chimes[found?2:distance<13?1:0]);
            if (found) { Say(title,"The ground rings clear. Look down and lift the "+match.label.ToLowerInvariant()+"."); return; }
            Vector3 facingFlat=Vector3.ProjectOnPlane(player.head.forward,Vector3.up);
            float angle=Vector3.SignedAngle(facingFlat,Vector3.ProjectOnPlane(reply,Vector3.up),Vector3.up);
            int sector=(Mathf.RoundToInt(angle/45)+8)%8;
            string strength=distance<13?"A strong reply ":distance<32?"A soft reply ":"A distant reply ";
            Say(title,strength+relativeBearings[sector]+". Ring again after moving.",6);
        }

        void CallGuide()
        {
            var uv = SurveyPosition(player.head.position);
            int cell = Mathf.Clamp(Mathf.FloorToInt(uv.x*15),0,14) +
                       15*Mathf.Clamp(Mathf.FloorToInt(uv.y*15),0,14);
            var cells = story.works.GuideTrail(cell);
            if (cells.Count == 0) return;
            var origin = nodes["MapSW"].position;
            var east = nodes["MapSE"].position - origin;
            var north = nodes["MapNW"].position - origin;
            flight.Clear();
            foreach (int id in cells)
            {
                var point = origin + east*((id%15+.5f)/15) + north*((id/15+.5f)/15);
                point.y = story.works.Room.ground[id] + 1.66f;
                flight.Add(point);
            }
            flightLeg = 0;
            flightPosition = player.head.position + player.head.forward*.55f;
            guide.position = flightPosition;
            guide.gameObject.SetActive(true);
        }
        void FlyGuide()
        {
            if (!guide.gameObject.activeSelf) return;
            if (flightLeg < flight.Count)
            {
                var target = flight[flightLeg];
                var heading = target-flightPosition;
                heading.y = 0;
                if (heading.sqrMagnitude > .002f)
                    guide.rotation = Quaternion.LookRotation(heading);
                flightPosition = Vector3.MoveTowards(flightPosition,target,3.4f*Time.deltaTime);
                if ((flightPosition-target).sqrMagnitude < .0001f) flightLeg++;
            }
            guide.position = flightPosition + Vector3.up*(.05f*Mathf.Sin(Time.time*5));
            float wing = 28*Mathf.Sin(Time.time*18);
            nodes["GuideLeft"].localRotation = Quaternion.AngleAxis(wing,Vector3.forward)*leftWingRest;
            nodes["GuideRight"].localRotation = Quaternion.AngleAxis(-wing,Vector3.forward)*rightWingRest;
        }
        void CloseBookPrint()
        {
            requestedPrint = null;
            display.ClearSurvey();
            if (currentPrint == null) return;
            Resources.UnloadAsset(currentPrint);
            currentPrint = null;
        }
        void OpenBookPrint(string key)
        {
            requestedPrint = key;
            if (printLoading) return;
            printLoading = true;
            var request = Resources.LoadAsync<Texture2D>(Path + "Letters/" + key);
            request.completed += _ =>
            {
                printLoading = false;
                var image = request.asset as Texture2D;
                if (this != null && requestedPrint == key)
                {
                    currentPrint = image;
                    if (image != null) display.Survey(image, preserveAspect: watchIndex >= 0);
                    return;
                }
                if (image != null) Resources.UnloadAsset(image);
                if (this != null && requestedPrint != null) OpenBookPrint(requestedPrint);
            };
        }
        string WatchPrompt => story.gloamWatch == 0 ? "" :
            "\nG / right grip · The Gloam Watch (" + watch.Count(story.gloamWatch) + "/3)" +
            (story.gloamCoda ? " · Coda recorded" : story.gloamWatch == 7 ? " · Watchlight worn" : "");
        void SyncWatchlight()
        {
            bool worn = story.gloamWatch == 7;
            if (worn && watchlight == null)
                watchlight = BellwakeModels.Wayfarer("Watchlight", player.body);
            if (watchlight != null && watchlight.activeSelf != worn) watchlight.SetActive(worn);
        }
        string KeepWatchPage(GloamPage page)
        {
            if (page == null || !story.KeepGloamPage(page.bit)) return null;
            ChimeWatch();
            SyncWatchlight();
            if (story.gloamWatch == 7) return page.speaker + " · Third page · Watchlight worn";
            return page.speaker + " · Gloam Watch page kept in your book";
        }
        void ChimeWatch()
        {
            if (!watchChime) watchChime = Resources.Load<AudioClip>(Path + "Audio/GloamChime");
            if (watchChime) notes.PlayOneShot(watchChime);
        }
        void UpdateWatchScript()
        {
            if (watchScript == null) return;
            bool readable = story.gloamCoda || (story.gloamWatch == 7 &&
                (watchInscription.position - player.head.position).sqrMagnitude <= WatchReach * WatchReach);
            if (watchScript.enabled != readable) watchScript.enabled = readable;
        }
        void ReadInscription()
        {
            if (story.gloamWatch != 7)
            {
                Speak("Etched cup", watch.coda.hint);
                return;
            }
            bool first = story.RecordGloamCoda();
            if (first)
            {
                ChimeWatch();
                UpdateWatchScript();
                Save();
            }
            Speak(watch.coda.title + (first ? " · Coda kept" : ""), watch.coda.text);
        }
        bool HandleWatch(bool toggle, bool next, bool previous, Action back)
        {
            if (toggle && watchIndex >= 0)
            {
                watchIndex = -1;
                CloseBookPrint();
                back();
                return true;
            }
            if (watchIndex < 0)
            {
                if (!toggle || story.gloamWatch == 0) return false;
                watchIndex = watch.NextOwned(story.gloamWatch, story.gloamCoda, -1, 1);
                relicAlbum.Close();
            }
            else
            {
                if (!previous && !next) return true;
                int other = watch.NextOwned(story.gloamWatch, story.gloamCoda, watchIndex, previous ? -1 : 1);
                if (other == watchIndex) return true;
                watchIndex = other;
                if (!watchPaper) watchPaper = Resources.Load<AudioClip>(Path + "Audio/GloamPaper");
                if (watchPaper) notes.PlayOneShot(watchPaper);
            }
            var page = watchIndex == watch.pages.Length ? watch.coda : watch.pages[watchIndex];
            string clue = page.bit == 4 && story.gloamWatch == 7 && !story.gloamCoda ? "\n" + watch.coda.clue : "";
            CloseBookPrint();
            display.Say(page.speaker + " · " + page.title + "   " + (watchIndex + 1) + (story.gloamCoda ? "/4" : "/3"),
                        page.text + clue + "\nE / trigger · Next    Q / left grip · Previous" +
                        "\nG / right grip · Back    J / A or X · Close");
            OpenBookPrint(page.plate);
            return true;
        }
        void ShowBook()
        {
            CloseBookPrint();
            if (journalPage < 0)
            {
                display.Say("Witness book   /   " + story.LeafCount + " of 5 leaves   /   " + story.PlayTime(),
                            (AtWatershedDesk ? (story.pilgrimage == null ? "Invitation to the Watershed" : "Resume the Watershed") +
                             " · V / B or Y to travel. Your ending is kept." : Objective) +
                            "   •   Trigger/E to turn a page. A/X or J to close." +
                            WatchPrompt + (WatershedAlbum.HasRecords(story.pilgrimage) ? "\n" + WatershedAlbum.Prompt : ""));
                if (InWorks && nodes.ContainsKey("MapSW"))
                {
                    string sheet = nodes.ContainsKey("Roost0") && story.works.Signal("rookWarden")!=0
                        ? "Page"+story.works.Signal("pilotNo") : "Survey";
                    display.Survey(paints[story.works.Room.key+sheet].mainTexture,
                                   SurveyPosition(player.head.position));
                    foreach (var station in story.works.Room.stations)
                        if (!string.IsNullOrEmpty(station.call) && story.works.Signal(station.evidence)!=0)
                            display.AddBearing(SurveyPosition(nodes[station.id].position),
                                SurveyPosition(nodes[station.sight].position),station.call);
                }
            }
            else if (journalPage >= 13)
            {
                var account = worksPlan.reliefAccounts[journalPage - 13];
                display.Say(account.title, account.Entry(story.works.Signal(account.key + "SecondAccount") != 0, story.ending));
            }
            else if (journalPage == 12)
            {
                display.Say("Linn’s school linen",worksPlan.woodEntry);
                OpenBookPrint("RowanLinen");
            }
            else if (journalPage == 11)
                display.Say("Ina’s kitchen song",worksPlan.dawnEntry);
            else if (journalPage == 10)
            {
                display.Say("Ossa’s contact sheet", worksPlan.pressEntry);
                OpenBookPrint("ContactSheet");
            }
            else if (journalPage == 9)
            {
                display.Say("Ash’s reed tube", worksPlan.pilotMail);
                OpenBookPrint("Tavi");
            }
            else if (journalPage == 8)
                display.Say("Three houses of Sillwater", worksPlan.parishLedger);
            else if (journalPage == 7)
                display.Say("The supper call", story.works.KitchenJournal());
            else if (journalPage == 6)
                display.Say(worksPlan.logTitle,worksPlan.logEntry);
            else if (journalPage==5 && InWorks)
                display.Say("The fourth hand",story.works.Register());
            else
                display.Say(BellwakeJourney.Titles[journalPage], BellwakeJourney.Leaf(journalPage));
        }
        float ListeningAngle()
        {
            Vector3 source = nodes[observation.sight].position - player.head.position;
            return Vector3.SignedAngle(Vector3.ProjectOnPlane(player.head.forward, Vector3.up),
                Vector3.ProjectOnPlane(source, Vector3.up), Vector3.up);
        }
        string ListeningHint()
        {
            float angle = ListeningAngle();
            if (Mathf.Abs(angle)<14) return "The call is straight ahead. Use the trigger or E to record it.";
            return angle>0 ? "Turn right toward the call." : "Turn left toward the call.";
        }
        bool BearingClear()
        {
            if (!string.IsNullOrEmpty(observation.call)) return Mathf.Abs(ListeningAngle()) < 14;
            Vector3 eye = player.head.position;
            Vector3 target = nodes[observation.sight].position - eye;
            Vector3 line = target.normalized;
            if (Vector3.Dot(player.head.forward,line) < .9984f) return false;
            if (!Physics.Raycast(eye+line*3.2f,line,out RaycastHit hit,target.magnitude-4.3f,
                                 player.surfaces,QueryTriggerInteraction.Ignore)) return true;
            Vector3 local = set.transform.InverseTransformPoint(hit.point);
            return hit.collider.name=="C_Solids" && Mathf.Max(Mathf.Abs(local.x),Mathf.Abs(local.z)) >= RoomRadius-.35f;
        }
        void FindFocus()
        {
            focus = null;
            if (player.HeadObstructed) return;
            if (observation != null)
            {
                if (Vector3.Distance(nodes[observation.id].position,player.head.position) <= 4.3f)
                {
                    focus = observation.id;
                    return;
                }
                StopObserving();
            }
            float nearest = float.MaxValue;
            bool leftTracked = player.PalmTracked(0), rightTracked = player.PalmTracked(1);
            Vector3 eye=player.head.position, heading=player.head.forward;
            Vector3 left=player.leftHand.position, right=player.rightHand.position;
            foreach (var pair in points)
            {
                Transform t = nodes[pair.Key];
                if (!t.gameObject.activeSelf)
                    continue;
                Vector3 position=t.position, delta=position-eye;
                float squared=delta.sqrMagnitude;
                bool close = squared < 81;
                if (pair.Value.gameObject.activeSelf != close) pair.Value.gameObject.SetActive(close);
                if (!close)
                    continue;
                float distance=Mathf.Sqrt(squared);
                display.Face(pair.Value);
                if (t == watchInscription && distance > WatchReach) continue;
                bool hand =
                    (leftTracked && (left - position).sqrMagnitude < .8f) ||
                    (rightTracked && (right - position).sqrMagnitude < .8f);
                float dot = Vector3.Dot(heading, delta / Mathf.Max(.01f, distance));
                if (!hand && (distance > 4.1f || dot < .64f))
                    continue;
                if (Physics.Raycast(eye, delta.normalized, Mathf.Max(0, distance - .45f),
                                    player.surfaces, QueryTriggerInteraction.Ignore))
                    continue;
                bool readBySight = InPassage || story.ending != 0;
                float weight = hand && !readBySight ? 0 : readBySight ? distance*.025f + 20*(1-dot) : distance + 4*(1-dot);
                if (weight < nearest)
                {
                    nearest = weight;
                    focus = pair.Key;
                }
            }
        }
        void CancelRehearsal()
        {
            if (rehearsal == null) return;
            StopCoroutine(rehearsal);
            rehearsal = null;
        }
        IEnumerator Rehearse(string phrase)
        {
            foreach (char pitch in phrase)
            {
                FlashKeeperNote(pitch - '0');
                notes.PlayOneShot(chimes[pitch - '0']);
                yield return new WaitForSecondsRealtime(.4f);
            }
            rehearsal = null;
        }
        void FlashKeeperNote(int pitch)
        {
            keeperPitch=pitch;
            keeperFlash=Time.unscaledTime+.33f;
        }
        void MorningSong(string id)
        {
            if (!story.Solved) { Say("Ina’s music box","The crank is caught on a little bronze latch. The latch trembles when the keeper rings."); return; }
            CancelRehearsal();
            int before=story.works.Signal("dawnStep");
            bool wind=id=="A_MorningSong";
            int n=story.works.PlayMorningSong(wind?"wind":id.Substring(5));
            if (!wind)
            {
                int pitch=id[5]-'0';
                FlashKeeperNote(pitch);
                notes.PlayOneShot(chimes[pitch]);
            }
            if (n==10) Speak("Ina","You know it. Knock that way when you come for breakfast.");
            else
            {
                int bar=(n-1)/3;
                if (wind || bar>(before-1)/3)
                {
                    rehearsal=StartCoroutine(Rehearse(worksPlan.dawnTunes[bar]));
                    Speak("Ina",worksPlan.dawnVerses[bar]+" Play it back on the three seals.");
                }
                else Say("Music box",n<=before?"The cylinder slips to the start of this verse. Wind the crank to hear it again.":"The next tooth clicks into place.");
            }
            Save();
        }
        void SoundStation(WorksStation station, int scene)
        {
            string tune=station.tune, swing=station.swing;
            if (scene>=0 && story.works.Signal("paperAct")>scene)
            {
                tune=worksPlan.theatreCadences[scene];
                swing="PuppetArm"+story.works.Signal("paperActor");
            }
            if (beechStrikes != null && nodes.ContainsKey("Hit_"+station.id.Substring(2)))
                notes.PlayOneShot(beechStrikes[station.note]);
            else if (string.IsNullOrEmpty(tune)) notes.PlayOneShot(chimes[station.note]);
            else rehearsal = StartCoroutine(Rehearse(tune));
            if (string.IsNullOrEmpty(swing)) return;
            if (struck != null) struck.rotation = strikeRest;
            struck = nodes[swing];
            strikeRest = struck.rotation;
            strikeAt = Time.time;
        }
        void AnimateSet()
        {
            float t = Time.time;
            if (InWorks && motionLeft>0)
            {
                motionLeft=Mathf.Max(0,motionLeft-Time.deltaTime);
                AnimateWorks(motionLeft==0);
            }
            if (InPassage && !string.IsNullOrEmpty(movingTrail))
            {
                float progress=(t-trailTime)/.09f;
                int leg=Mathf.FloorToInt(progress);
                if(leg<movingTrail.Length)
                {
                    Vector3 from=leg==0 ? trailStart : ChartPoint(movingTrail[leg-1]-65);
                    nodes["Pawn"].position=Vector3.Lerp(from,ChartPoint(movingTrail[leg]-65),progress-leg);
                }
                else { nodes["Pawn"].position=ChartPoint(Route.Piece.p); movingTrail=null; }
            }
            if (struck != null)
            {
                float age = t - strikeAt;
                float angle =
                    !InWorks && story.room == 2 ? 90 * Mathf.Clamp01(age * 2) : 18 * Mathf.Sin(age * 15) * Mathf.Exp(-age * 4);
                struck.rotation =
                    Quaternion.AngleAxis(angle, !InWorks && story.room == 2 ? Vector3.up : facing * Vector3.forward) *
                    strikeRest;
                if (age > 1.4f)
                {
                    if (InWorks) struck.rotation = strikeRest;
                    struck = null;
                }
            }
            if (!InWorks && story.room == 4 && story.challenged && !story.Solved)
            {
                var wave = nodes["HushWave"];
                float phase = 1 - Mathf.Clamp01((pulseUntil - Time.unscaledTime) / 24);
                wave.localScale = waveScale * Mathf.Lerp(1, 13, phase);
            }
            if (nodes.TryGetValue("KeeperMask",out var mask))
            {
                bool calling=story.challenged && !story.Solved;
                int cue=calling?story.CalledKey:-1;
                Vector3 front=-(facing*Vector3.forward), axis=Vector3.Cross(Vector3.up,front);
                Vector3 toSeal=cue<0?front:nodes[KeeperSeals[cue]].position-mask.position;
                float turn=cue<0 || cue==1?0:Mathf.Clamp(Vector3.SignedAngle(front,Vector3.ProjectOnPlane(toSeal,Vector3.up),Vector3.up),-58,58);
                float mix=Mathf.Min(1,5*Time.deltaTime);
                mask.rotation=Quaternion.Slerp(mask.rotation,Quaternion.AngleAxis(turn,Vector3.up)*
                    Quaternion.AngleAxis(story.Solved?12.6f:cue==1?-10f:0,axis)*rest[mask.name],mix);
                float urgent=calling?1-Mathf.Clamp01((pulseUntil-Time.unscaledTime)/24):0;
                for(int i=0;i<2;i++)
                {
                    var wing=nodes[i==0?"KeeperLeft":"KeeperRight"];
                    Vector3 outward=Vector3.ProjectOnPlane(wing.position-mask.position,Vector3.up).normalized;
                    float angle=calling && (cue==1 || Vector3.Dot(outward,toSeal)>0) ? (cue==1?30:61)+9*urgent : story.Solved?-10:3;
                    wing.rotation=Quaternion.Slerp(wing.rotation,Quaternion.AngleAxis(angle,Vector3.Cross(outward,Vector3.up))*rest[wing.name],mix);
                }
                Toggle("KeeperLamp",calling || story.Solved);
                for(int i=0;i<3;i++) Toggle(KeeperCues[i],keeperFlash>Time.unscaledTime && keeperPitch==i);
            }
            if (nodes.TryGetValue("SpeakerHead", out var face))
            {
                Vector3 toPlayer = player.head.position - face.position;
                toPlayer.y = 0;
                Vector3 neutral = -(facing * Vector3.forward);
                float turn = toPlayer.sqrMagnitude < 72
                                 ? Mathf.Clamp(Vector3.SignedAngle(neutral, toPlayer, Vector3.up), -32, 32)
                                 : 0;
                face.rotation = Quaternion.Slerp(
                    face.rotation, Quaternion.AngleAxis(turn, Vector3.up) * rest[face.name], Time.deltaTime * 5);
                var arm = nodes["SpeakerArm"];
                float gesture =
                    Mathf.Clamp01(gestureUntil - t) * Mathf.Min(1, (3 - Mathf.Clamp(gestureUntil - t, 0, 3)) * 4);
                arm.rotation =
                    Quaternion.AngleAxis(2 * Mathf.Sin(t * 1.6f) + gesture * (16 + 5 * Mathf.Sin(t * 5)),
                                         facing * Vector3.right) *
                    rest[arm.name];
            }
            if (nodes.TryGetValue("Familiar", out var pet))
                pet.rotation = Quaternion.AngleAxis(8 * Mathf.Sin(t * .85f), Vector3.up) * rest["Familiar"];
            if (story.room == 4 && nodes.TryGetValue("GreatBell", out var bell))
                bell.rotation =
                    Quaternion.AngleAxis((story.challenged && !story.Solved ? 7 : 1) * Mathf.Sin(t * 1.8f),
                                         facing * Vector3.forward) *
                    rest["GreatBell"];
        }
        string PalmStrike(int side, Vector3 palm)
        {
            if (player.HeadObstructed || !player.PalmTracked(side)) { hadPalm[side] = false; return null; }
            Vector3 from = lastPalm[side], stroke = palm - from;
            float length2 = stroke.sqrMagnitude;
            bool continuous = hadPalm[side] && length2 > 1e-9f && length2 < 1;
            string hit = null;
            foreach (var surface in instruments)
            {
                if (!hadPalm[side] || length2 >= 1) surface.armed[side] = false;
                if (continuous && surface.armed[side])
                {
                    float t = Mathf.Clamp01(Vector3.Dot(surface.centre - from, stroke) / length2);
                    if ((from + stroke * t - surface.centre).sqrMagnitude <= surface.radius * surface.radius)
                    {
                        hit = surface.station;
                        surface.armed[side] = false;
                    }
                }
                float release = surface.radius + .14f;
                if ((palm - surface.centre).sqrMagnitude > release * release) surface.armed[side] = true;
            }
            lastPalm[side] = palm;
            hadPalm[side] = true;
            return hit;
        }
        void Interact(string id, int palm = -1)
        {
            if (id == "WatchInscription") { ReadInscription(); return; }
            if (instruments.Count != 0 && XRSettings.isDeviceActive && nodes.ContainsKey("Hit_" + id.Substring(2)))
            {
                float now = Time.unscaledTime;
                if (lastSounded == id && now - lastStrokeAt < .17f) return;
                lastSounded = id;
                lastStrokeAt = now;
                if (palm >= 0)
                {
                    var controller = InputDevices.GetDeviceAtXRNode(palm == 0 ? XRNode.LeftHand : XRNode.RightHand);
                    if (controller.TryGetHapticCapabilities(out var caps) && caps.supportsImpulse)
                        controller.SendHapticImpulse(0, .28f, .035f);
                }
            }
            string line;
            string keptTitle = null;
            if(InWorks)
            {
                var station=story.works.Station(id);
                string title=station.label;
                if (!string.IsNullOrEmpty(station.search) && (station.id!=uncoveredFind || story.works.Signal(station.evidence)!=0)) return;
                if (id=="A_Book" && nodes.ContainsKey("Linnet") && story.works.Signal("landed")!=0 && voyageFraction<1)
                {
                    Say(title,"Her sail is rounding the last stone. Elin will have the book when she makes fast.");
                    return;
                }
                if (!string.IsNullOrEmpty(station.sight) && story.works.Signal(string.IsNullOrEmpty(station.prime)?"charter":station.prime) != 0 &&
                    story.works.Signal(station.evidence) == 0)
                {
                    if (observation != station)
                    {
                        StopObserving();
                        observation = station;
                        if (forestVoices.TryGetValue(station.sight, out forestVoice)) forestVoice.Play();
                        Say(title,station.direction,18);
                        return;
                    }
                    if (!BearingClear())
                    {
                        Say(title,string.IsNullOrEmpty(station.call) ? "The mark is outside the sight. "+station.direction :
                            ListeningHint());
                        return;
                    }
                    StopObserving();
                }
                CancelRehearsal();
                int scene = story.works.Room.prologue && id=="A_Light" ? story.works.Signal("paperAct") : -1;
                line=story.works.Use(id,out string destination);
                if(!string.IsNullOrEmpty(destination))
                {
                    if(destination=="@choir" || destination=="@market" || destination=="@reedwater") story.works.active=false;
                    if(destination=="@glasscut") { story.works.active=false; Route.active=true; }
                    if(destination=="@final") { story.works.active=false;story.Gate(); }
                    StartCoroutine(EnterRoom());
                }
                else
                {
                    SoundStation(station,scene); Sync(); Save();
                    if (station.style=="person") Speak(title,line);
                    else Say(title,line);
                }
                return;
            }
            if (InPassage)
            {
                if (id=="A_Gate" && Route.Done && story.Gate())
                {
                    Route.Leave();
                    if(story.room==1 || (story.room==2 && story.works.Signal("parishSigned")==0))
                    {
                        story.works.chamber=Array.FindIndex(worksPlan.rooms,r=>story.room==1?r.early:r.middle);
                        story.works.camp="";
                        story.works.active=true;
                    }
                    StartCoroutine(EnterRoom());
                    return;
                }
                trailStart=nodes["Pawn"].position;
                line=Route.Use(id);
                movingTrail=Route.travel;
                trailTime=Time.time;
                if(id=="A_Talk") gestureUntil=Time.time+3;
                if(id.StartsWith("A_Key") || id=="A_Stamp") notes.PlayOneShot(chimes[Route.Piece.win?0:1]);
                Sync(); Save();
                if (id=="A_Talk") Speak(Label(id),line); else Say(Label(id),line);
                return;
            }
            if (id=="A_MorningSong" || (story.room==4 && story.Solved && story.works.Signal("dawnStep")>0 && id.StartsWith("A_Key")))
            {
                MorningSong(id);
                return;
            }
            switch (id)
            {
            case "A_RoadBook":
                var leaf = worksPlan.roadLeaves[roadPage];
                Say(leaf.name, (story.ending==1 ? leaf.shared : leaf.freed) + "   •   E / trigger for the next letter.", 12);
                roadPage=(roadPage+1)%worksPlan.roadLeaves.Length;
                return;
            case "A_Nameplate":
                line="NIGHT ROLL  /  Ina, fourth hand of the flood watch. Paid in full. Below the engraving hangs a left-handed pilot’s knot.";
                break;
            case "A_Ina":
            case "A_Roster":
                line = story.Epilogue();
                if (story.works.Remembered(worksPlan, "supperServed")) line += " " + worksPlan.supperEndings[story.ending-1];
                if (story.works.Remembered(worksPlan, "parishSigned")) line += " " + worksPlan.parishEndings[story.ending-1];
                if (story.works.Signal("namedRunner")!=0) line += " " + worksPlan.swallowEntries[0];
                else if (story.works.Signal("unnamedRunner")!=0) line += " " + worksPlan.swallowEntries[1];
                if (HasFloodBook) line += " " + worksPlan.logEndings[story.ending-1];
                if(story.works.Remembered(worksPlan,"named")) line+=" Below it hangs a new brass plate: Ina, fourth hand of the night shift.";

                break;
            case "A_WoodWalk":
                story.works.TakeSchoolPath();
                StartCoroutine(EnterRoom());
                return;
            case "A_FenPass":
            case "A_Packet":
                story.works.TakePacket(id=="A_FenPass");
                StartCoroutine(EnterRoom());
                return;
            case "A_Playhouse":
                if (!story.commissioned && !story.works.invited) { line="Two names on a faded playbill. Tavi keeps the tickets at her stall."; break; }
                story.works.active = true;
                story.works.chamber = Array.FindIndex(worksPlan.rooms,r=>r.prologue);
                story.works.camp = "";
                StartCoroutine(EnterRoom());
                return;
            case "A_Meadow":
                story.meadowJourney=true;
                StartCoroutine(EnterRoom());
                return;
            case "A_Talk":
                keptTitle = KeepWatchPage(watch.InDistrict(BellwakeJourney.Rooms[story.room]));
                gestureUntil = Time.time + 3;
                if (story.room==0 && !story.commissioned && story.works.Signal("paperCredit")==0)
                {
                    story.works.invited = true;
                    line = worksPlan.theatreInvitation;
                    break;
                }
                bool was = story.challenged;
                line = story.Talk();
                int credit = story.works.Signal("paperCredit");
                if (story.ending!=0 && credit>0) line += " "+worksPlan.theatreCredits[credit-1];
                if (story.ending!=0 && story.works.Signal("dawnStep")==10) line+=" "+worksPlan.dawnEnding[story.ending-1];
                if (story.ending!=0 && story.works.Signal("pilotNo")==3) line+=" "+worksPlan.pilotEndings[story.ending-1];
                if (!was)
                    pulseUntil = Time.unscaledTime + 32;
                break;
            case "A_Letter":
                line = story.ReadLetter();
                break;
            case "A_Gate":
                if (story.ending != 0)
                {
                    if (Time.unscaledTime < restartUntil)
                    {
                        story = new BellwakeJourney();
                        StartCoroutine(EnterRoom());
                        return;
                    }
                    restartUntil = Time.unscaledTime + 4;
                    line = "Use the arch again within four seconds to replace your completed journey.";
                    break;
                }
                if (story.room < atlas.regions.Length && Route.completed == story.room &&
                    story.commissioned && (story.room==0 || story.Solved))
                {
                    if (story.room==2 && !story.works.Remembered(worksPlan,"namedRunner") && !story.works.Remembered(worksPlan,"unnamedRunner"))
                    {
                        story.works.chamber=Array.FindIndex(worksPlan.rooms,r=>r.key=="SwallowLock");
                        story.works.camp="";
                        story.works.active=true;
                    }
                    else Route.active=true;
                    StartCoroutine(EnterRoom());
                    return;
                }
                if(story.room==3 && story.Solved)
                {
                    story.works.active=true;
                    story.works.chamber=story.works.Signal("pilotNo")==3 ? 0 : Array.FindIndex(worksPlan.rooms,r=>r.key==(story.works.Signal("glassProof")==3?"GlassRookery":"GloamingPress"));story.works.camp="";
                    StartCoroutine(EnterRoom());
                    return;
                }
                if (story.Gate())
                {
                    StartCoroutine(EnterRoom());
                    return;
                }
                line = story.Objective();
                break;
            case "A_Lens":
                line = story.BeamCount == 4 ? "Molten amber sings in the casting cup."
                                            : "The casting cup is cold. Trace the light back to the kiln.";
                break;
            case "A_End0":
            case "A_End1":
                if (story.Choose(id == "A_End0" ? 1 : 2))
                {
                    notes.PlayOneShot(chimes[0]);
                    StartCoroutine(EnterRoom());
                    return;
                }
                line = story.Objective();
                break;
            default:
                int key = id[id.Length - 1] - '0';
                if (story.room == 1 || story.room == 2)
                {
                    if (struck != null && story.room == 1)
                        struck.rotation = strikeRest;
                    struck = nodes["Rotor" + key];
                    strikeRest = struck.rotation;
                    strikeAt = Time.time;
                }
                int wounds = story.wounds;
                line = story.Key(key);
                notes.PlayOneShot(
                    chimes[story.room == 4 && (story.wounds > wounds || !story.challenged) ? 3 : key]);
                if (story.room == 4)
                    pulseUntil = Time.unscaledTime + 24;
                break;
            }
            Sync();
            Save();
            if (id=="A_Talk" || id=="A_Ina") Speak(keptTitle ?? Label(id),line); else Say(Label(id),line);
        }
        IEnumerator EnterMeadow()
        {
            loading = true;
            if (profiler != null)
                profiler.StartTravel();
            player.MovementLocked = true;
            try
            {
                yield return Fade(0, 1);
                display.Hide();
                lastHint = null;
                yield return ReleaseArea();
                var meadowDome=Resources.LoadAsync<Cubemap>(Path+"Skies/Bellmarket");
                yield return meadowDome;
                BellwakeDaylight.SetPanorama(sky,(Cubemap)meadowDome.asset);
                RenderSettings.skybox=sky;
                cam.clearFlags=CameraClearFlags.Skybox;
                daylight.SetHorizon(new Color(.72f,.78f,.83f));
                RenderSettings.fogStartDistance = 180;
                RenderSettings.fogEndDistance = MeadowTileWindow.Visible - 20;
                meadow = new GameObject("2048m rolling meadow");
                var terrain = meadow.AddComponent<MeadowWorld>();
                terrain.Initialize(player);
                village = gameObject.AddComponent<MossbellVillage>();
                village.Initialize(player, meadow, houses);
                var signRequest = Resources.LoadAsync<GameObject>(Path + "Rooms/TrailSign");
                yield return signRequest;
                var signModel = (GameObject)signRequest.asset;
                yield return LoadPaints(signModel);
                sign = Instantiate(signModel, meadow.transform);
                sign.transform.position = new Vector3(0, MeadowWorld.Height(0, 3), 3);
                foreach (var r in sign.GetComponentsInChildren<MeshRenderer>())
                {
                    if (r.name == "C_Solids") r.enabled = false;
                    else Paint(r);
                }
                outdoors = true;
                player.Teleport(new Vector3(0,MeadowWorld.Height(0,0)+.09f,0),Quaternion.identity);
                Physics.SyncTransforms();
                yield return Fade(1, 0);
                display.Arrival("Long Meadow");
                if (profiler != null) profiler.Begin("Long Meadow");
            }
            finally
            {
                loading = false;
                player.MovementLocked = false;
                curtainRenderer.enabled = false;
            }
        }
#if UNITY_EDITOR || DEVELOPMENT_BUILD
        [ContextMenu("Run Bellwake round-trip check (Play Mode)")]
        void CheckTravel()
        {
            if (Application.isPlaying && !loading && !outdoors && !checkingTravel)
                StartCoroutine(RoundTrips());
        }

        IEnumerator RoundTrips()
        {
            var previousStory = story;
            checkingTravel = true;
            try
            {
                for (int lap = 0; lap < 3; lap++)
                {
                    for (int r = 0; r < BellwakeJourney.Rooms.Length; r++)
                    {
                        story = new BellwakeJourney { room = r, commissioned = true, seals = Mathf.Max(0,r-1) };
                        yield return EnterRoom();
                        if (set == null || set.name != BellwakeJourney.Rooms[r] ||
                            meadow != null || village != null || paints.Count == 0 ||
                            !Physics.Raycast(spawn + Vector3.up, Vector3.down, 3, player.surfaces))
                            throw new InvalidOperationException("Round-trip room or floor missing at " + r);
                    }
                    for (int r=0;r<atlas.regions.Length;r++)
                    {
                        story=new BellwakeJourney {room=r,seals=r,commissioned=true,
                            passage=new BellwakePassage {active=true,completed=r}};
                        yield return EnterRoom();
                        if (!InPassage || set.name!=atlas.regions[r].key || Route.book==null ||
                            !Physics.Raycast(spawn+Vector3.up,Vector3.down,3,player.surfaces))
                            throw new InvalidOperationException("Passage missing on round trip: "+r);
                    }
                    for(int r=0;r<worksPlan.rooms.Length;r++)
                    {
                        story=new BellwakeJourney {room=worksPlan.rooms[r].homeRoom>0 ? worksPlan.rooms[r].homeRoom : worksPlan.rooms[r].prologue ? 0 : worksPlan.rooms[r].middle ? 2 : worksPlan.rooms[r].early ? 1 : 3,seals=3,commissioned=!worksPlan.rooms[r].prologue,
                            works=new BellwakeWorks {active=true,chamber=r}};
                        yield return EnterRoom();
                        if(!InWorks || set.name!=worksPlan.rooms[r].key ||
                            !Physics.Raycast(spawn+Vector3.up,Vector3.down,3,player.surfaces))
                            throw new InvalidOperationException("Lower Works room missing on round trip: "+r);
                    }
                    yield return EnterMeadow();
                    if (set != null || nodes.Count != 0 || score.clip != null || sky.GetTexture("_Panorama")?.name != "Bellmarket")
                        throw new InvalidOperationException("A chapter still owns resources in the meadow.");
                    yield return village.CheckCrossing(true);
                    yield return village.CheckCrossing(false);
                }
                Debug.Log("Bellwake passed three laps of every chapter and three meadow/village round trips.");
            }
            finally
            {
                story = previousStory;
                checkingTravel = false;
                StartCoroutine(EnterRoom());
            }
        }
#endif
        void LateUpdate()
        {
            if(vitals==null || story?.satchel==null)return;
            UpdateWatchScript();
            bool fighting=pilgrimChamber==null && story.room==4 && story.challenged && !story.Solved;
            bool clear=!player.MovementLocked && !player.HeadObstructed && !journalOpen && !checkingTravel;
            display.TickArrival(clear && !speaking);
            vitals.Show(clear,
                        fighting?3-story.wounds:story.satchel.hearts,story.satchel.coins);
        }
        // Highroad play runs inside the travel coroutine, including optional district visits.
        bool CanSaveOnExit => story != null && (!loading || pilgrimChamber!=null || (story.onRoad && player != null && !player.MovementLocked));
        void OnApplicationPause(bool paused)
        {
            applicationPaused = paused;
            houses?.SuspendAudio(paused || !applicationFocused);
            if (paused && CanSaveOnExit) Save();
        }
        void OnApplicationFocus(bool focused)
        {
            applicationFocused = focused;
            houses?.SuspendAudio(applicationPaused || !focused);
        }
        void OnApplicationQuit()
        {
            if (CanSaveOnExit) Save();
        }
        void OnDestroy()
        {
            inventory?.Dispose();
            pilgrimChamber?.Dispose(); pilgrimChamber=null;
            houses?.Clear();
            if (set != null)
                Destroy(set);
            if (meadow != null) Destroy(meadow);
            if (village != null) Destroy(village);
            if (display != null) { CloseBookPrint(); display.Dispose(); }
            vitals?.Dispose();
            if (watchlight != null) Destroy(watchlight);
            foreach (var m in paints.Values)
                Destroy(m);
            if (curtain != null)
                Destroy(curtain);
            if (sky != null)
                Destroy(sky);
        }
    }
}
