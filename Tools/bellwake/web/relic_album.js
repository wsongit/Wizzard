import letters from "../pilgrimage/letters.json";

// Read from the playable catalogue so a witness always recalls the same ending
// the player saw at the altar. Start each reading at the most recent case.
export function earnedRelics(journey) {
  return journey.progress.done ? journey.book.dungeons.length : journey.progress.dungeon;
}

export function actLetter(index) {
  return (index + 1) % 8 === 0 ? letters[Math.floor(index / 8)] : null;
}

export function relicLeaves(journey, split) {
  const pages = [];
  for (let i = earnedRelics(journey) - 1; i >= 0; i--) {
    const volume = journey.book.dungeons[i];
    const add = (title, account) => {
      for (const text of split(account)) pages.push({ title, text });
    };
    add(volume.relic, volume.keeper + ". " + volume.ending);
    const letter = actLetter(i);
    if (letter) add("A letter from Tavi", letter);
  }
  return pages;
}
