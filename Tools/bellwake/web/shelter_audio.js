const positions = {
  OvenRoom: [-2.72, 1.27, -1.10],
  LampRoom: [-2.60, 1.65, -2.82],
};

// Keep a single room loop. Muted visits never request its audio file.
export class ShelterAudio {
  constructor(url) {
    this.url = url;
    this.clip = null;
    this.voice = null;
    this.audible = false;
  }

  enter(layout, audible) {
    this.leave();
    this.clip = layout === "baker" ? "OvenRoom" : layout === "watch" ? "LampRoom" : null;
    this.listen(audible);
  }

  listen(audible) {
    if (!this.clip || this.audible === audible) return;
    this.audible = audible;
    if (!audible) {
      this.voice?.pause();
      return;
    }
    if (!this.voice) {
      this.voice = new Audio(this.url(this.clip));
      this.voice.loop = true;
      this.voice.volume = .57;
    }
    this.voice.play().catch(() => {});
  }

  at(ear) {
    if (!this.voice || !this.audible) return;
    const [x, y, z] = positions[this.clip];
    const d2 = (ear.x - x) ** 2 + (ear.y - y) ** 2 + (ear.z - z) ** 2;
    this.voice.volume = .30 + .29 / (1 + d2 / 8);
  }

  leave() {
    if (this.voice) {
      this.voice.pause();
      this.voice.removeAttribute("src");
      this.voice.load();
    }
    this.voice = null;
    this.clip = null;
    this.audible = false;
  }
}
