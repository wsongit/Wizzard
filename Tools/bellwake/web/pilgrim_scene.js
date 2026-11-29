import * as T from "three";
import { PilgrimCollision } from "./pilgrim_collision.js";
import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

const gates = [
  [0, 1.5, -9.25],
  [9.25, 1.5, 0],
  [0, 1.5, 9.25],
  [-9.25, 1.5, 0],
];
const desks = [
  [-3, 1, -3],
  [0, 1, -4],
  [3, 1, -3],
];
const relicBase = new T.Vector3(0, 0.878, -4);
const relicLabel = new T.Vector3(...desks[0]);
const vector = new T.Vector3(),
  ray = new T.Ray();

export function pilgrimSpawn(from, journey, tree) {
  const r = journey.room,
    field = r.kind === "field",
    vault = r.kind === "vault";
  if (field || vault) {
    const direction =
      from ?? (journey.progress.entry < 0 ? null : journey.progress.entry);
    const f = field ? journey.field : r;
    const chosen = field
      ? r.links[direction] === (r.southLink || 0) || direction == null
        ? f.south
        : f.north
      : r.doors[direction ?? r.links.findIndex((i) => i >= 0)];
    const gate = new T.Vector3(...chosen),
      inward = new T.Vector3(-gate.x, 0, -gate.z).normalize();
    gate.addScaledVector(inward, 2.25);
    const saved = field && from == null ? journey.progress.camp : null;
    const probe =
      saved &&
      Math.abs(saved[0]) <= f.span / 2 &&
      Math.abs(saved[2]) <= f.span / 2
        ? new T.Vector3(...saved)
        : gate.clone();
    ray.set(
      vector.copy(probe).add(new T.Vector3(0, 1.6, 0)),
      new T.Vector3(0, -1, 0),
    );
    const ground = tree.rayIntersect(ray);
    if (
      ground &&
      ground.distance < 6 &&
      ground.triangle.getNormal(vector).y > 0.55
    )
      return probe.setY(ground.position.y + 0.08);
    return gate.setY(gate.y + 0.08);
  }
  if (from === null || from === undefined) return new T.Vector3(0, 0.08, 6.2);
  return new T.Vector3(gates[from][0] * 0.76, 0.08, gates[from][2] * 0.76);
}

function wrap(ctx, text, width) {
  const lines = [];
  let line = "";
  for (const word of text.split(/\s+/)) {
    if (line && ctx.measureText(line + " " + word).width > width) {
      lines.push(line);
      line = word;
    } else line += (line ? " " : "") + word;
  }
  if (line) lines.push(line);
  return lines;
}

// Four regional palettes occupy matched pairs of rows in PilgrimPaint.
// Signs and distant panoramas below the material swatches carry their own light.
const moonSurface = [.40, .51, .71], moonPath = [.61, .68, .81];
const torchSurface = [.80, .69, .69], torchFloor = [.92, .79, .73];
const lamplight = [1.38, 1.12, .79], detail = [1, 1, 1];

function pilgrimIllumination(u, v, outside) {
  const column = Math.floor(u * 16), row = Math.floor((1 - v) * 16);
  if (row >= 8) return detail;
  const lower = row % 2 === 1;
  if ((!lower && column === 6) || (lower && (column === 0 || column === 2 || column === 14))) return lamplight;
  const walkway = !lower && (column === 0 || column === 9 || column === 14);
  if (outside) return walkway ? moonPath : moonSurface;
  return walkway ? torchFloor : torchSurface;
}

function paintedGeometry(m, sceneArt) {
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(m.pos, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(m.uv, 2));
  const colors = new Float32Array(m.light.length * 3);
  const outside = sceneArt && /(?:Field|Return)$/.test(sceneArt);
  for (let i = 0; i < m.light.length; i++) {
    // Portraits, relics and machines use different atlases.
    const tint = sceneArt ? pilgrimIllumination(m.uv[2*i], m.uv[2*i+1], outside) : detail;
    for (let c = 0; c < 3; c++) colors[3*i+c] = m.light[i] * tint[c];
  }
  g.setAttribute("color", new T.BufferAttribute(colors, 3));
  g.setIndex(m.indices);
  return g;
}

export function pilgrimJson(source) {
  const bytes =
    typeof source === "string"
      ? Uint8Array.from(atob(source), (c) => c.charCodeAt(0))
      : new Uint8Array(source);
  // A host may serve the compressed file with Content-Encoding set, in which
  // case fetch has already expanded it.
  const json =
    bytes[0] === 0x1f && bytes[1] === 0x8b ? gunzipSync(bytes) : bytes;
  return JSON.parse(new TextDecoder().decode(json));
}

export class PilgrimScene {
  constructor(data, loadPackedAsset) {
    this.data = data;
    this.loadPackedAsset = loadPackedAsset;
    this.targets = [];
    this.plates = [];
    this.art = null;
  }
  texture(path) {
    return new T.TextureLoader().loadAsync(
      this.data.streamed ? path : "data:image/png;base64," + path,
    );
  }
  async resource(path) {
    if (this.data.streamed) {
      const response = await fetch(path);
      if (!response.ok) throw Error("Cannot load " + path);
      return /\.gz(?:[?#]|$)/i.test(path)
        ? pilgrimJson(await response.arrayBuffer())
        : response.json();
    }
    return pilgrimJson(path);
  }
  async resident(journey) {
    const id = journey.room.kind === "entry" ? journey.volume.id : null,
      path = this.data.pilgrimCast?.[id];
    if (this.keeper && this.keeper.name !== id) {
      this.group.remove(this.keeper);
      this.keeper.geometry.dispose();
      this.keeper.material.map.dispose();
      this.keeper.material.dispose();
      this.keeper = null;
    }
    if (!path || !this.data.pilgrimCastPaint || this.keeper) return;
    const [m, map] = await Promise.all([
      this.resource(path),
      this.texture(this.data.pilgrimCastPaint),
    ]);
    map.colorSpace = T.SRGBColorSpace;
    map.anisotropy = 2;
    this.keeper = new T.Mesh(
      paintedGeometry(m),
      new T.MeshBasicMaterial({
        map,
        vertexColors: true,
        side: T.DoubleSide,
        toneMapped: false,
      }),
    );
    this.keeper.name = id;
    this.group.add(this.keeper);
  }
  async load(art) {
    const path = this.data.pilgrimRooms[art];
    if (!path) throw Error("Missing pilgrimage chamber " + art);
    const map = this.material?.map || this.texture(this.data.pilgrimPaint);
    const mesh = this.resource(path);
    const [m, paint, packed] = await Promise.all([
      mesh, map, this.loadPackedAsset(this.data.pilgrimCollision[art]),
    ]);
    if (!this.material) {
      paint.colorSpace = T.SRGBColorSpace;
      paint.anisotropy = 2;
      this.material = new T.MeshBasicMaterial({
        map: paint,
        vertexColors: true,
        side: T.DoubleSide,
        toneMapped: false,
      });
    }
    const body = new T.Mesh(paintedGeometry(m, art), this.material);
    this.keeper = null;
    this.relicFrame =
      this.fixture =
      this.board =
      this.print =
      this.panel =
        null;
    this.group = new T.Group();
    this.group.add(body);
    this.art = art;
    this.tree = new PilgrimCollision(packed, m.collision);
  }
  clear() {
    this.keeper = null;
    this.material = null;
    this.plates = [];
    this.hitTargets = [];
    this.targets = [];
    this.relicFrame = null;
    this.fixture = null;
    this.print = null;
    this.panel = null;
    this.board = null;
    this.group = null;
    this.tree = null;
    this.art = null;
  }
  signs(journey) {
    if (this.board) {
      this.group.remove(this.board);
      this.board.material.map.dispose();
      this.board.material.dispose();
      this.board.geometry.dispose();
      this.board = null;
    }
    const targets = (this.targets = []),
      field = journey.room.kind === "field" ? journey.field : null,
      vault = journey.room.kind === "vault";
    for (let i = 0; i < 4; i++) {
      const d = journey.door(i);
      if (d) {
        const p = field
          ? new T.Vector3(
              ...(journey.room.links[i] === (journey.room.southLink || 0) ? field.south : field.north),
            )
          : new T.Vector3(...(vault ? journey.room.doors[i] : gates[i]));
        if (field || vault) p.y += 1.3;
        targets.push({ ...d, type: "door", p });
      }
    }
    if (field)
      field.sites.forEach((s, index) =>
        targets.push({
          type: "site",
          index,
          label: s.name,
          p: new T.Vector3(...s.point),
        }),
      );
    for (const s of journey.stations())
      targets.push({
        ...s,
        type: "station",
        p: new T.Vector3(...(vault ? journey.room.station : desks[s.index])),
      });
    if (journey.room.kind === "trial" && journey.trialRound()) {
      this.plates = Array.from({ length: 9 }, (_, i) => ({
        type: "plate",
        index: i,
        p: new T.Vector3(((i % 3) - 1) * 2.6, 0.09, Math.floor(i / 3) * 2.6),
        label: "Tile " + (i + 1),
      }));
    } else this.plates = [];
    this.hitTargets = targets.concat(this.plates);
    if (journey.room.kind === "altar") {
      const pickup = targets.find((t) => t.type === "station");
      this.hitTargets.push({ ...pickup, p: relicLabel });
    }
    if (!targets.length) return;
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = targets.length > 8 ? 1024 : 512;
    const c = canvas.getContext("2d"),
      pieces = [];
    for (const [i, t] of targets.filter((t) => journey.room.road || t.type !== "site").entries()) {
      const x = (i % 2) * 256,
        y = (i >> 1) * 128;
      c.fillStyle = "#31291f";
      c.fillRect(x, y, 256, 128);
      c.fillStyle = t.locked
        ? "#603e32"
        : t.type === "door"
          ? "#334b42"
          : "#39485b";
      c.fillRect(x + 5, y + 5, 246, 118);
      c.strokeStyle = "#b3945b";
      c.lineWidth = 2;
      c.strokeRect(x + 10, y + 10, 236, 108);
      c.textAlign = "center";
      c.textBaseline = "middle";
      c.fillStyle = "#e5c585";
      c.font = "bold 14px serif";
      c.fillText(
        t.type === "door"
          ? t.label.split(" · ")[0].toUpperCase() +
              (t.locked ? "  ·  SEALED" : "")
          : field
            ? journey.room.road ? field.sites[t.index].record ? "WAYSIDE REGISTER" : "WORKSHOP  ·  " + journey.progress.job + "/" + field.jobs.length : "SURVEY MARK"
            : vault
              ? "VAULT REGISTER"
              : journey.room.kind === "altar"
                ? "RELIC " + String(journey.progress.dungeon + 1).padStart(2, "0")
                : ["I", "II", "III"][t.index],
        x + 128,
        y + 28,
      );
      c.fillStyle = "#fff0cc";
      const title =
        t.type === "door" ? t.label.split(" · ").slice(1).join(" · ") : t.label;
      let lines;
      for (let px = 25; px >= 11; px--) {
        c.font = "bold " + px + "px Georgia,serif";
        lines = wrap(c, title, 222);
        if (lines.length <= 3) break;
      }
      lines.forEach((s, n) =>
        c.fillText(s, x + 128, y + 72 + (n - (lines.length - 1) / 2) * 20, 226),
      );
      const door = t.type === "door",
        pos = !door && journey.room.kind === "altar" ? relicLabel : t.p;
      const g = new T.PlaneGeometry(door ? 2.45 : 1.7, door ? 1.05 : 0.68),
        uv = g.attributes.uv;
      for (let j = 0; j < uv.count; j++)
        uv.setXY(
          j,
          (x + 2 + 252 * uv.getX(j)) / 512,
          1 - (y + 126 - 124 * uv.getY(j)) / canvas.height,
        );
      if (vault && !door && journey.room.stationFeet) {
        const foot = journey.room.stationFeet;
        g.rotateY(Math.atan2(foot[0] - pos.x, foot[2] - pos.z));
      } else if (door || field || vault) g.rotateY(Math.atan2(-pos.x, -pos.z));
      else g.rotateX(-0.17);
      g.translate(
        pos.x + (journey.room.kind === "entry" && !door ? 0.54 : 0),
        pos.y + (door ? 0.54 : 0.31),
        pos.z + (door || field || vault ? 0 : 0.2),
      );
      pieces.push(g);
    }
    const texture = new T.CanvasTexture(canvas);
    texture.colorSpace = T.SRGBColorSpace;
    const geometry = mergeGeometries(pieces);
    pieces.forEach((g) => g.dispose());
    this.board = new T.Mesh(
      geometry,
      new T.MeshBasicMaterial({
        map: texture,
        side: T.DoubleSide,
        toneMapped: false,
      }),
    );
    this.group.add(this.board);
  }
  async furniture(journey) {
    const work = ["machine", "workshop"].includes(journey.room.kind);
    const altar = journey.room.kind === "altar";
    const key = altar
      ? journey.volume.id
      : work
        ? journey.mechanism().model
        : null;
    if (this.fixture && this.fixture.name !== key) {
      this.group.remove(this.fixture);
      this.fixture.geometry.dispose();
      this.fixture = null;
    }
    if (!key || this.fixture) return;
    const m = altar
      ? await this.resource(
          this.data.pilgrimRelicModels[journey.progress.dungeon],
        )
      : this.data.pilgrimFixtures[key];
    this.fixture = new T.Mesh(
      paintedGeometry(m),
      this.group.children[0].material,
    );
    this.fixture.name = key;
    if (altar) this.fixture.position.copy(relicBase);
    this.group.add(this.fixture);
  }
  async prints(journey) {
    const trial = journey.room.kind === "trial",
      relic = ["entry", "altar"].includes(journey.room.kind),
      evidence = journey.room.kind === "clue";
    const path = trial
      ? this.data.pilgrimBoard
      : relic
        ? this.data.pilgrimRelics
        : evidence
          ? this.data.pilgrimEvidence?.[journey.volume.region]
          : null;
    if (this.print && this.print.userData.path !== path) {
      this.group.remove(this.print);
      this.print.material.map.dispose();
      this.print.material.dispose();
      this.print.geometry.dispose();
      this.print = null;
    }
    if (this.relicFrame && !relic && !evidence) {
      this.group.remove(this.relicFrame);
      this.relicFrame.geometry.dispose();
      this.relicFrame.material.map.dispose();
      this.relicFrame.material.dispose();
      this.relicFrame = null;
    }
    if (!path) return;
    if ((relic || evidence) && !this.relicFrame) {
      const c = document.createElement("canvas");
      c.width = c.height = 128;
      const ink = c.getContext("2d");
      ink.fillStyle = "#514532";
      ink.fillRect(0, 0, 128, 128);
      for (let y = 0; y < 128; y += 3) {
        ink.fillStyle = y % 2 ? "#5e4e37" : "#65513a";
        ink.fillRect(0, y, 128, 1);
      }
      ink.fillStyle = "#35433c";
      ink.fillRect(8, 9, 112, 110);
      ink.strokeStyle = "#d3ac66";
      ink.strokeRect(6.5, 7.5, 115, 113);
      const map = new T.CanvasTexture(c);
      map.colorSpace = T.SRGBColorSpace;
      this.relicFrame = new T.Mesh(
        new T.BoxGeometry(1.92, 1.92, 0.13),
        new T.MeshBasicMaterial({ map, toneMapped: false }),
      );
      this.relicFrame.position.set(0, 1.81, -4.18);
      this.group.add(this.relicFrame);
    }
    if (!this.print) {
      const texture = await new T.TextureLoader().loadAsync(
        this.data.streamed ? path : "data:image/png;base64," + path,
      );
      texture.colorSpace = T.SRGBColorSpace;
      texture.anisotropy = 2;
      const pieces = [];
      if (trial) {
        for (let i = 0; i < 9; i++) {
          const g = new T.PlaneGeometry(2.36, 2.36);
          g.rotateX(-Math.PI / 2);
          g.translate(((i % 3) - 1) * 2.6, 0.09, Math.floor(i / 3) * 2.6);
          pieces.push(g);
        }
      } else {
        const g = new T.PlaneGeometry(1.56, 1.56);
        g.translate(0, 1.83, -4.105);
        pieces.push(g);
      }
      const g = mergeGeometries(pieces);
      pieces.forEach((p) => p.dispose());
      this.print = new T.Mesh(
        g,
        new T.MeshBasicMaterial({
          map: texture,
          toneMapped: false,
          transparent: true,
          alphaTest: 0.03,
        }),
      );
      this.print.userData.path = path;
      this.print.userData.baseUV = g.attributes.uv.clone();
      this.group.add(this.print);
    }
    if (this.relicFrame) {
      const rise = evidence ? 1.3 : 0;
      this.relicFrame.position.set(
        relic ? 3 : 0, 1.81 + rise, relic ? -3.18 : -4.18,
      );
      this.print.position.set(relic ? 3 : 0, rise, relic ? 1 : 0);
    }
    this.updatePrint(journey);
  }
  updatePrint(journey) {
    if (!this.print) return;
    const trial = journey.room.kind === "trial",
      cols = trial ? 4 : 8,
      rows = journey.room.kind === "clue" ? 6 : 4;
    const tiles = journey.trialFrame()?.tiles || "FFFFFFFFF";
    const base = this.print.userData.baseUV,
      uv = this.print.geometry.attributes.uv;
    for (let j = 0; j < uv.count; j++) {
      const cell = trial
        ? parseInt(tiles[j >> 2], 16)
        : journey.room.kind === "clue"
          ? journey.room.wing * 8 + (journey.progress.dungeon % 8)
          : journey.progress.dungeon;
      uv.setXY(
        j,
        ((cell % cols) + 0.007 + 0.986 * base.getX(j)) / cols,
        1 - (Math.floor(cell / cols) + 0.993 - 0.986 * base.getY(j)) / rows,
      );
    }
    uv.needsUpdate = true;
  }
  notice(journey) {
    const r = journey.room,
      work = r.kind === "workshop" || r.kind === "machine",
      proof = r.kind === "proof",
      trial = r.kind === "trial";
    if (!work && !proof && !trial) {
      if (this.panel) {
        this.group.remove(this.panel);
        this.panel.geometry.dispose();
        this.panel.material.map.dispose();
        this.panel.material.dispose();
        this.panel = null;
      }
      return;
    }
    if (!this.panel) {
      const canvas = document.createElement("canvas");
      canvas.width = 512;
      canvas.height = 256;
      const m = new T.MeshBasicMaterial({
        map: new T.CanvasTexture(canvas),
        toneMapped: false,
      });
      m.map.colorSpace = T.SRGBColorSpace;
      this.panel = new T.Mesh(new T.PlaneGeometry(4.25, 2.12), m);
      this.panel.position.set(0, 2.74, -6.15);
      this.group.add(this.panel);
    }
    const tex = this.panel.material.map,
      c = tex.image.getContext("2d");
    const title = work
      ? journey.wing.name
      : proof
        ? "The hearing"
        : journey.trialRound()?.name || "Seal earned";
    const rule = work
      ? journey.mechanism().rule
      : proof
        ? journey.wing.question
        : journey.trialRound()?.rule ||
          "Carry the completed seal to the altar.";
    const key = [title, rule, work ? journey.page() : ""].join("\n");
    if (this.panel.userData.text === key) return;
    this.panel.userData.text = key;
    c.fillStyle = "#463123";
    c.fillRect(0, 0, 512, 256);
    c.fillStyle = "#233c36";
    c.fillRect(8, 8, 496, 240);
    c.strokeStyle = "#d4ad6a";
    c.strokeRect(13, 13, 486, 230);
    c.fillStyle = "#ead09c";
    c.textAlign = "center";
    c.font = "bold 27px Georgia";
    c.fillText(title, 256, 42, 459);
    c.textAlign = "left";
    let lines;
    for (let px = 21; px >= 13; px--) {
      c.font = px + "px Georgia";
      lines = wrap(c, rule, 456);
      if (lines.length <= 5) break;
    }
    c.fillStyle = "#faf3cf";
    lines.forEach((l, n) => c.fillText(l, 29, 78 + n * 23, 459));
    if (work) {
      c.font = "bold 17px Georgia";
      c.fillStyle = "#dfc585";
      wrap(c, journey.page(), 456)
        .slice(0, 2)
        .forEach((l, i) => c.fillText(l, 29, 210 + 19 * i));
    }
    tex.needsUpdate = true;
  }
  target(eye, facing) {
    let best = null,
      score = -Infinity;
    for (const t of this.hitTargets) {
      vector.copy(t.p).sub(eye);
      vector.y += t.type === "door" ? 0.4 : t.type === "station" ? 0.29 : 0;
      const dist = vector.length();
      if (dist > 3.75 || dist < 0.03) continue;
      vector.multiplyScalar(1 / dist);
      const dot = vector.dot(facing);
      const weight = dot - dist * 0.025;
      if (dot < 0.71 || weight <= score) continue;
      ray.set(eye, vector);
      if (this.tree.rayBlocked(ray, Math.max(0, dist - 0.48))) continue;
      best = t;
      score = weight;
    }
    return best;
  }
}

// Plot the authored cardinal passages by walking their graph. Marker numbers are
// shared with the facing-page route directory, including branches outside the viewport.
function fieldMap(canvas, f, p, player) {
  const c = canvas.getContext("2d"),
    w = canvas.width,
    h = canvas.height;
  const margin = 48,
    scale = (h - 2 * margin) / f.span,
    cx = w * 0.36,
    cy = h * 0.51;
  const point = (v) => [cx + v[0] * scale, cy + v[2] * scale];
  c.fillStyle = "#d4bd8e";
  c.fillRect(0, 0, w, h);
  c.strokeStyle = "#735b3b";
  c.lineWidth = 2;
  c.strokeRect(9, 9, w - 18, h - 18);
  c.fillStyle = "#392e24";
  c.textAlign = "left";
  c.textBaseline = "alphabetic";
  c.font = "bold 24px Georgia";
  c.fillText(f.title, 26, 40, w - 84);
  c.font = "bold 16px Georgia";
  c.fillText("N ↑", w - 63, 40);
  c.strokeStyle = "#b59b70";
  c.lineWidth = 1;
  for (let v = -f.span / 2; v <= f.span / 2; v += f.span / 6) {
    c.beginPath();
    c.moveTo(cx + v * scale, cy - (h - 2 * margin) / 2);
    c.lineTo(cx + v * scale, cy + (h - 2 * margin) / 2);
    c.stroke();
    c.beginPath();
    c.moveTo(cx - (h - 2 * margin) / 2, cy + v * scale);
    c.lineTo(cx + (h - 2 * margin) / 2, cy + v * scale);
    c.stroke();
  }
  for (const [label, v] of [
    ["North threshold", f.north],
    ["South threshold", f.south],
  ]) {
    const [x, y] = point(v);
    c.fillStyle = "#4b4231";
    c.fillRect(x - 5, y - 5, 10, 10);
    c.font = "14px Georgia";
    c.fillText(label, x + 8, y + 3);
  }
  f.sites.forEach((site, i) => {
    const [x, y] = point(site.point),
      marked = (f.route || []).slice(0, p.surveyStep).includes(i);
    if (site.record) {
      c.fillStyle = p.waysides & (1 << (4 * Math.floor(p.dungeon / 8) + i - 6)) ? "#426659" : "#845e36";
      c.fillRect(x - 4, y - 6, 9, 12);
      return;
    }
    c.fillStyle = marked ? "#577058" : "#5c4f3b";
    c.beginPath();
    c.arc(x, y, 10, 0, Math.PI * 2);
    c.fill();
    c.font = "bold 14px sans-serif";
    c.textAlign = "center";
    c.fillStyle = "#fff0ce";
    c.fillText(String(i + 1), x, y + 4);
    c.textAlign = "left";
    c.font = "bold 16px Georgia";
    c.fillStyle = "#362d22";
    let j = 0;
    for (const l of wrap(c, i + 1 + ". " + site.name, 174))
      c.fillText(l, w * 0.71, 119 + i * 52 + 17 * j++);
  });
  const [px, py] = point([player.x, player.y, player.z]);
  c.fillStyle = "#a54933";
  c.beginPath();
  c.arc(px, py, 6, 0, Math.PI * 2);
  c.fill();
  c.font = "bold 15px Georgia";
  c.fillText(
    "● Your position   ·   " +
      (f.jobs ? p.job + "/" + f.jobs.length + " commissions" : p.surveyStep + "/" + f.route.length + " surveyed"),
    24,
    h - 22,
  );
}
export function drawPilgrimMap(canvas, journey, player) {
  if (journey.room.kind === "field") {
    fieldMap(canvas, journey.field, journey.progress, player);
    return;
  }
  const rooms = journey.volume.rooms,
    p = journey.progress,
    steps = [
      [0, -1],
      [1, 0],
      [0, 1],
      [-1, 0],
    ];
  const points = new Map([[0, [0, 0]]]),
    q = [0];
  for (let n = 0; n < q.length; n++) {
    const here = q[n],
      [x, y] = points.get(here);
    rooms[here].links.forEach((to, d) => {
      if (to < 0 || points.has(to)) return;
      points.set(to, [x + steps[d][0], y + steps[d][1]]);
      q.push(to);
    });
  }
  const discovered = new Set(p.visited),
    near = new Set(discovered);
  for (const i of discovered)
    for (const n of rooms[i].links) if (n >= 0) near.add(n);
  const vault = journey.room.kind === "vault";
  for (const i of points.keys()) {
    if (
      vault
        ? !["trial", "vault", "altar"].includes(rooms[i].kind)
        : !near.has(i)
    )
      points.delete(i);
  }
  const xy = [...points.values()],
    xs = xy.map((a) => a[0]),
    ys = xy.map((a) => a[1]);
  const xmin = Math.min(...xs),
    xmax = Math.max(...xs),
    ymin = Math.min(...ys),
    ymax = Math.max(...ys);
  const c = canvas.getContext("2d"),
    w = canvas.width,
    h = canvas.height;
  const k = Math.min(
    63,
    (w - 100) / (xmax - xmin || 1),
    (h - 145) / (ymax - ymin || 1),
  );
  const position = (i) => {
    const [x, y] = points.get(i);
    return [
      (x - (xmin + xmax) / 2) * k + w / 2,
      (y - (ymin + ymax) / 2) * k + h / 2 + 8,
    ];
  };
  c.fillStyle = "#d3bb86";
  c.fillRect(0, 0, w, h);
  c.strokeStyle = "#674f36";
  c.lineWidth = 3;
  c.strokeRect(10, 10, w - 20, h - 20);
  c.textAlign = "left";
  c.fillStyle = "#392f28";
  c.font = "bold 24px Georgia";
  c.fillText(
    vault ? journey.volume.vault.name : journey.volume.title,
    27,
    45,
    w - 95,
  );
  c.textAlign = "right";
  c.font = "bold 17px Georgia";
  c.fillText("N ↑", w - 28, 42);
  for (const [i] of points) {
    const [x, y] = position(i);
    rooms[i].links.forEach((to, d) => {
      if (to <= i || !points.has(to)) return;
      const [a, b] = position(to);
      const sealed = journey.door(d, i)?.locked;
      c.strokeStyle = sealed ? "#ae6044" : "#766146";
      c.setLineDash(
        sealed || !discovered.has(i) || !discovered.has(to) ? [4, 3] : [],
      );
      c.beginPath();
      c.moveTo(x, y);
      c.lineTo(a, b);
      c.stroke();
    });
  }
  c.setLineDash([]);
  c.textAlign = "center";
  c.textBaseline = "middle";
  const radius = Math.min(14, k * 0.32);
  for (const [i] of points) {
    const [x, y] = position(i);
    c.beginPath();
    c.arc(x, y, radius, 0, Math.PI * 2);
    c.fillStyle =
      i === p.room
        ? "#943e2b"
        : !discovered.has(i)
          ? "#947e58"
          : rooms[i].kind === "altar"
            ? "#34474f"
            : "#53705d";
    c.fill();
    c.fillStyle = "#fff3cf";
    c.font = "bold " + Math.round(radius * 1.27) + "px sans-serif";
    c.fillText(String(i + 1), x, y + 0.5);
  }
  c.fillStyle = "#3c3025";
  c.font = "bold 18px Georgia";
  c.fillText(
    p.room +
      1 +
      " · " +
      journey.room.name +
      "    |    " +
      (vault ? journey.page().split(" · ").at(-1) : journey.count + " seals"),
    w / 2,
    h - 34,
    w - 68,
  );
}
