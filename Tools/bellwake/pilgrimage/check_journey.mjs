// Replay the independent data auditor's inputs through the actual browser rules.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { PilgrimJourney } from "../web/pilgrim_journey.js";

const [contentPath, routePath] = process.argv.slice(2);
if (!routePath)
  throw new Error(
    "Run audit.py --replay route.json, then pass Journey.json and route.json.",
  );
const book = JSON.parse(readFileSync(contentPath)),
  routes = JSON.parse(readFileSync(routePath));
let game = new PilgrimJourney(book);
game.begin();
let inputs = 0,
  resumes = 0,
  wrongAnswers = 0,
  deniedGates = 0,
  deniedSurveyExits = 0,
  deniedVaults = 0,
  deniedRelics = 0,
  vaultPickups = 0,
  vaultTurns = 0,
  wrongSites = 0,
  deniedHearings = 0,
  deniedAltars = 0;
const canonical = (save) =>
  JSON.stringify({
    ...save,
    visited: [...(save.visited || [])].sort((a, b) => a - b),
  });
const restore = (save) =>
  new PilgrimJourney(book, JSON.parse(JSON.stringify(save)));
for (const [dungeon, route] of routes.entries()) {
  const volume = book.dungeons[dungeon],
    ward = Math.floor(dungeon / 8) + 1;
  assert.equal(game.due(ward), true);
  if (dungeon % 8 === 0) assert.equal(game.due(ward - 1), false);
  game.begin();
  for (const [room, type, button] of route) {
    assert.equal(game.progress.dungeon, dungeon);
    assert.equal(game.progress.room, room);
    assert.ok(game.progress.active && !game.progress.done);
    const data = volume.rooms[room];
    for (let d = 0; d < 4; d++) {
      if (type !== "door" || !game.door(d)?.locked) continue;
      const before = JSON.stringify(game.progress);
      assert.ok(!game.activate("door", d)?.travel);
      assert.equal(JSON.stringify(game.progress), before);
      deniedGates++;
    }
    if (type === "site") {
      const back = data.links.indexOf(0);
      assert.equal(
        game.door(back).locked,
        false,
        "Survey blocked the return to camp",
      );
      for (let bearing = 0; bearing < data.links.length; bearing++) {
        if (data.links[bearing] <= 0) continue;
        assert.equal(
          game.door(bearing).locked,
          true,
          "Survey opened the onward arch early",
        );
        assert.ok(!game.activate("door", bearing).travel);
        deniedSurveyExits++;
      }
      const wrong = volume.field.sites.findIndex((_, i) => i !== button);
      if (wrong >= 0) {
        const before = game.progress.surveyStep;
        game.activate(type, wrong);
        assert.equal(
          game.progress.surveyStep,
          before,
          "Wrong landmark advanced the survey",
        );
        wrongSites++;
      }
    }
    if (type === "station" && data.kind === "workshop") {
      const clone = restore(game.progress);
      clone.progress.tuned &= ~(1 << data.wing);
      const before = JSON.stringify(clone.progress);
      clone.activate("station", button);
      assert.equal(
        JSON.stringify(clone.progress),
        before,
        "Workshop ran before its first machine",
      );
    }
    if (type === "station" && data.kind === "proof") {
      const mask = 1 << data.wing,
        wing = volume.wings[data.wing];
      for (const flag of ["seen", "worked"]) {
        const clone = restore(game.progress);
        clone.progress[flag] &= ~mask;
        clone.activate("station", wing.answer);
        assert.equal(
          clone.progress.seals & mask,
          0,
          `Hearing admitted missing ${flag}`,
        );
        deniedHearings++;
      }
      for (let i = 0; i < 3; i++) {
        if (i === wing.answer) continue;
        const before = JSON.stringify(game.progress);
        game.activate("station", i);
        assert.equal(
          JSON.stringify(game.progress),
          before,
          "Wrong evidence signed a hearing",
        );
        wrongAnswers++;
      }
    }
    if (type === "door" && volume.vault) {
      const destination = volume.rooms[data.links[button]];
      if (data.kind === "trial" && destination.kind === "vault") {
        const unfinished = restore(game.progress);
        unfinished.progress.round = volume.trial.rounds.length - 1;
        assert.equal(
          unfinished.door(button).locked,
          true,
          "Vault opened before the trial",
        );
        assert.ok(!unfinished.activate(type, button).travel);
        deniedVaults++;
      }
      if (data.kind === "vault" && destination.kind === "altar") {
        for (let item = 0; item < 3; item++) {
          const missing = restore(game.progress);
          missing.progress.items &= ~(1 << item);
          assert.equal(
            missing.door(button).locked,
            true,
            "Relic opened without all three finds",
          );
          assert.ok(!missing.activate(type, button).travel);
          deniedRelics++;
        }
      }
    }
    if (type === "station" && data.kind === "altar") {
      if (volume.trial) {
        const missing = restore(game.progress);
        missing.progress.round = volume.trial.rounds.length - 1;
        missing.progress.frame = volume.trial.rounds.at(-1).start;
        const before = JSON.stringify(missing.progress);
        missing.activate(type, button);
        assert.equal(
          JSON.stringify(missing.progress),
          before,
          "Altar skipped the floor trial",
        );
        deniedAltars++;
      }
      for (let wing = 0; wing < volume.wings.length; wing++) {
        const clone = restore(game.progress);
        clone.progress.seals &= ~(1 << wing);
        const before = JSON.stringify(clone.progress);
        clone.activate(type, button);
        assert.equal(
          JSON.stringify(clone.progress),
          before,
          "Altar accepted an incomplete volume",
        );
        deniedAltars++;
      }
    }
    const previousItems = game.progress.items,
      previousPhases = game.progress.phases;
    const result = game.activate(type, button);
    if (type === "station" && data.kind === "vault") {
      if (data.item >= 0 && !(previousItems & (1 << data.item))) {
        assert.equal(game.progress.items, previousItems | (1 << data.item));
        vaultPickups++;
      } else {
        assert.ok(
          data.switch >= 0,
          "Independent solver activated a scenery station",
        );
        assert.equal(game.progress.phases, previousPhases ^ (1 << data.switch));
        vaultTurns++;
      }
    }
    assert.ok(result, `Missing interaction ${[dungeon, room, type, button]}`);
    if (type === "door") assert.equal(result.travel, true);
    if (++inputs % 17 === 0 || data.kind === "altar") {
      const saved = canonical(game.progress);
      game = restore(game.progress);
      assert.equal(
        canonical(game.progress),
        saved,
        "Restore changed campaign state",
      );
      resumes++;
    }
  }
}
assert.ok(game.progress.done && !game.progress.active);
game.begin();
assert.ok(!game.progress.active, "Finished save restarted the pilgrimage");
console.log(
  JSON.stringify(
    {
      inputs,
      resumes,
      wrongAnswers,
      deniedGates,
      deniedSurveyExits,
      deniedVaults,
      deniedRelics,
      vaultPickups,
      vaultTurns,
      wrongSites,
      deniedHearings,
      deniedAltars,
      ending: game.progress.done,
    },
    null,
    2,
  ),
);
