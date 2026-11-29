using System;

namespace Wizzard
{
    [Serializable]
    internal sealed class GloamPage
    {
        public int bit;
        public string room, speaker, title, text, plate, hint, clue;
    }

    [Serializable]
    internal sealed class GloamWatch
    {
        public GloamPage[] pages;
        public GloamPage coda;

        public GloamPage InDistrict(string district)
        {
            foreach (var page in pages)
                if (page.room == district) return page;
            return null;
        }

        public int Count(int mask)
        {
            int found = 0;
            foreach (var page in pages)
                if ((mask & page.bit) != 0) found++;
            return found;
        }

        // A missing leaf can be picked up in any order after the story ends.
        public int NextOwned(int mask, bool codaOwned, int index, int step)
        {
            int length = pages.Length + (codaOwned ? 1 : 0);
            for (int i = 0; i < length; i++)
            {
                index = (index + step + length) % length;
                if (index == pages.Length || (mask & pages[index].bit) != 0) return index;
            }
            return -1;
        }
    }
}
