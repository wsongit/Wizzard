// State shared by all rooms in the current volume. The six wax seals are
// independent, so a reader may gather evidence, work a machine and return later.
const bearing = ["North", "East", "South", "West"];
const bounded = (n, limit) =>
  Number.isInteger(n) && n >= 0 && n < limit ? n : 0;

export class PilgrimJourney {
  constructor(book, saved) {
    this.book = book;
    const d = bounded(saved?.dungeon, book.dungeons.length);
    const volume = book.dungeons[d],
      full = (1 << volume.wings.length) - 1;
    const rounds = volume.trial?.rounds || [],
      round =
        Number.isInteger(saved?.round) &&
        saved.round >= 0 &&
        saved.round <= rounds.length
          ? saved.round
          : 0;
    const frame =
      round < rounds.length &&
      Number.isInteger(saved?.frame) &&
      saved.frame >= 0 &&
      saved.frame < rounds[round].frames.length
        ? saved.frame
        : rounds[round]?.start || 0;
    const jobs = volume.relief?.jobs || [];
    const job = Number.isInteger(saved?.job) && saved.job >= 0 && saved.job <= jobs.length ? saved.job : 0;
    const current = jobs[job];
    const jobFrame = Number.isInteger(saved?.jobFrame) && current?.states[saved.jobFrame] ? saved.jobFrame : current?.start || 0;
    this.progress = {
      job, jobFrame, waysides: (saved?.waysides || 0) & 65535,
      phases:
        (Number.isInteger(saved?.phases)
          ? saved.phases
          : volume.vault?.initial || 0) & 7,
      items: (saved?.items || 0) & 7,
      entry:
        Number.isInteger(saved?.entry) && saved.entry >= 0 && saved.entry < 4
          ? saved.entry
          : -1,
      visited: [
        ...new Set([
          0,
          bounded(saved?.room, volume.rooms.length),
          ...(Array.isArray(saved?.visited)
            ? saved.visited.filter(
                (i) => Number.isInteger(i) && i >= 0 && i < volume.rooms.length,
              )
            : []),
        ]),
      ],
      surveyStep:
        Number.isInteger(saved?.surveyStep) &&
        saved.surveyStep >= 0 &&
        saved.surveyStep <= (volume.field?.route.length || 0)
          ? saved.surveyStep
          : 0,
      camp:
        Array.isArray(saved?.camp) &&
        saved.camp.length === 3 &&
        saved.camp.every(Number.isFinite)
          ? saved.camp
          : null,
      round,
      frame,
      excursion: saved?.excursion === true && saved?.done !== true,
      active: saved?.active === true && saved?.done !== true,
      done: saved?.done === true,
      dungeon: d,
      room: bounded(saved?.room, volume.rooms.length),
      seen: (saved?.seen || 0) & full,
      worked: (saved?.worked || 0) & full,
      tuned: (saved?.tuned || 0) & full,
      seals: (saved?.seals || 0) & full,
      followups: volume.wings.map((w, i) =>
        Number.isInteger(saved?.followups?.[i]) &&
        saved.followups[i] >= 0 &&
        saved.followups[i] < w.followup.states.length
          ? saved.followups[i]
          : w.followup.start,
      ),
      machines: volume.wings.map((w, i) =>
        Number.isInteger(saved?.machines?.[i]) &&
        saved.machines[i] >= 0 &&
        saved.machines[i] < w.machine.states.length
          ? saved.machines[i]
          : w.machine.start,
      ),
    };
  }
  get volume() {
    return this.book.dungeons[this.progress.dungeon];
  }
  get room() {
    return this.volume.rooms[this.progress.room];
  }
  get field() {
    return this.room.road ? this.volume.relief : this.volume.field;
  }
  get currentJob() {
    return this.volume.relief?.jobs[this.progress.job];
  }
  waysideBit(i) {
    return 1 << (4 * Math.floor(this.progress.dungeon / 8) + i - 6);
  }
  reliefNote() {
    const job = this.currentJob;
    return job ? job.title + " · " + job.states[this.progress.jobFrame].text
      : this.volume.relief.ending + " Follow the north road.";
  }
  get wing() {
    return this.volume.wings[this.room.wing];
  }
  get full() {
    return (1 << this.volume.wings.length) - 1;
  }
  get count() {
    return this.volume.wings.filter((_, i) => this.progress.seals & (1 << i))
      .length;
  }
  due(mainRoom) {
    return (
      mainRoom >= 1 &&
      mainRoom <= 4 &&
      !this.progress.done &&
      this.progress.dungeon < Math.min(this.book.dungeons.length, mainRoom * 8)
    );
  }
  begin() {
    this.progress.active = !this.progress.done;
  }
  missing(mask) {
    return this.volume.wings
      .filter((_, i) => mask & (1 << i) && !(this.progress.seals & (1 << i)))
      .map((w) => w.name)
      .join(", ");
  }
  lockReason(room, i, target) {
    const d = this.volume,
      p = this.progress,
      to = d.rooms[target],
      missing = this.missing(room.locks[i]);
    if (missing) return "Seals required: " + missing;
    if (room.road && target !== room.southLink && this.currentJob) return this.reliefNote();
    if (
      room.kind === "field" && !room.road &&
      target !== 0 &&
      p.surveyStep < d.field.route.length
    )
      return (
        "Complete the field survey · " +
        p.surveyStep +
        "/" +
        d.field.route.length +
        " marks"
      );
    if (room.kind === "trial" && to.kind === "vault" && this.trialRound())
      return "Finish all three rounds of the floor trial.";
    if (room.kind === "vault") {
      if (to.kind === "altar" && p.items !== 7)
        return (
          "Recover " +
          d.vault.items.filter((_, n) => !(p.items & (1 << n))).join(", ") +
          "."
        );
      if (to.kind === "vault") {
        const mask = room.phaseMasks[i],
          value = room.phaseValues[i],
          diff = (p.phases ^ value) & mask;
        if (diff)
          return (
            "Set " +
            d.vault.switches
              .flatMap((name, n) =>
                diff & (1 << n)
                  ? [name + " " + (value & (1 << n) ? "on" : "off")]
                  : [],
              )
              .join(", ") +
            "."
          );
      }
    }
    return "";
  }
  door(i, roomIndex = this.progress.room) {
    const room = this.volume.rooms[roomIndex],
      target = room.links[i];
    if (target < 0) return null;
    const reason = this.lockReason(room, i, target),
      name = this.volume.rooms[target].name;
    return {
      index: i,
      label:
        (room.kind === "field"
          ? target === (room.southLink || 0)
            ? "South"
            : "North"
          : bearing[i]) +
        " · " +
        name,
      locked: !!reason,
      text: reason || "Pass through to " + name,
    };
  }
  vaultStation() {
    const r = this.room,
      v = this.volume.vault,
      p = this.progress;
    if (r.item >= 0 && !(p.items & (1 << r.item)))
      return { index: 1, label: "Recover " + v.items[r.item], text: r.text };
    if (r.switch >= 0)
      return {
        index: 1,
        label:
          v.switches[r.switch] +
          " · " +
          (p.phases & (1 << r.switch) ? "On" : "Off"),
        text: r.text,
      };
    return { index: 1, label: r.name, text: r.text };
  }
  mechanism() {
    return this.room.kind === "workshop"
      ? this.wing.followup
      : this.wing.machine;
  }
  stations() {
    const r = this.room,
      w = this.wing;
    switch (r.kind) {
      case "vault":
        return [this.vaultStation()];
      case "entry":
        return [
          { index: 1, label: this.volume.keeper, text: this.volume.intro },
        ];
      case "clue":
        return [{ index: 1, label: w.source, text: w.observation }];
      case "workshop":
      case "machine":
        return this.mechanism().labels.map((label, index) => ({
          index,
          label,
          text: this.mechanism().rule,
        }));
      case "proof":
        return w.options.map((label, index) => ({
          index,
          label,
          text: w.question,
        }));
      case "altar":
        return [
          {
            index: 1,
            label: this.volume.relic,
            text: this.count + "/" + this.volume.wings.length + " seals",
          },
        ];
      default:
        return [];
    }
  }
  trialRound() {
    return this.volume.trial?.rounds[this.progress.round];
  }
  trialFrame() {
    return this.trialRound()?.frames[this.progress.frame];
  }
  activate(type, i) {
    const p = this.progress,
      r = this.room,
      w = this.wing,
      bit = 1 << r.wing;
    if (type === "door") {
      const d = this.door(i);
      if (!d) return null;
      if (d.locked) return { title: d.label, text: d.text };
      p.camp = null;
      p.entry = (i + 2) % 4;
      p.room = r.links[i];
      if (!p.visited.includes(p.room)) p.visited.push(p.room);
      return { travel: true, from: (i + 2) % 4 };
    }
    if (type === "site" && r.road) {
      const job = this.currentJob, site = this.field.sites[i];
      if (!site) return null;
      if (site.record) {
        const bit = this.waysideBit(i);
        const first = !(p.waysides & bit);
        p.waysides |= bit;
        return {title: site.name, text: site.record, chime: first};
      }
      const next = job?.states[p.jobFrame].next[i] ?? -1;
      if (next === -2) {
        p.job++;
        p.jobFrame = this.currentJob?.start || 0;
      } else if (next >= 0) p.jobFrame = next;
      return {title: site.name, text: this.reliefNote(), chime: next !== -1};
    }
    if (type === "site" && r.kind === "field") {
      const f = this.volume.field,
        site = f.sites[i];
      if (!site) return null;
      if (f.route[p.surveyStep] !== i) {
        const step = f.route.indexOf(i);
        return {
          title: site.name,
          text:
            step >= 0 && step < p.surveyStep
              ? f.records[step]
              : f.clues[p.surveyStep] ||
                "All marks are entered. The north threshold is open.",
        };
      }
      const record = f.records[p.surveyStep++];
      return {
        title: site.name,
        text:
          record +
          " " +
          (f.clues[p.surveyStep] ||
            "All marks are entered. The north threshold is open."),
        chime: true,
      };
    }
    if (type === "plate" && r.kind === "trial") {
      const round = this.trialRound(),
        frame = this.trialFrame();
      if (!frame || i < 0 || i > 8) return null;
      const next = frame.next[i];
      if (next === p.frame)
        return {
          title: round.name,
          text: "That tile stays fixed.",
          turn: true,
        };
      if (next >= 0) {
        p.frame = next;
        return { title: round.name, text: "", turn: true };
      }
      p.round++;
      p.frame = this.trialRound()?.start || 0;
      return {
        title: round.name,
        text: this.trialRound()
          ? this.trialRound().name + " · " + this.trialRound().rule
          : this.volume.vault
            ? "The gate to " +
              this.volume.vault.name +
              " is open. " +
              this.volume.vault.brief
            : "The trial is complete. Claim " +
              this.volume.relic +
              " at the altar.",
        chime: true,
      };
    }
    const target = this.stations().find((t) => t.index === i);
    if (!target) return null;
    if (r.kind === "vault") {
      const v = this.volume.vault;
      if (r.item >= 0 && !(p.items & (1 << r.item))) {
        p.items |= 1 << r.item;
        return {
          title: v.items[r.item],
          text: r.text + " Recovered: " + v.items[r.item] + ".",
          chime: true,
        };
      }
      if (r.switch >= 0) {
        p.phases ^= 1 << r.switch;
        return {
          title: v.switches[r.switch],
          text:
            r.text +
            " " +
            v.switches[r.switch] +
            " is now " +
            (p.phases & (1 << r.switch) ? "on." : "off."),
          chime: true,
        };
      }
      return { title: r.name, text: r.text };
    }
    if (r.kind === "clue") {
      p.seen |= bit;
      return { title: w.source, text: w.observation };
    }
    if (r.kind === "machine" || r.kind === "workshop") {
      const advanced = r.kind === "workshop",
        mask = advanced ? "worked" : "tuned",
        states = advanced ? p.followups : p.machines;
      if (advanced && !(p.tuned & bit))
        return {
          title: w.name,
          text:
            "First set the mechanism in " +
            this.volume.rooms.find(
              (q) => q.kind === "machine" && q.wing === r.wing,
            ).name +
            ".",
        };
      const solved = advanced
        ? "Workshop complete. Give your testimony in " + w.name + "."
        : "First mechanism set. Continue to " + w.bench + ".";
      if (p[mask] & bit) return { title: w.name, text: solved };
      const machine = this.mechanism(),
        next = machine.states[states[r.wing]].next[i];
      if (next < 0) {
        p[mask] |= bit;
        return { title: w.name, text: solved, chime: true };
      }
      states[r.wing] = next;
      return { title: w.name, text: machine.states[next].text, turn: true };
    }
    if (r.kind === "proof") {
      if (p.seals & bit) return { title: w.name, text: w.result };
      if (!(p.seen & bit))
        return {
          title: w.name,
          text: "Read " + w.source + " before giving evidence.",
        };
      if (!(p.worked & bit))
        return {
          title: w.name,
          text: "Finish the mechanism and its workshop before giving evidence.",
        };
      if (i !== w.answer)
        return {
          title: w.name,
          text:
            "The evidence points elsewhere. Open your journal to read " +
            w.source +
            " again.",
        };
      p.seals |= bit;
      return { title: w.name, text: w.result, chime: true };
    }
    if (r.kind === "altar") {
      if (this.volume.field && p.surveyStep < this.volume.field.route.length)
        return {
          title: this.volume.relic,
          text: "Complete the field survey. Your journal holds the next clue.",
        };
      if (p.seals !== this.full)
        return {
          title: this.volume.relic,
          text: "Seals required: " + this.missing(this.full),
        };
      if (this.trialRound())
        return {
          title: this.volume.relic,
          text: "Finish the floor trial before taking the relic.",
        };
      if (this.volume.vault && p.items !== 7)
        return {
          title: this.volume.relic,
          text:
            "The vault is still missing " +
            this.volume.vault.items
              .filter((_, n) => !(p.items & (1 << n)))
              .join(", ") +
            ".",
        };
      const text = this.volume.ending,
        title = this.volume.relic;
      if (p.dungeon + 1 === this.book.dungeons.length) {
        p.excursion = false;
        p.done = true;
        p.active = false;
        return { complete: true, title, text };
      }
      p.dungeon++;
      p.entry = -1;
      p.items = 0;
      p.phases = this.volume.vault?.initial || 0;
      p.camp = null;
      p.surveyStep = 0;
      p.job = 0;
      p.jobFrame = this.currentJob?.start || 0;
      p.visited = [0];
      p.room = p.round = 0;
      p.frame = this.trialRound()?.start || 0;
      p.seen = p.tuned = p.worked = p.seals = 0;
      p.followups = this.volume.wings.map((q) => q.followup.start);
      p.machines = this.volume.wings.map((q) => q.machine.start);
      return { travel: true, title, text };
    }
    return { title: target.label, text: target.text };
  }
  page() {
    const p = this.progress,
      r = this.room,
      w = this.wing;
    if (r.kind === "machine" || r.kind === "workshop") {
      const a = r.kind === "workshop";
      return (a ? p.worked : p.tuned) & (1 << r.wing)
        ? "Mechanism set"
        : this.mechanism().states[(a ? p.followups : p.machines)[r.wing]].text;
    }
    if (r.road) return this.reliefNote();
    if (r.kind === "field")
      return (
        this.volume.field.clues[p.surveyStep] ||
        "Survey complete. Return to the north threshold."
      );
    if (r.kind === "trial")
      return (
        this.trialRound()?.rule ||
        (this.volume.vault
          ? "Trial complete. Enter " + this.volume.vault.name + "."
          : "Trial complete. Visit the altar.")
      );
    if (r.kind === "vault")
      return (
        this.volume.vault.name +
        " · " +
        this.volume.vault.items.filter((_, n) => p.items & (1 << n)).length +
        "/3 recovered"
      );
    if (r.kind === "proof") return w.question;
    if (r.kind === "clue") return w.source;
    if (r.kind === "altar")
      return (
        this.count +
        "/" +
        this.volume.wings.length +
        " seals · " +
        this.volume.relic
      );
    if (r.kind === "entry") return "The field arch leads to " + this.volume.field.title + ".";
    return "";
  }
  notes() {
    const p = this.progress,
      v = this.volume;
    const pages = [
      v.title +
        " · " +
        this.count +
        "/" +
        v.wings.length +
        " seals\n" +
        v.intro,
    ];
    if (this.room.kind === "vault") {
      const vlt = v.vault;
      pages.push(vlt.name + " · " + vlt.brief);
      pages.push(
        vlt.switches
          .map((name, n) => name + " " + (p.phases & (1 << n) ? "on" : "off"))
          .join(" · "),
      );
      pages.push(
        vlt.items
          .map(
            (name, n) =>
              name + " · " + (p.items & (1 << n) ? "recovered" : "missing"),
          )
          .join("; "),
      );
    }
    if (this.room.road) {
      pages.push(v.relief.brief + " " + this.reliefNote());
      v.relief.sites.forEach((site, i) => {
        if (site.record && (p.waysides & this.waysideBit(i)))
          pages.push(site.name + " · " + site.record);
      });
    }
    if (v.field && (!this.room.road && this.room.kind === "field" || p.surveyStep)) {
      pages.push(v.field.title + " · " + v.field.brief);
      for (let i = 0; i < p.surveyStep; i++)
        pages.push(
          v.field.sites[v.field.route[i]].name + " · " + v.field.records[i],
        );
      if (this.room.kind === "field") pages.push(this.page());
    }
    if (this.room.kind === "trial" && this.trialRound())
      pages.push(this.trialRound().name + " · " + this.trialRound().rule);
    pages.push(
      "At " +
        this.room.name +
        "\n" +
        this.room.links
          .flatMap((_, i) => {
            const d = this.door(i);
            return d ? [d.label + (d.locked ? " (sealed)" : "")] : [];
          })
          .join("\n"),
    );
    for (const [i, w] of v.wings.entries()) {
      const bit = 1 << i,
        entries = [];
      if (p.seen & bit) entries.push(w.observation);
      if (p.tuned & bit) entries.push("Mechanism set.");
      if (p.worked & bit) entries.push("Workshop complete.");
      if (p.seals & bit) entries.push(w.result);
      if (entries.length) pages.push(w.name + "\n" + entries.join(" "));
    }
    if (p.dungeon) {
      const past = this.book.dungeons.slice(0, p.dungeon);
      for (let i = 0; i < past.length; i += 4)
        pages.push(
          "Relics recovered · " +
            past
              .slice(i, i + 4)
              .map((v) => v.relic)
              .join(", "),
        );
    }
    return pages;
  }
}
