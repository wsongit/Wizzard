using System;
using UnityEngine;

namespace Wizzard
{
// The catalogue is shared with the browser edition. The checkpoint only stores player decisions.
[Serializable]
public sealed class PilgrimCatalogue
{
    public int version;
    public PilgrimDungeon[] dungeons;
}

[Serializable]
public sealed class PilgrimDungeon
{
    public string id, region, title, keeper, intro, ending, relic;
    public PilgrimWing[] wings;
    public PilgrimRoom[] rooms;
    public PilgrimTrial trial;
    public PilgrimField field, relief;
    public PilgrimVault vault;
}

[Serializable]
public sealed class PilgrimVault
{
    public string name, brief;
    public string[] switches, items;
    public int initial;
}

[Serializable]
public sealed class PilgrimPoint
{
    public float[] point;
}

public enum PilgrimLock
{
    Open,
    Missing,
    Seals,
    Survey,
    Trial,
    Switches,
    Items,
    Commission
}

[Serializable]
public sealed class PilgrimField
{
    public string title, brief, ending;
    public PilgrimJob[] jobs;
    public float span;
    public float[] north, south;
    public PilgrimLandmark[] sites;
    public int[] route;
    public string[] clues, records;
}

[Serializable]
public sealed class PilgrimJob
{
    public string title;
    public int start;
    public PilgrimMachineState[] states;
}

[Serializable]
public sealed class PilgrimLandmark
{
    public string name, record;
    public float[] point;
}

[Serializable]
public sealed class PilgrimTrial
{
    public string intro;
    public PilgrimRound[] rounds;
}

[Serializable]
public sealed class PilgrimRound
{
    public string name, rule;
    public int start;
    public PilgrimFrame[] frames;
}

[Serializable]
public sealed class PilgrimFrame
{
    public string tiles;
    public int[] next;
}

[Serializable]
public sealed class PilgrimRoom
{
    public string name, art, kind;
    public int[] links, locks;
    public int wing, x, z, @switch, item, southLink;
    public bool road;
    public float span;
    public PilgrimPoint[] doorPoints;
    public float[] station;
    public string text;
    public int[] phaseMasks, phaseValues;
}

[Serializable]
public sealed class PilgrimWing
{
    public string name, source, observation, question, result, bench;
    public string[] options;
    public int answer;
    public PilgrimMachine machine, followup;
    public bool HasWorkshop => followup != null && followup.states != null && followup.states.Length > 0;
}

[Serializable]
public sealed class PilgrimMachine
{
    public string[] labels;
    public string rule, model;
    public int start;
    public PilgrimMachineState[] states;
}

[Serializable]
public sealed class PilgrimMachineState
{
    public string text;
    public int[] next;
}

[Serializable]
public sealed class PilgrimCheckpoint
{
    public bool active, done, excursion;
    public bool[] visited;
    public bool Required(int storyRoom) => !done && storyRoom > 0 && dungeon < storyRoom * 8;
    public int dungeon, room, seen, tuned, worked, seals;
    // 0 is the initial entrance. Directions 1…4 mark the doorway used to arrive.
    public int entrance;
    public int trialRound, trialFrame;
    public bool trialStarted, hasFieldCamp;
    public int surveyStep, phases, items, job, jobFrame, waysides;
    public bool jobStarted;
    public bool vaultBegun;
    public float campX, campY, campZ, campYaw;
    public float[] seconds;
    public int[] machines, workshops;

    public void Bind(PilgrimCatalogue catalogue)
    {
        if (catalogue == null || catalogue.version != 1 || catalogue.dungeons == null || catalogue.dungeons.Length == 0)
            throw new InvalidOperationException("Missing Bellwake pilgrimage catalogue.");
        if (seconds == null || seconds.Length != catalogue.dungeons.Length)
            Array.Resize(ref seconds, catalogue.dungeons.Length);
        if (done)
            return;
        dungeon = Mathf.Clamp(dungeon, 0, catalogue.dungeons.Length - 1);
        PilgrimDungeon site = catalogue.dungeons[dungeon];
        room = Mathf.Clamp(room, 0, site.rooms.Length - 1);
        if (site.vault?.switches != null)
        {
            int phaseMask = (1 << site.vault.switches.Length) - 1;
            if (!vaultBegun)
            {
                phases = site.vault.initial;
                vaultBegun = true;
            }
            phases &= phaseMask;
            items &= (1 << site.vault.items.Length) - 1;
        }
        if (visited == null || visited.Length != site.rooms.Length)
            Array.Resize(ref visited, site.rooms.Length);
        visited[room] = true;
        entrance = Mathf.Clamp(entrance, 0, 4);
        surveyStep = site.field?.route == null ? 0 : Mathf.Clamp(surveyStep, 0, site.field.route.Length);
        if (site.relief?.jobs != null)
        {
            job = Mathf.Clamp(job, 0, site.relief.jobs.Length);
            if (job < site.relief.jobs.Length)
            {
                var current = site.relief.jobs[job];
                if (!jobStarted || jobFrame < 0 || jobFrame >= current.states.Length)
                    jobFrame = current.start;
                jobStarted = true;
            }
        }
        if (site.rooms[room].kind != "field")
            hasFieldCamp = false;
        int mask = (1 << site.wings.Length) - 1;
        seen &= mask;
        tuned &= mask;
        worked &= tuned;
        seals &= seen & tuned;
        if (site.trial?.rounds != null)
        {
            trialRound = Mathf.Clamp(trialRound, 0, site.trial.rounds.Length);
            if (trialRound < site.trial.rounds.Length)
            {
                var round = site.trial.rounds[trialRound];
                if (!trialStarted || trialFrame < 0 || trialFrame >= round.frames.Length)
                    trialFrame = round.start;
            }
        }
        machines = RestoreStates(site, machines, false);
        workshops = RestoreStates(site, workshops, true);
        for (int i = 0; i < site.wings.Length; i++)
            if (site.wings[i].HasWorkshop && (worked & (1 << i)) == 0)
                seals &= ~(1 << i);
    }

    static int[] RestoreStates(PilgrimDungeon site, int[] saved, bool second)
    {
        var values = new int[site.wings.Length];
        for (int i = 0; i < values.Length; i++)
        {
            var wing = site.wings[i];
            if (second && !wing.HasWorkshop)
                continue;
            var machine = second ? wing.followup : wing.machine;
            int value = saved != null && i < saved.Length ? saved[i] : -1;
            values[i] = value >= 0 && value < machine.states.Length ? value : machine.start;
        }
        return values;
    }

    public int WaysideBit(int landmark) => 1 << (4 * (dungeon / 8) + landmark - 6);

    public string CommissionNote(PilgrimDungeon site)
    {
        if (job >= site.relief.jobs.Length)
            return site.relief.ending + " Follow the north road.";
        var current = site.relief.jobs[job];
        return current.title + " · " + current.states[jobFrame].text;
    }

    public bool WorkCommission(PilgrimDungeon site, int landmark)
    {
        if (!site.rooms[room].road || job >= site.relief.jobs.Length)
            return false;
        var actions = site.relief.jobs[job].states[jobFrame].next;
        if (landmark < 0 || landmark >= actions.Length || actions[landmark] == -1)
            return false;
        int next = actions[landmark];
        if (next == -2)
        {
            job++;
            jobFrame = job < site.relief.jobs.Length ? site.relief.jobs[job].start : 0;
        }
        else jobFrame = next;
        return true;
    }

    public bool SurveyDone(PilgrimDungeon site) => site.field?.route == null || surveyStep >= site.field.route.Length;

    public bool Record(PilgrimDungeon site, int landmark)
    {
        if (site.rooms[room].kind != "field" || site.rooms[room].road || SurveyDone(site) || site.field.route[surveyStep] != landmark)
            return false;
        surveyStep++;
        return true;
    }

    public bool HasVaultItems(PilgrimDungeon site) => site.vault?.items == null
                                                      || items == (1 << site.vault.items.Length) - 1;

    public PilgrimLock Door(PilgrimDungeon site, PilgrimRoom from, int direction)
    {
        if (direction < 0 || direction >= 4 || from.links[direction] < 0)
            return PilgrimLock.Missing;
        if ((from.locks[direction] & ~seals) != 0)
            return PilgrimLock.Seals;
        int next = from.links[direction];
        var to = site.rooms[next];
        if (from.road && next != from.southLink && job < site.relief.jobs.Length)
            return PilgrimLock.Commission;
        if (from.kind == "field" && !from.road && next != 0 && !SurveyDone(site))
            return PilgrimLock.Survey;
        if (from.kind == "trial" && to.kind == "vault" && !TrialCleared(site))
            return PilgrimLock.Trial;
        if (from.kind == "vault" && to.kind == "altar" && !HasVaultItems(site))
            return PilgrimLock.Items;
        if (from.kind == "vault" && to.kind == "vault" &&
            (phases & from.phaseMasks[direction]) != from.phaseValues[direction])
            return PilgrimLock.Switches;
        return PilgrimLock.Open;
    }

    public string WorkVault(PilgrimDungeon site)
    {
        var current = site.rooms[room];
        if (current.kind != "vault")
            return "";
        if (current.item >= 0 && (items & (1 << current.item)) == 0)
        {
            items |= 1 << current.item;
            return "Collected " + site.vault.items[current.item] + ". " + current.text;
        }
        if (current.@switch >= 0)
        {
            int bit = 1 << current.@switch;
            phases ^= bit;
            return site.vault.switches[current.@switch] + ((phases & bit) != 0 ? " · set. " : " · rest. ") +
                   current.text;
        }
        return current.text;
    }

    public bool Walk(PilgrimDungeon site, int direction)
    {
        var from = site.rooms[room];
        if (Door(site, from, direction) != PilgrimLock.Open)
            return false;
        hasFieldCamp = false;
        room = from.links[direction];
        visited[room] = true;
        entrance = 1 + ((direction + 2) % 4);
        return true;
    }

    public string Operate(PilgrimWing wing, int number, int choice, bool second)
    {
        int bit = 1 << number;
        if (second && (tuned & bit) == 0)
            return "Set the first mechanism in " + wing.name + " before working this one.";
        int solved = second ? worked : tuned;
        if ((solved & bit) != 0)
            return "The mechanism holds its setting.";
        var machine = second ? wing.followup : wing.machine;
        var registers = second ? workshops : machines;
        int next = machine.states[registers[number]].next[choice];
        if (next == -1)
        {
            if (second)
                worked |= bit;
            else
                tuned |= bit;
            return second || !wing.HasWorkshop ? "Give your testimony in " + wing.name + "."
                                               : "The first mechanism is set. Continue to " + wing.bench + ".";
        }
        registers[number] = next;
        return machine.states[next].text;
    }

    public string Prove(PilgrimWing wing, int number, int choice)
    {
        int bit = 1 << number;
        if ((seals & bit) != 0)
            return wing.result;
        if ((seen & bit) == 0)
            return "You still need the account at " + wing.source + ".";
        if ((tuned & bit) == 0 || (wing.HasWorkshop && (worked & bit) == 0))
            return "Finish the working mechanism in " + wing.name + " before giving your account.";
        if (choice != wing.answer)
            return "That answer leaves something unexplained. Compare the choices with your field notes.";
        seals |= bit;
        return wing.result;
    }

    public bool TrialCleared(PilgrimDungeon site)
    {
        return site.trial?.rounds == null || trialRound == site.trial.rounds.Length;
    }

    public void SetPlate(PilgrimDungeon site, int tile)
    {
        if (TrialCleared(site) || seals != (1 << site.wings.Length) - 1)
            return;
        trialStarted = true;
        var round = site.trial.rounds[trialRound];
        int next = round.frames[trialFrame].next[tile];
        if (next >= 0)
            trialFrame = next;
        else
        {
            trialRound++;
            if (!TrialCleared(site))
                trialFrame = site.trial.rounds[trialRound].start;
        }
    }

    public void TakeRelic(PilgrimCatalogue book)
    {
        if (done)
            return;
        var site = book.dungeons[dungeon];
        if (!SurveyDone(site) || !TrialCleared(site) || !HasVaultItems(site) || site.rooms[room].kind != "altar" ||
            seals != (1 << site.wings.Length) - 1)
            return;
        if (dungeon + 1 == book.dungeons.Length)
        {
            done = true;
            active = excursion = false;
            return;
        }
        dungeon++;
        hasFieldCamp = false;
        vaultBegun = false;
        phases = items = 0;
        surveyStep = job = jobFrame = 0;
        jobStarted = false;
        trialStarted = false;
        trialFrame = trialRound = 0;
        room = entrance = seen = tuned = worked = seals = 0;
        visited = null;
        machines = workshops = null;
        Bind(book);
    }
}
}
