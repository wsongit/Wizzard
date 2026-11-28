// Check the shipped album and the headset's text layout in a compiled Unity player assembly.
// Compile with Newtonsoft.Json, then pass the player DLL, RelicAlbum.json, Journey.json and letters.json.
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

internal static class CheckAlbum
{
    static void Require(bool valid, string message)
    {
        if (!valid) throw new InvalidOperationException(message);
    }

    static void ReadEntry(List<KeyValuePair<string, string>> pages, ref int page, string title,
                          string expected, MethodInfo wrap)
    {
        var text = new List<string>();
        while (page < pages.Count && pages[page].Key == title)
        {
            string body = pages[page++].Value;
            Require(body.Split('\n').Length <= 4, "Account exceeds the headset card.");
            string full = body + "\nE / trigger · Next     Q / left grip · Previous" +
                "\nR / stick · Witness book     J / A or X · Close";
            Require((string)wrap.Invoke(null, new object[] { full, 51 }) == full,
                    "Display wrapped an already paginated account.");
            text.Add(body.Replace('\n', ' '));
        }
        Require(string.Join(" ", text) == expected, "Displayed evidence differs for " + title);
    }

    static void Main(string[] args)
    {
        var assembly = Assembly.LoadFrom(args[0]);
        var albumType = assembly.GetType("Wizzard.WatershedAlbum", true);
        var displayType = assembly.GetType("Wizzard.BellwakeDisplay", true);
        var saveType = assembly.GetType("Wizzard.PilgrimCheckpoint", true);
        const BindingFlags fields = BindingFlags.NonPublic | BindingFlags.Instance;
        var album = Activator.CreateInstance(albumType, true);
        // Load the same resource as the Unity scene. Resource I/O itself requires the engine.
        var catalogue = albumType.GetField("catalogue", fields);
        catalogue.SetValue(album, JsonConvert.DeserializeObject(File.ReadAllText(args[1]), catalogue.FieldType));
        var dungeons = (JArray)JObject.Parse(File.ReadAllText(args[2]))["dungeons"];
        var letters = JArray.Parse(File.ReadAllText(args[3]));
        var open = albumType.GetMethod("Read", fields);
        var hasRecords = albumType.GetMethod("HasRecords");
        var wrap = displayType.GetMethod("Wrap", BindingFlags.NonPublic | BindingFlags.Static);
        int screens = 0;
        for (int count = 0; count <= dungeons.Count; count++)
        {
            var save = Activator.CreateInstance(saveType);
            saveType.GetField("dungeon").SetValue(save, Math.Min(count, dungeons.Count - 1));
            saveType.GetField("done").SetValue(save, count == dungeons.Count);
            Require((bool)hasRecords.Invoke(null, new[] { save }) == (count > 0), "Album availability");
            open.Invoke(album, new[] { save });
            var pages = (List<KeyValuePair<string, string>>)albumType.GetField("pages", fields).GetValue(album);
            int page = 0;
            for (int i = count - 1; i >= 0; i--)
            {
                var d = dungeons[i];
                ReadEntry(pages, ref page, (string)d["relic"], (string)d["keeper"] + ". " + (string)d["ending"], wrap);
                if ((i + 1) % 8 == 0)
                    ReadEntry(pages, ref page, "A letter from Tavi", (string)letters[i / 8], wrap);
            }
            Require(page == pages.Count, "Unrecorded testimony shown.");
            screens += pages.Count;
            albumType.GetMethod("Close").Invoke(album, null);
        }
        const string breaks = "The brass foot\n\nNell’s book\nThe market roll";
        Require((string)wrap.Invoke(null, new object[] { breaks, 51 }) == breaks, "Printed paragraph breaks");
        Console.WriteLine("{0} archive states, {1} headset pages and {2} act letters passed.",
                          dungeons.Count + 1, screens, letters.Count);
    }
}
