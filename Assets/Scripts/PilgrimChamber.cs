using System;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.XR;
using Object = UnityEngine.Object;

namespace Wizzard
{
internal enum PilgrimStep
{
    Stay,
    Door,
    Relic
}

// A single active chamber, its gorilla-contact geometry, and its physically placed controls.
internal sealed class PilgrimChamber : IDisposable
{
    public const string Root = "Bellwake/Pilgrimage/";
    static readonly Vector3[] Directions = { Vector3.forward, Vector3.right, Vector3.back, Vector3.left };
    static readonly string[] Compass = { "North", "East", "South", "West" };
    static readonly Vector3[] Desks = { new Vector3(-3, 1, 3), new Vector3(0, 1, 4), new Vector3(3, 1, 3) };
    // The octagonal deposition seal tops out at 0.878 m. Relic meshes have their base at zero.
    static readonly Vector3 AltarRelic = new Vector3(0, .878f, 4);
    static readonly Vector3 AltarNameplate = new Vector3(-3, 1.31f, 2.8f);
    readonly PilgrimCheckpoint save;
    readonly PilgrimCatalogue book;
    readonly GorillaPlayer player;
    readonly BellwakeDisplay display;
    readonly Action write;
    readonly AudioClip[] tones;
    readonly AudioSource voice;
    readonly Material paint, residentCloth;
    readonly MeshRenderer fixtureRenderer;
    readonly Dictionary<string, Mesh> shells = new Dictionary<string, Mesh>();
    readonly Dictionary<string, Mesh> solids = new Dictionary<string, Mesh>();
    readonly List<string> recentArt = new List<string>();
    readonly TextMesh[] signs = new TextMesh[14];
    readonly PilgrimPictures relic, board;
    readonly PilgrimSurvey survey = new PilgrimSurvey();
    readonly Transform[] stations = new Transform[14];
    readonly Color paper = new Color(.98f, .87f, .60f), closed = new Color(.88f, .62f, .52f),
                   ink = new Color(.61f, .88f, .77f);
    readonly GameObject chamber;
    readonly MeshFilter model, fixture;
    Mesh fixtureMesh;
    Task cooking;
    string fixtureKey;
    float strikeTime;
    int strikeDirection;
    Vector3 fixturePivot;
    readonly MeshCollider surface;
    int page, target = -1, lastPanel = -2, lastTouch = -1;
    bool bookOpen, taking;
    int chapterPage, chapterPages;
    string region;
    float keepMessage;
    PilgrimDungeon Site => book.dungeons[save.dungeon];
    PilgrimRoom Room => Site.rooms[save.room];
    PilgrimWing Wing => Site.wings[Room.wing];
    bool InVault => Room.kind == "vault";
    PilgrimField Field => Room.road ? Site.relief : Site.field;
    bool InField => Room.kind == "field";
    bool IsWorkshop => Room.kind == "workshop";
    PilgrimMachine Mechanism => IsWorkshop ? Wing.followup : Wing.machine;
    int MachineState => (IsWorkshop ? save.workshops : save.machines)[Room.wing];
    int AllSeals => (1 << Site.wings.Length) - 1;

    public bool BookOpen => bookOpen;
    public string WatchPrompt { get; set; }
    public string Theme => Site.region switch
    {
        "wood" => Room.road ? "NightAlder" : "PilgrimAlder",
        "glass" => Room.road ? "NightEmber" : "PilgrimGlass",
        "snow" => Room.road ? "NightSnow" : "PilgrimStars",
        _ => Room.road ? "NightTide" : "PilgrimTide"
    };
    public string Panorama => !Room.road ? null : Site.region == "wood" ? "RootChoir" :
        Site.region == "glass" ? "SaffronKilns" : Site.region == "snow" ? "RimePost" : "Saltwake";
    public bool OpenAir => InField;
    public float FarPlane => InField   ? Mathf.Max(270, Field.span * 2)
                             : InVault ? Mathf.Max(90, Room.span * 2)
                                       : 48;
    public string Title => Room.name;
    public PilgrimChamber(PilgrimCatalogue catalogue, PilgrimCheckpoint checkpoint, GorillaPlayer rig,
                          BellwakeDisplay hud, Action store, AudioClip[] sounds)
    {
        book = catalogue;
        save = checkpoint;
        player = rig;
        display = hud;
        write = store;
        tones = sounds;
        paint = new Material(Shader.Find("Wizzard/HousePaint"));
        paint.mainTexture = Resources.Load<Texture2D>(Root + "Art/PilgrimPaint");
        residentCloth = new Material(paint) { mainTexture = Resources.Load<Texture2D>(Root + "Art/PilgrimCast") };
        paint.SetFloat("_PilgrimAtlas",1);
        residentCloth.SetVector("_Tint",new Vector4(.94f,.88f,.83f,1));
        if (!paint.mainTexture)
            throw new InvalidOperationException("Missing pilgrimage painting.");
        chamber = new GameObject("Pilgrimage chamber");
        chamber.layer = MeadowWorld.GroundLayer;
        var resonator = new GameObject("Resonating stand");
        resonator.transform.SetParent(chamber.transform, false);
        voice = resonator.AddComponent<AudioSource>();
        voice.playOnAwake = false;
        voice.spatialBlend = .80f;
        voice.volume = .57f;
        voice.dopplerLevel = 0;
        voice.minDistance = 2;
        voice.maxDistance = 16;
        voice.rolloffMode = AudioRolloffMode.Linear;
        model = chamber.AddComponent<MeshFilter>();
        chamber.AddComponent<MeshRenderer>().sharedMaterial = paint;
        surface = chamber.AddComponent<MeshCollider>();
        var press = new GameObject("Chamber exhibit");
        press.transform.SetParent(chamber.transform, false);
        fixture = press.AddComponent<MeshFilter>();
        fixtureRenderer = press.AddComponent<MeshRenderer>();
        fixtureRenderer.sharedMaterial = paint;
        relic = new PilgrimPictures(chamber.transform, false, paint);
        board = new PilgrimPictures(chamber.transform, true, paint);
        for (int i = 0; i < stations.Length; i++)
        {
            var point = new GameObject(i < 4 ? Compass[i] + " doorway" : "Work stand " + (i - 3)).transform;
            point.SetParent(chamber.transform, false);
            point.localPosition = i < 4   ? Directions[i] * 9.25f + Vector3.up * 1.45f
                                  : i < 7 ? Desks[i - 4]
                                          : Vector3.zero;
            stations[i] = point;
            signs[i] = display.Label(point, "");
        }
    }

    public IEnumerator PrepareArt()
    {
        if (region != Site.region)
        {
            ReleaseMeshes();
            region = Site.region;
        }
        yield return PrepareShell(Room.art);
        yield return PrepareFixture();
    }

    IEnumerator PrepareShell(string key)
    {
        if (shells.ContainsKey(key))
        {
            recentArt.Remove(key);
            recentArt.Add(key);
            yield break;
        }
        if (recentArt.Count == 5)
        {
            string oldest = recentArt[0];
            Object.Destroy(shells[oldest]);
            Object.Destroy(solids[oldest]);
            shells.Remove(oldest);
            solids.Remove(oldest);
            recentArt.RemoveAt(0);
        }
        var request = Resources.LoadAsync<TextAsset>(Root + "Art/" + key);
        yield return request;
        var source = request.asset as TextAsset;
        if (!source)
            throw new InvalidOperationException("Missing pilgrimage chamber " + key);
        string json = source.text;
        Resources.UnloadAsset(source);
        // JsonUtility supports background deserialization of plain serializable classes.
        // Keep the outdoor survey's larger vertex arrays off the headset render thread.
        var decode = Task.Run(() => JsonUtility.FromJson<BellwakeRoomMesh>(json));
        while (!decode.IsCompleted)
            yield return null;
        var data = decode.GetAwaiter().GetResult();
        var painting = data.PaintedMesh(key);
        painting.UploadMeshData(true);
        shells.Add(key, painting);
        yield return null;
        var contact = data.collision.Mesh(key + " floor and walls");
        solids.Add(key, contact);
        recentArt.Add(key);
        int meshId = contact.GetInstanceID();
        var options = surface.cookingOptions;
        // The static triangle collider is independent of the visual mesh and its CPU copy.
        cooking = Task.Run(() => Physics.BakeMesh(meshId, false, options));
        while (!cooking.IsCompleted)
            yield return null;
        cooking.GetAwaiter().GetResult();
        cooking = null;
    }

    public void Open()
    {
        string key = Room.art;
        paint.SetVector("_Tint", InField ? new Vector4(.59f,.69f,.80f,1) : new Vector4(.96f,.85f,.78f,1));
        model.sharedMesh = shells[key];
        surface.sharedMesh = solids[key];
        chamber.name = Title;
        Vector3 direction = save.entrance == 0 ? Vector3.back : Directions[save.entrance - 1];
        PositionStations();
        RefreshSigns();
        if (Room.kind == "entry" || Room.kind == "altar")
            relic.Print(save.dungeon, new Vector3(3, 0, -1));
        else if (Room.kind == "clue")
            relic.Print(Room.wing * 8 + save.dungeon % 8, Vector3.up * 1.30f, "Evidence-" + Site.region, 6);
        else
            relic.Hide();
        if (Room.kind == "trial")
            UpdateBoard();
        else
            board.Hide();
        Physics.SyncTransforms();
        Vector3 spawn = direction * 6.2f + Vector3.up * .08f;
        Quaternion facing = Quaternion.LookRotation(-direction);
        if (InField)
        {
            var field = Field;
            var south = Local(field.south);
            var north = Local(field.north);
            bool fromSouth = save.entrance == 0 || Room.links[save.entrance - 1] == Room.southLink;
            Vector3 towards = fromSouth ? north - south : south - north;
            towards.y = 0;
            towards.Normalize();
            spawn = (fromSouth ? south : north) + towards * 2f;
            facing = Quaternion.LookRotation(towards);
            if (save.hasFieldCamp && Mathf.Abs(save.campX) <= field.span && Mathf.Abs(save.campZ) <= field.span &&
                Physics.Raycast(new Vector3(save.campX, save.campY + 1.75f, save.campZ), Vector3.down, out var ground,
                                4f, 1 << MeadowWorld.GroundLayer, QueryTriggerInteraction.Ignore) &&
                ground.normal.y > .55f && Mathf.Abs(ground.point.y - save.campY) < .50f)
            {
                spawn = ground.point;
                facing = Quaternion.Euler(0, save.campYaw, 0);
            }
            spawn.y += .08f;
        }
        if (InVault)
        {
            int gate = save.entrance > 0 ? save.entrance - 1 : Array.FindIndex(Room.links, link => link >= 0);
            var foot = Local(Room.doorPoints[gate].point);
            Vector3 towards = -Directions[gate];
            spawn = foot + towards * 2.0f;
            if (Physics.Raycast(spawn + Vector3.up * 1.25f, Vector3.down, out var floor, 3f,
                                1 << MeadowWorld.GroundLayer, QueryTriggerInteraction.Ignore) &&
                floor.normal.y > .55f)
                spawn.y = floor.point.y;
            spawn.y += .08f;
            facing = Quaternion.LookRotation(towards);
        }
        player.Teleport(spawn, facing);
        target = lastTouch = -1;
        lastPanel = -2;
        page = chapterPage = 0;
        taking = false;
        bookOpen = false;
        Tell(Site.title, Room.kind == "entry" ? Site.intro : RoomBrief(), Room.kind == "entry" ? 8f : 4f);
    }

    public void MarkFieldCamp()
    {
        if (!InField)
            return;
        var feet = new Vector3(player.head.position.x, player.transform.position.y, player.head.position.z);
        if (!Physics.Raycast(feet + Vector3.up * .5f, Vector3.down, out var ground, 1.25f, 1 << MeadowWorld.GroundLayer,
                             QueryTriggerInteraction.Ignore) ||
            ground.normal.y < .55f)
            return;
        save.hasFieldCamp = true;
        save.campX = ground.point.x;
        save.campY = ground.point.y;
        save.campZ = ground.point.z;
        save.campYaw = player.transform.eulerAngles.y;
    }

    static Vector3 Local(float[] p) => new Vector3(p[0], p[1], -p[2]);

    void PositionStations()
    {
        for (int i = 0; i < 4; i++)
        {
            Vector3 foot = Directions[i] * 9.25f;
            if (InField)
                foot = Local(Room.links[i] == Room.southLink ? Field.south : Field.north);
            if (InVault && Room.links[i] >= 0)
                foot = Local(Room.doorPoints[i].point);
            stations[i].localPosition = foot + Vector3.up * (InField || InVault ? 1.3f : 1.45f);
        }
        for (int i = 4; i < stations.Length; i++)
            stations[i].localPosition = InField && i - 4 < Field.sites.Length ? Local(Field.sites[i - 4].point)
                                        : InVault ? Local(Room.station)
                                        : i < 7   ? Desks[i - 4]
                                                  : Vector3.zero;
    }

    string SurveyClue() => Room.road ? save.CommissionNote(Site) : save.SurveyDone(Site) ? "Your field notes are complete. Follow the north threshold."
                                                 : Site.field.clues[save.surveyStep];

    void ReleaseFixture()
    {
        fixture.sharedMesh = null;
        if (fixtureMesh)
            Object.Destroy(fixtureMesh);
        fixtureMesh = null;
        fixtureKey = null;
    }

    IEnumerator PrepareFixture()
    {
        bool keeper = Room.kind == "entry", sculpture = Room.kind == "altar";
        string path = null;
        if (keeper && !string.IsNullOrEmpty(Site.id))
            path = "Cast/" + Site.id;
        else if (sculpture)
            path = "Relics/" + save.dungeon.ToString("00", System.Globalization.CultureInfo.InvariantCulture);
        else if ((Room.kind == "machine" || IsWorkshop) && !string.IsNullOrEmpty(Mechanism?.model))
            path = "Fixtures/" + Mechanism.model;
        fixture.transform.localPosition = sculpture ? AltarRelic : Vector3.zero;
        fixture.transform.localRotation = Quaternion.identity;
        strikeTime = 0;
        if (path == fixtureKey)
            yield break;
        ReleaseFixture();
        if (path == null)
            yield break;
        var request = Resources.LoadAsync<TextAsset>(Root + path);
        yield return request;
        var source = request.asset as TextAsset;
        if (!source)
        {
            if (keeper)
                yield break;
            throw new InvalidOperationException("Missing pilgrimage exhibit " + path);
        }
        string json = source.text;
        Resources.UnloadAsset(source);
        var decode = Task.Run(() => JsonUtility.FromJson<BellwakeRoomMesh>(json));
        while (!decode.IsCompleted)
            yield return null;
        fixtureMesh = decode.GetAwaiter().GetResult().PaintedMesh(sculpture ? Site.relic : path);
        fixturePivot = fixtureMesh.bounds.center;
        fixtureMesh.UploadMeshData(true);
        fixtureRenderer.sharedMaterial = keeper ? residentCloth : paint;
        fixture.sharedMesh = fixtureMesh;
        fixtureKey = path;
    }

    void MoveFixture()
    {
        if (strikeTime <= 0 || !fixtureMesh)
            return;
        strikeTime = Mathf.Max(0, strikeTime - Time.deltaTime);
        float phase = strikeTime / .32f;
        Quaternion turn = Quaternion.Euler(0, strikeDirection * 4 * Mathf.Sin(phase * Mathf.PI * 2) * phase, 0);
        fixture.transform.localPosition = fixturePivot - turn * fixturePivot;
        fixture.transform.localRotation = turn;
    }

    string RoomBrief()
    {
        switch (Room.kind)
        {
        case "vault":
            return Site.vault.brief + " " + Room.text;
        case "field":
            return Field.brief + " " + SurveyClue();
        case "clue":
            return "Read the evidence at " + Wing.source + ". Your field book keeps a copy.";
        case "machine":
        case "workshop":
            return Mechanism.rule;
        case "proof":
            return Wing.question;
        case "trial":
            return save.TrialCleared(Site) ? (Site.vault != null ? "The floor is settled. Enter " + Site.vault.name + "." : "The floor is settled. Carry your seals to the altar.")
                                           : Site.trial.rounds[save.trialRound].rule;
        case "altar":
            return "Bring the seals together here to claim " + Site.relic + ".";
        default:
            return "Follow the marked doorways. Open your field book with J or the primary button.";
        }
    }

    void RefreshSigns()
    {
        for (int i = 0; i < 4; i++)
        {
            int next = Room.links[i];
            bool locked = save.Door(Site, Room, i) != PilgrimLock.Open;
            SetSign(i,
                    next >= 0 ? (InField ? (next == Room.southLink ? "South threshold" : "North threshold") : Compass[i]) + "\n" +
                                    Site.rooms[next].name
                              : "",
                    locked ? closed : ink);
        }
        for (int i = 0; i < stations.Length - 4; i++)
        {
            if (InField)
            {
                var place = i < Field.sites.Length ? Field.sites[i] : null;
                string label = place?.name ?? "";
                if (Room.road && place != null)
                    label += string.IsNullOrEmpty(place.record) ? $"\nWorkshop · {save.job}/{Field.jobs.Length}" : "\nWayside register";
                SetSign(i + 4, label, paper);
                continue;
            }
            if (i >= 3)
            {
                SetSign(i + 4, "", paper);
                continue;
            }
            string text = "";
            switch (Room.kind)
            {
            case "machine":
            case "workshop":
                text = Mechanism.labels[i];
                break;
            case "proof":
                text = Wing.options[i];
                break;
            case "clue":
                if (i == 1)
                    text = Wing.source;
                break;
            case "vault":
                if (i == 1)
                    text = Room.item >= 0 && (save.items & (1 << Room.item)) == 0 ? Site.vault.items[Room.item]
                           : Room.@switch >= 0                                    ? Site.vault.switches[Room.@switch]
                                                                                  : Room.name;
                break;
            case "altar":
                if (i == 1)
                    text = Site.relic;
                break;
            case "entry":
                if (i == 1)
                    text = Site.keeper;
                break;
            case "trial":
                if (i == 1)
                    text = "Floor register";
                break;
            }
            bool finished = (Room.kind == "machine" && (save.tuned & (1 << Room.wing)) != 0) ||
                            (IsWorkshop && (save.worked & (1 << Room.wing)) != 0) ||
                            (Room.kind == "proof" && (save.seals & (1 << Room.wing)) != 0);
            SetSign(i + 4, text, finished ? ink : paper);
        }
    }

    void SetSign(int i, string text, Color color)
    {
        var sign = signs[i];
        sign.transform.localPosition = Room.kind == "altar" && i == 5 ? AltarNameplate - Desks[1]
                                                                      : Vector3.up * .48f;
        // Field landmarks already carry their names on painted timber signs.
        // Keep the interaction object available for focus and its journal entry.
        var renderer = sign.GetComponent<Renderer>();
        renderer.enabled = !(InField && !Room.road && i >= 4);
        sign.text = BellwakeDisplay.Wrap(text, 26);
        sign.color = color;
        sign.gameObject.SetActive(text.Length > 0);
        if (text.Length > 0)
        {
            sign.transform.localScale = Vector3.one * 2;
            var size = renderer.localBounds.size;
            float scale =
                Mathf.Min(2f, (i < 4 ? 3.2f : 2.3f) / Mathf.Max(.01f, size.x), .78f / Mathf.Max(.01f, size.y));
            sign.transform.localScale = Vector3.one * scale;
        }
    }

    void Ring(int note)
    {
        if (target < 0 || !tones[note])
            return;
        voice.transform.position =
            target < stations.Length ? stations[target].position : PilgrimPictures.Plate(target - stations.Length);
        voice.PlayOneShot(tones[note]);
    }

    void Tell(string title, string message, float seconds)
    {
        display.Say(title, message);
        keepMessage = Time.unscaledTime + seconds;
        lastPanel = -2;
    }

    string VaultItems()
    {
        var names = new List<string>();
        for (int i = 0; i < Site.vault.items.Length; i++)
            if ((save.items & (1 << i)) == 0)
                names.Add(Site.vault.items[i]);
        return string.Join(", ", names);
    }
    string DoorNote(int direction)
    {
        switch (save.Door(Site, Room, direction))
        {
        case PilgrimLock.Seals:
            return "Required seals · " + MissingSeals(Room.locks[direction]);
        case PilgrimLock.Commission:
            return save.CommissionNote(Site);
        case PilgrimLock.Survey:
            return SurveyClue();
        case PilgrimLock.Trial:
            return "Settle all three floor registers.";
        case PilgrimLock.Items:
            return "Find " + VaultItems() + ".";
        case PilgrimLock.Switches:
            var changes = new List<string>();
            for (int i = 0; i < Site.vault.switches.Length; i++)
            {
                int bit = 1 << i;
                if ((Room.phaseMasks[direction] & bit) != 0 && ((save.phases ^ Room.phaseValues[direction]) & bit) != 0)
                    changes.Add(Site.vault.switches[i] +
                                ((Room.phaseValues[direction] & bit) != 0 ? " · set" : " · rest"));
            }
            return string.Join(", ", changes);
        default:
            return "";
        }
    }

    string MissingSeals(int mask)
    {
        var names = new List<string>();
        for (int i = 0; i < Site.wings.Length; i++)
            if ((mask & (1 << i)) != 0 && (save.seals & (1 << i)) == 0)
                names.Add(Site.wings[i].name);
        return string.Join(", ", names);
    }

    void Focus()
    {
        target = -1;
        float best = float.NegativeInfinity;
        bool trial = Room.kind == "trial" && !save.TrialCleared(Site);
        void Consider(int index, Vector3 point)
        {
            Vector3 to = point - player.head.position;
            float dist = to.magnitude;
            if (dist < .01f || dist > 3.75f || player.HeadObstructed)
                return;
            Vector3 aim = to / dist;
            float dot = Vector3.Dot(aim, player.head.forward);
            if (dot < .65f || dot - dist * .035f <= best)
                return;
            if (Physics.Raycast(player.head.position, aim, Mathf.Max(0, dist - .55f), 1 << MeadowWorld.GroundLayer,
                                QueryTriggerInteraction.Ignore))
                return;
            target = index;
            best = dot - dist * .035f;
        }
        for (int i = 0; i < (trial ? signs.Length + 9 : signs.Length); i++)
        {
            if (i < signs.Length)
            {
                if (!signs[i].gameObject.activeSelf)
                    continue;
                if (!InField || Room.road || i < 4)
                    display.Face(signs[i]);
                Consider(i, stations[i].position);
                if (i == 5 && Room.kind == "altar")
                    Consider(i, signs[i].transform.position);
            }
            else
                Consider(i, PilgrimPictures.Plate(i - signs.Length));
        }
    }

    // A fresh palm contact can also work the three mechanisms. An anchored hand
    // resting on a stand generates one action until both hands let go.
    int Palm()
    {
        int hit = -1;
        if ((Room.kind == "machine" || IsWorkshop) && !player.HeadObstructed)
        {
            for (int side = 0; side < 2 && hit < 0; side++)
            {
                if (!player.PalmTracked(side))
                    continue;
                var hand = side == 0 ? player.leftHand : player.rightHand;
                for (int i = 0; i < 3; i++)
                    if ((hand.position - stations[4 + i].position).sqrMagnitude < .14f)
                    {
                        hit = i + 4;
                        if (hit != lastTouch)
                        {
                            var device = InputDevices.GetDeviceAtXRNode(side == 0 ? XRNode.LeftHand : XRNode.RightHand);
                            if (device.TryGetHapticCapabilities(out var caps) && caps.supportsImpulse)
                                device.SendHapticImpulse(0, .22f, .035f);
                        }
                        break;
                    }
            }
        }
        int pressed = hit == lastTouch ? -1 : hit;
        lastTouch = hit;
        return pressed;
    }

    public PilgrimStep Tick(bool use, bool journal, bool back)
    {
        MoveFixture();
        if (journal)
        {
            bookOpen = !bookOpen;
            player.MovementLocked = bookOpen;
            if (bookOpen)
            {
                page = chapterPage = 0;
                ShowPage();
            }
            else
            {
                display.Hide();
                keepMessage = 0;
                lastPanel = -2;
            }
            return PilgrimStep.Stay;
        }
        if (bookOpen)
        {
            if (use || back)
            {
                int pages = PageCount;
                if (back && chapterPage > 0)
                    chapterPage--;
                else if (!back && chapterPage + 1 < chapterPages)
                    chapterPage++;
                else
                {
                    page = (page + (back ? pages - 1 : 1)) % pages;
                    chapterPage = back ? -1 : 0;
                }
                ShowPage();
            }
            return PilgrimStep.Stay;
        }
        Focus();
        int palm = Palm();
        if (palm >= 0)
        {
            target = palm;
            use = true;
        }
        if (taking && target != 5)
        {
            taking = false;
            keepMessage = 0;
            lastPanel = -2;
        }
        if (use && target >= 0)
            return Activate();
        if (Time.unscaledTime >= keepMessage && lastPanel != target)
        {
            lastPanel = target;
            if (target < 0)
                display.Hide();
            else if (target < 4)
            {
                string note = DoorNote(target);
                display.Say(Site.rooms[Room.links[target]].name, note.Length == 0 ? "E / trigger · Enter" : note);
            }
            else if (InVault)
                display.Say(Room.name, Room.item >= 0 && (save.items & (1 << Room.item)) == 0
                                           ? "E / trigger · Collect " + Site.vault.items[Room.item]
                                       : Room.@switch >= 0 ? "E / trigger · Change " + Site.vault.switches[Room.@switch]
                                                           : "E / trigger · Read");
            else if (InField)
                display.Say(Field.sites[target - 4].name, "E / trigger · Examine landmark");
            else if (target >= signs.Length)
                display.Say(Site.trial.rounds[save.trialRound].name,
                            Site.trial.rounds[save.trialRound].rule + "    ·    E / trigger to set plate");
            else if (Room.kind == "proof")
                display.Say(Wing.name, Wing.question + "\n" + Wing.options[target - 4] + "    ·    E / trigger");
            else if (Room.kind == "machine" || IsWorkshop)
            {
                int mask = IsWorkshop ? save.worked : save.tuned;
                string state = (mask & (1 << Room.wing)) == 0 ? Mechanism.states[MachineState].text : "Mechanism set";
                display.Say(Mechanism.labels[target - 4], state + "    ·    Press E, trigger, or touch the stand.");
            }
            else
                display.Say(Title, Room.kind == "altar" ? "E / trigger · Examine the relic" : "E / trigger · Read");
        }
        return PilgrimStep.Stay;
    }

    void UpdateBoard()
    {
        if (save.TrialCleared(Site))
        {
            // Keep the final register in view when the player returns.
            var rounds = Site.trial.rounds;
            var frames = rounds[rounds.Length - 1].frames;
            board.Board(frames[Mathf.Clamp(save.trialFrame, 0, frames.Length - 1)].tiles);
        }
        else
            board.Board(Site.trial.rounds[save.trialRound].frames[save.trialFrame].tiles);
    }

    PilgrimStep Activate()
    {
        if (target < 4)
        {
            if (save.Walk(Site, target))
            {
                write();
                return PilgrimStep.Door;
            }
            Tell("Sealed doorway", DoorNote(target), 6f);
            return PilgrimStep.Stay;
        }
        if (InVault)
        {
            string result = save.WorkVault(Site);
            Ring(Room.@switch >= 0 ? 1 : 2);
            RefreshSigns();
            write();
            Tell(Room.name, result, 10f);
            return PilgrimStep.Stay;
        }
        if (InField)
        {
            int landmark = target - 4, step = save.surveyStep;
            var site = Field.sites[landmark];
            if (Room.road)
            {
                if (!string.IsNullOrEmpty(site.record))
                {
                    int bit = save.WaysideBit(landmark);
                    if ((save.waysides & bit) == 0) Ring(2);
                    save.waysides |= bit;
                    MarkFieldCamp();
                    write();
                    Tell(site.name, site.record, 12f);
                    return PilgrimStep.Stay;
                }
                if (save.WorkCommission(Site, landmark)) Ring(2);
                MarkFieldCamp();
                RefreshSigns();
                write();
                Tell(site.name, save.CommissionNote(Site), 12f);
                return PilgrimStep.Stay;
            }
            if (save.Record(Site, landmark))
            {
                MarkFieldCamp();
                Ring(2);
                RefreshSigns();
                write();
                Tell(site.name, Site.field.records[step] + " " + SurveyClue(), 15f);
            }
            else
                Tell(site.name, SurveyClue(), 8f);
            return PilgrimStep.Stay;
        }
        if (target >= signs.Length)
        {
            int previous = save.trialRound;
            save.SetPlate(Site, target - signs.Length);
            UpdateBoard();
            write();
            Ring(previous == save.trialRound ? (target - signs.Length) % 3 : 3);
            string message = save.TrialCleared(Site) ? "The floor is settled. Follow the open vault doorway."
                                                     : Site.trial.rounds[save.trialRound].rule;
            Tell(previous == save.trialRound ? "Floor register" : "Register complete", message, 4f);
            return PilgrimStep.Stay;
        }
        int choice = target - 4;
        switch (Room.kind)
        {
        case "entry":
            Tell(Site.keeper, Site.intro, 16f);
            break;
        case "clue":
            save.seen |= 1 << Room.wing;
            Tell(Wing.source, Wing.observation, 18f);
            Ring(0);
            write();
            break;
        case "machine":
        case "workshop":
            int mask = IsWorkshop ? save.worked : save.tuned;
            string feedback = save.Operate(Wing, Room.wing, choice, IsWorkshop);
            strikeTime = .32f;
            strikeDirection = choice == 0 ? -1 : 1;
            Ring(mask != (IsWorkshop ? save.worked : save.tuned) ? 3 : choice);
            RefreshSigns();
            Tell(Mechanism.labels[choice], feedback, 5f);
            write();
            break;
        case "proof":
            int old = save.seals;
            string line = save.Prove(Wing, Room.wing, choice);
            Ring(old == save.seals ? 0 : 3);
            if (old != save.seals)
                RefreshSigns();
            Tell(Wing.name, line, 12f);
            write();
            break;
        case "trial":
            Tell("Floor register", Site.trial.intro + " " + RoomBrief(), 16f);
            break;
        case "altar":
            if (!save.HasVaultItems(Site))
            {
                Tell(Site.relic, "Find " + VaultItems() + ".", 9f);
                break;
            }
            if (!save.SurveyDone(Site))
            {
                Tell(Site.relic, "Complete the field survey. " + SurveyClue(), 8f);
                break;
            }
            if (!save.TrialCleared(Site))
            {
                Tell(Site.relic, "Settle all three floor registers before lifting the relic.", 8f);
                break;
            }
            if (save.seals != AllSeals)
            {
                Tell(Site.relic, "Missing seals · " + MissingSeals(AllSeals), 7f);
                break;
            }
            if (!taking)
            {
                taking = true;
                Ring(3);
                string carry = (save.dungeon + 1) % 8 == 0 ? "Carry it to file Tavi’s letter." : "Carry it onward.";
                Tell(Site.relic, Site.ending + "    ·    E / trigger · " + carry, float.PositiveInfinity);
                break;
            }
            save.TakeRelic(book);
            write();
            return PilgrimStep.Relic;
        }
        return PilgrimStep.Stay;
    }

    int PageCount => 2 + Site.wings.Length + save.surveyStep + (save.dungeon + 7) / 8;
    public void ShowPage()
    {
        string title, body;
        if (page == 0)
        {
            title = Site.title;
            body =
                "Journey " + (save.dungeon + 1) + " / " + book.dungeons.Length + "   ·   " + Title + "\n" + RoomBrief();
        }
        else if (page == 1)
        {
            title = Title + "  /  Exits";
            var lines = new List<string>();
            for (int i = 0; i < 4; i++)
            {
                if (Room.links[i] < 0)
                    continue;
                var missing = DoorNote(i);
                lines.Add(Compass[i] + " · " + Site.rooms[Room.links[i]].name +
                          (missing.Length > 0 ? " (sealed)" : ""));
            }
            if (InField)
            {
                lines.Clear();
                for (int i = 0; i < Field.sites.Length; i++)
                {
                    var place = Field.sites[i];
                    if (string.IsNullOrEmpty(place.record)) lines.Add((i + 1) + " · " + place.name);
                    else if ((save.waysides & save.WaysideBit(i)) != 0) lines.Add(place.name + " · " + place.record);
                }
                body = string.Join("   ", lines) + "\n" + SurveyClue();
            }
            else
                body = string.Join("\n", lines);
            if (InVault)
            {
                var states = new List<string>();
                for (int i = 0; i < Site.vault.switches.Length; i++)
                    states.Add(Site.vault.switches[i] + ((save.phases & (1 << i)) != 0 ? " · set" : " · rest"));
                body += "\n" + string.Join(", ", states) + "\n" +
                        (save.HasVaultItems(Site) ? "All three items carried." : "Still to find · " + VaultItems());
            }
        }
        else if (page < 2 + Site.wings.Length)
        {
            int i = page - 2, bit = 1 << i;
            var wing = Site.wings[i];
            title = wing.name;
            body = (save.seen & bit) == 0 ? "Find the account at " + wing.source + "." : wing.observation;
            if ((save.seals & bit) != 0)
                body += "\nSeal won. " + wing.result;
            else if ((save.tuned & bit) == 0)
                body += "\nMechanism · " + wing.machine.rule;
            else if (wing.HasWorkshop && (save.worked & bit) == 0)
                body += "\nWorkshop · " + wing.followup.rule;
            else
                body += "\nWitness question · " + wing.question;
        }
        else if (page < 2 + Site.wings.Length + save.surveyStep)
        {
            int mark = save.surveyStep - 1 - (page - 2 - Site.wings.Length);
            var field = Site.field;
            title = field.sites[field.route[mark]].name;
            body = field.records[mark];
            if (mark == save.surveyStep - 1)
                body += "\n" + SurveyClue();
        }
        else
        {
            int start = 8 * (page - 2 - Site.wings.Length - save.surveyStep);
            title = "Relics carried onward";
            var names = new List<string>();
            for (int i = start; i < Math.Min(save.dungeon, start + 8); i++)
                names.Add(book.dungeons[i].relic);
            body = string.Join("  ·  ", names);
        }
        // Keep each page readable at headset distance. Long witness accounts can turn over
        // like notebook leaves without shrinking every word to fit the whole account at once.
        var linesOnPage = new List<string>();
        foreach (string paragraph in body.Split('\n'))
            linesOnPage.AddRange(BellwakeDisplay.Wrap(paragraph, 47).Split('\n'));
        const int linesPerLeaf = 4;
        chapterPages = Math.Max(1, (linesOnPage.Count + linesPerLeaf - 1) / linesPerLeaf);
        chapterPage = chapterPage < 0 ? chapterPages - 1 : Math.Min(chapterPage, chapterPages - 1);
        int first = chapterPage * linesPerLeaf;
        body = string.Join("\n", linesOnPage.GetRange(first, Math.Min(linesPerLeaf, linesOnPage.Count - first)));
        if (chapterPages > 1)
            title += " · " + (chapterPage + 1) + "/" + chapterPages;
        display.Say(title + "  " + (page + 1) + "/" + PageCount,
                    body + "\nE / trigger · Next    Q / grip · Back    J / primary · Close" +
                        (page == 0 ? WatchPrompt : "") +
                        (page == 0 && WatershedAlbum.HasRecords(save) ? "\n" + WatershedAlbum.Prompt : "") +
                        (save.excursion ? "\nV / B or Y · Save here and return to Bellmarket" : ""));
        if (page == 1)
            display.Survey(InField ? survey.Field(Site, save, player.head.position) : survey.Draw(Site, save));
    }

    void ReleaseMeshes()
    {
        model.sharedMesh = null;
        surface.sharedMesh = null;
        foreach (var mesh in shells.Values)
            Object.Destroy(mesh);
        foreach (var mesh in solids.Values)
            Object.Destroy(mesh);
        recentArt.Clear();
        shells.Clear();
        solids.Clear();
    }

    public void Dispose()
    {
        chamber.SetActive(false);
        // A scene unload can interrupt the travel coroutine during a background physics bake.
        cooking?.GetAwaiter().GetResult();
        cooking = null;
        ReleaseMeshes();
        ReleaseFixture();
        relic.Dispose();
        board.Dispose();
        survey.Dispose();
        Object.Destroy(residentCloth);
        Object.Destroy(paint);
        Object.Destroy(chamber);
        display.Hide();
    }
}
}
