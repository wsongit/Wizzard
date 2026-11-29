// A single ink sheet serves both eyes. Repaint on a page turn or image decode.
export class GloamReader {
  constructor(print, changed) {
    this.print = print;
    this.changed = changed;
    this.reader = document.getElementById("gloam-reader");
    this.image = document.getElementById("gloam-plate");
    this.sheet = document.createElement("canvas");
    this.sheet.width = 768;
    this.sheet.height = 544;
    this.image.onload = this.image.onerror = () => {
      if (this.open) this.drawSheet();
    };
  }

  get open() { return !this.reader.hidden; }

  show(pages, clue) {
    this.pages = pages;
    this.clue = clue;
    this.index = 0;
    this.reader.hidden = false;
    this.display();
  }

  close() {
    this.reader.hidden = true;
    this.pages = [];
    this.image.removeAttribute("src");
  }

  turn(step) {
    if (!this.open || this.pages.length < 2) return false;
    this.index = (this.index + step + this.pages.length) % this.pages.length;
    this.display();
    return true;
  }

  display() {
    const page = this.pages[this.index];
    const previous = document.getElementById("gloam-previous");
    const next = document.getElementById("gloam-next");
    previous.disabled = next.disabled = this.pages.length < 2;
    document.getElementById("gloam-title").textContent = page.title;
    document.getElementById("gloam-text").textContent = page.text;
    document.getElementById("gloam-speaker").textContent = page.speaker;
    document.getElementById("gloam-position").textContent = (this.index + 1) + " / " + this.pages.length;
    const note = document.getElementById("gloam-clue");
    note.hidden = !this.clue || this.index !== this.pages.length - 1;
    note.textContent = note.hidden ? "" : this.clue;
    this.image.alt = page.alt;
    this.image.src = this.print(page.plate);
    this.drawSheet();
  }

  drawSheet() {
    const page = this.pages[this.index];
    const ink = this.sheet.getContext("2d");
    ink.fillStyle = "#e6d3a9";
    ink.fillRect(0, 0, 768, 544);
    ink.fillStyle = "#342c2a";
    ink.fillRect(0, 0, 768, 52);
    ink.fillStyle = "#f3d6a1";
    ink.font = "bold 23px Georgia";
    ink.fillText("The Gloam Watch", 34, 34);
    ink.textAlign = "right";
    ink.fillText((this.index + 1) + " / " + this.pages.length, 734, 34);
    ink.textAlign = "left";
    ink.fillStyle = "#31272a";
    ink.font = "bold 35px Georgia";
    ink.fillText(page.title, 34, 101);
    ink.font = "23px Georgia";
    ink.fillText(page.speaker, 36, 137);
    if (this.image.complete && this.image.naturalWidth) {
      const width = Math.min(325, 197 * this.image.naturalWidth / this.image.naturalHeight);
      const height = width * this.image.naturalHeight / this.image.naturalWidth;
      ink.imageSmoothingEnabled = false;
      ink.drawImage(this.image, 736 - width, 71, width, height);
    }
    ink.font = "30px Georgia";
    let line = "", baseline = 299;
    for (const word of page.text.split(/\s+/)) {
      const next = line ? line + " " + word : word;
      if (line && ink.measureText(next).width > 698) {
        ink.fillText(line, 35, baseline);
        baseline += 35;
        line = word;
      } else line = next;
    }
    ink.fillText(line, 35, baseline);
    if (this.clue && this.index === this.pages.length - 1) {
      ink.font = "italic 22px Georgia";
      ink.fillText(this.clue, 35, 480, 696);
    }
    ink.fillStyle = "#3d3430";
    ink.fillRect(0, 503, 768, 41);
    ink.fillStyle = "#fff0c8";
    ink.font = "20px sans-serif";
    ink.fillText("Trigger · Next     Left grip · Previous     Right grip · Back", 35, 531);
    this.changed();
  }
}
