using System;
using System.Collections.Generic;
using UnityEngine;

namespace Wizzard
{
    // Only the small book of recovered accounts is needed when browsing from Bellmarket.
    internal sealed class WatershedAlbum
    {
        [Serializable] sealed class Catalogue { public Entry[] entries; }
        [Serializable] sealed class Entry { public string relic, keeper, ending, letter; }

        public const string Prompt = "R / stick click · Relic album";
        const string Controls = "E / trigger · Next     Q / left grip · Previous\nR / stick · Witness book     J / A or X · Close";
        Catalogue catalogue;
        readonly List<KeyValuePair<string, string>> pages = new List<KeyValuePair<string, string>>();
        int page;
        public bool Open => pages.Count > 0;
        public static bool HasRecords(PilgrimCheckpoint save) => save != null && (save.done || save.dungeon > 0);
        public void Close() => pages.Clear();

        void Read(PilgrimCheckpoint save)
        {
            if (catalogue == null)
            {
                var source = Resources.Load<TextAsset>(PilgrimChamber.Root + "RelicAlbum");
                if (!source) throw new InvalidOperationException("Missing watershed relic album.");
                catalogue = JsonUtility.FromJson<Catalogue>(source.text);
                Resources.UnloadAsset(source);
            }
            int count = save.done ? catalogue.entries.Length : Math.Min(save.dungeon, catalogue.entries.Length);
            page = 0;
            for (int i = count - 1; i >= 0; i--)
            {
                var item = catalogue.entries[i];
                Add(item.relic, item.keeper + ". " + item.ending);
                if (!string.IsNullOrEmpty(item.letter)) Add("A letter from Tavi", item.letter);
            }
        }

        void Add(string title, string body)
        {
            var lines = BellwakeDisplay.Wrap(body, 47).Split('\n');
            for (int i = 0; i < lines.Length; i += 4)
                pages.Add(new KeyValuePair<string, string>(title, string.Join("\n", lines, i, Math.Min(4, lines.Length - i))));
        }

        public bool Handle(PilgrimCheckpoint save, BellwakeDisplay display, bool toggle, bool next, bool previous,
                           Action showWitnessBook)
        {
            if (toggle)
            {
                if (Open)
                {
                    Close();
                    showWitnessBook();
                    return true;
                }
                if (!HasRecords(save)) return false;
                Read(save);
            }
            else if (Open)
            {
                if (!next && !previous) return true;
                page = (page + (previous ? pages.Count - 1 : 1)) % pages.Count;
            }
            else return false;
            display.Say(pages[page].Key + "   " + (page + 1) + "/" + pages.Count,
                        pages[page].Value + "\n" + Controls);
            return true;
        }
    }
}
