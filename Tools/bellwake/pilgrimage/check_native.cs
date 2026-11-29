// Replay the route emitted by audit.py --replay against the compiled Unity player scripts.
// Compile this console application with Mono, System.Web.Extensions, netstandard,
// and Assembly-CSharp (or Wizzard.dll). Pass Journey.json and the route JSON as arguments.
using System;
using System.IO;
using System.Web.Script.Serialization;
using Wizzard;

internal sealed class PilgrimageReplay
{
    static readonly JavaScriptSerializer Json =
        new JavaScriptSerializer { MaxJsonLength = int.MaxValue, RecursionLimit = 512 };
    readonly PilgrimCatalogue book;
    readonly int[] locks = new int[Enum.GetValues(typeof(PilgrimLock)).Length];
    PilgrimCheckpoint save = new PilgrimCheckpoint();
    int moves, reloads, rejectedProofs, earlyRelics, acts, plates, records, switches, collectibles;

    PilgrimageReplay(PilgrimCatalogue catalogue)
    {
        book = catalogue;
        save.Bind(book);
    }

    static void Check(bool valid, string message)
    {
        if (!valid)
            throw new InvalidDataException(message);
    }

    void Reload()
    {
        string checkpoint = Json.Serialize(save);
        save = Json.Deserialize<PilgrimCheckpoint>(checkpoint);
        save.Bind(book);
        Check(Json.Serialize(save) == checkpoint, "State changed at checkpoint on input " + moves);
        reloads++;
    }

    void LockedExits(PilgrimDungeon site, PilgrimRoom place)
    {
        for (int direction = 0; direction < 4; direction++)
        {
            var reason = save.Door(site, place, direction);
            if (reason == PilgrimLock.Open || reason == PilgrimLock.Missing)
                continue;
            int room = save.room;
            Check(!save.Walk(site, direction) && save.room == room, "Passed a locked " + reason + " doorway");
            locks[(int)reason]++;
        }
    }

    void LegacySaves()
    {
        const string completed =
            "{\"version\":1,\"room\":0,\"ending\":2,\"seals\":3,\"strikes\":3,\"commissioned\":true}";
        var finished = Json.Deserialize<BellwakeJourney>(completed);
        Check(finished.Valid() && !finished.NeedsPilgrimage, "Legacy epilogue was interrupted");
        for (int ending = 1; ending <= 2; ending++)
        {
            finished.ending = ending;
            string original = Json.Serialize(finished);
            Check(finished.CanVisitWatershed && finished.VisitWatershed() && finished.NeedsPilgrimage,
                  "Epilogue invitation failed");
            finished.pilgrimage.Bind(book);
            var field = book.dungeons[0];
            var first = field.rooms[0];
            int door = Array.FindIndex(first.links, i => i >= 0 && field.rooms[i].kind == "field");
            Check(door >= 0 && finished.pilgrimage.Walk(field, door), "Could not enter the survey on an excursion");
            Check(finished.pilgrimage.Record(field, field.field.route[0]), "Missing excursion survey record");
            finished = Json.Deserialize<BellwakeJourney>(Json.Serialize(finished));
            finished.pilgrimage.Bind(book);
            Check(finished.NeedsPilgrimage && finished.LeaveWatershed() && !finished.NeedsPilgrimage,
                  "Epilogue revisit did not save and return");
            finished = Json.Deserialize<BellwakeJourney>(Json.Serialize(finished));
            Check(finished.VisitWatershed() && finished.pilgrimage.surveyStep == 1 &&
                      finished.pilgrimage.room == first.links[door],
                  "Excursion resumed in the wrong place");
            finished.pilgrimage.dungeon = 24;
            Check(finished.NeedsPilgrimage, "Optional visit stopped at an ordinary story gate");
            finished.pilgrimage.done = true;
            Check(!finished.NeedsPilgrimage && !finished.CanVisitWatershed && !finished.VisitWatershed(),
                  "Awarded a duplicate complete excursion");
            finished.pilgrimage = null;
            Check(Json.Serialize(finished) == original && finished.Valid(),
                  "Visiting the watershed modified the ending");
        }
        var underway = Json.Deserialize<BellwakeJourney>("{\"room\":3,\"seals\":2,\"commissioned\":true}");
        Check(underway.Valid() && underway.NeedsPilgrimage, "Legacy active story missed its act");
        Check(!underway.VisitWatershed() && !underway.LeaveWatershed(), "Mid-story excursion bypass");
        for (int d = 0; d < book.dungeons.Length; d++)
        {
            var restored = Json.Deserialize<PilgrimCheckpoint>("{\"dungeon\":" + d + "}");
            restored.Bind(book);
            var vault = book.dungeons[d].vault;
            Check(vault == null || (restored.phases == vault.initial && restored.items == 0), "Migrated phase flags");
        }
    }

    void Station(PilgrimDungeon site, PilgrimRoom room, string type, int choice)
    {
        int wing = room.wing, bit = 1 << wing;
        switch (room.kind)
        {
        case "entry":
            break;
        case "field":
            if (room.road)
            {
                Check(save.WorkCommission(site, choice), "Commission rejected a legal station action");
                break;
            }
            Check(type == "site", "Unexpected field action");
            Check(!save.Record(site, (choice + 1) % site.field.sites.Length), "Incorrect landmark accepted");
            Check(save.Record(site, choice), "Correct landmark rejected");
            records++;
            break;
        case "clue":
            save.seen |= bit;
            break;
        case "machine":
        case "workshop":
            save.Operate(site.wings[wing], wing, choice, room.kind == "workshop");
            break;
        case "proof":
            int prior = save.seals;
            save.Prove(site.wings[wing], wing, (choice + 1) % 3);
            Check(save.seals == prior, "Incorrect testimony accepted");
            rejectedProofs++;
            save.Prove(site.wings[wing], wing, choice);
            Check((save.seals & bit) != 0, "Correct testimony rejected");
            break;
        case "trial":
            if (type != "plate")
                break;
            save.SetPlate(site, choice);
            plates++;
            break;
        case "vault":
            int oldItems = save.items, oldPhases = save.phases;
            save.WorkVault(site);
            if (oldItems != save.items)
            {
                collectibles++;
                if (room.@switch < 0)
                {
                    int held = save.items;
                    save.WorkVault(site);
                    Check(held == save.items && oldPhases == save.phases, "Collected a vault item twice");
                }
            }
            if (oldPhases != save.phases)
            {
                switches++;
                int chosen = save.phases;
                save.WorkVault(site);
                Check(save.phases == oldPhases, "Switch could not reverse");
                save.WorkVault(site);
                Check(save.phases == chosen, "Switch could not be set again");
            }
            break;
        case "altar":
            if (site.vault != null)
            {
                int held = save.items;
                for (int i = 0; i < site.vault.items.Length; i++)
                {
                    save.items = held & ~(1 << i);
                    int altar = save.room;
                    foreach (var from in site.rooms)
                    {
                        if (from.kind != "vault")
                            continue;
                        int direction = Array.IndexOf(from.links, altar);
                        if (direction < 0)
                            continue;
                        Check(save.Door(site, from, direction) == PilgrimLock.Items, "An incomplete vault exit opened");
                        locks[(int)PilgrimLock.Items]++;
                    }
                    int current = save.dungeon;
                    save.TakeRelic(book);
                    Check(!save.done && current == save.dungeon, "An incomplete vault awarded its relic");
                    earlyRelics++;
                }
                save.items = held;
            }
            save.TakeRelic(book);
            break;
        default:
            throw new InvalidDataException("Unknown station in " + room.kind);
        }
    }

    void Volume(int index, object[][] inputs)
    {
        int milestone = index / 8 + 1;
        var site = book.dungeons[index];
        Check(save.dungeon == index && save.Required(milestone), "Missing act gate at " + site.title);
        foreach (object[] input in inputs)
        {
            int room = (int)input[0], choice = (int)input[2];
            string type = (string)input[1];
            var place = site.rooms[room];
            Check(save.room == room, site.title + " expected room " + room + " at input " + moves);
            LockedExits(site, place);
            if (type == "door")
                Check(save.Walk(site, choice), "Rejected navigation from " + place.name);
            else
                Station(site, place, type, choice);
            if (++moves % 3 == 0)
            {
                if (!save.done && book.dungeons[save.dungeon].rooms[save.room].kind != "altar")
                {
                    int current = save.dungeon;
                    save.TakeRelic(book);
                    Check(save.dungeon == current && !save.done, "Awarded a relic away from its altar");
                    earlyRelics++;
                }
                Reload();
            }
        }
        if ((index + 1) % 8 == 0)
        {
            save.active = save.Required(milestone);
            Reload();
            Check(!save.active && !save.Required(milestone), "Repeated an arc after its final relic");
            if (index + 1 < book.dungeons.Length)
                Check(save.Required(milestone + 1) && save.room == 0 && save.visited[0], "Missing next chapter");
            acts++;
        }
    }

    void Run(object[][][] route)
    {
        LegacySaves();
        Check(route.Length == book.dungeons.Length, "Incomplete route");
        for (int i = 0; i < route.Length; i++)
            Volume(i, route[i]);
        Check(save.done && save.dungeon == route.Length - 1, "Final coda stayed locked");
        if (book.dungeons[0].vault != null)
            Check(collectibles == book.dungeons.Length * 3 && switches > 0 && locks[(int)PilgrimLock.Switches] > 0,
                  "Vault stations or locks were skipped");
        Console.WriteLine(
            $"{route.Length} volumes, {acts} act resumes, {moves} inputs, {reloads} JSON reloads, {records} survey records, {plates} floor moves, {switches} vault toggles, {collectibles} vault items, {rejectedProofs} wrong answers, {earlyRelics} early relic checks");
        foreach (PilgrimLock reason in Enum.GetValues(typeof(PilgrimLock)))
            if (locks[(int)reason] > 0)
                Console.WriteLine($"{reason} locks checked: {locks[(int)reason]}");
    }

    public static void Main(string[] args)
    {
        Check(args.Length == 2, "Usage: check_native Journey.json trace.json");
        var replay = new PilgrimageReplay(Json.Deserialize<PilgrimCatalogue>(File.ReadAllText(args[0])));
        replay.Run(Json.Deserialize<object[][][]>(File.ReadAllText(args[1])));
    }
}
