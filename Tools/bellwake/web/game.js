import { applyMarketLamplight, bakeMarketLamplight, fitGroundBrush, preparePaint, updatePaintClock } from "./paint.js";
import {ValleyLight, marketLife} from "./market.js";
import {Grove} from "./grove.js";
import {ForestCall,callAngle} from "./forest_call.js";
import * as T from "three";
import { PalmInstruments } from "./instruments.js";
import { Underworks } from "./underworks.js";
import { Passage } from "./passage.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { HeadsetFrameReport } from "./frame_report.js";
import { PilotFlight } from "./pilots.js";
import { PilgrimJourney } from "./pilgrim_journey.js";
import { earnedRelics, relicLeaves, actLetter } from "./relic_album.js";
import { PilgrimScene, pilgrimJson, pilgrimSpawn, drawPilgrimMap } from "./pilgrim_scene.js";
import { HouseVisits, houseSpawn } from "./houses.js";
import { TrackedRunner } from "./vr.js";
import { ShelterAudio } from "./shelter_audio.js";
import { GloamReader } from "./gloam_watch.js";
import { BarkCase } from "./bark_case.js";
import { Bellrunner } from "./bellrunner.js";
import { loadCollision, separateBody } from "./collision.js";
import { gunzipSync } from "three/examples/jsm/libs/fflate.module.js";
import { Capsule } from "three/examples/jsm/math/Capsule.js";

const data = window.BELLWAKE,
  $ = (id) => document.getElementById(id);
if (data.pilgrimArchive) {
  Object.assign(data, pilgrimJson(data.pilgrimArchive));
  delete data.pilgrimArchive;
}
const frameReport = new URLSearchParams(location.search).has("timings") ? new HeadsetFrameReport() : null;
const graph = data.story,
  store = "wizzard.bellwake.desktop.v1";
let savedPassage, savedWorks, savedPilgrimage, lastCheckpoint, lastDistrict, roadPosition, returnGate;
let walking=false, outing=false, visiting=null, nearDoor="", visitExit, roadGoal, roadDoors=[], nextRoadSave=0;
const places=new Map([
  ...graph.rooms.map((key,i)=>[key,{title:graph.titles[i],theme:key}]),
  ...data.regions.map(r=>[r.key,{title:r.title,theme:r.key}]),
  ...data.works.rooms.map(r=>[r.key,r])
]);
let secondsByPlace = {};
let minutes=420, lightInterval=0, marketAnimation=null, waterwheel=null;
let number = 0,
  leaves = 0,
  gloamWatch = 0,
  gloamCoda = false,
  muted = false,
  ring = null,
  ringTime = 0,
  initialAngle = 0,
  gestureEnd = 0;
function decodeCheckpoint(text) {
  try {
    const value = JSON.parse(text);
    return value && Number.isInteger(value.number) && graph.states[value.number] ? value : null;
  } catch {
    return null;
  }
}
try {
  lastCheckpoint = localStorage.getItem(store);
  const value = decodeCheckpoint(lastCheckpoint) || decodeCheckpoint(localStorage.getItem(store + ".previous"));
  if (value) {
    number = value.number;
    leaves = value.leaves & 31;
    gloamWatch = Number.isInteger(value.gloamWatch) && value.gloamWatch > 0 ? value.gloamWatch & 7 : 0;
    gloamCoda = gloamWatch === 7 && value.gloamCoda === true;
    muted = !!value.muted;
    if(Number.isFinite(value.minutes)) minutes=((value.minutes%1440)+1440)%1440;
    savedPassage = value.passage;
    savedWorks = value.works;
    savedPilgrimage = value.pilgrimage;
    lastDistrict=places.has(value.lastDistrict) ? value.lastDistrict : null;
    outing=!!value.outing;
    visiting=places.has(value.visiting) ? value.visiting : null;
    if (Array.isArray(value.roadPosition) && value.roadPosition.length===3 && value.roadPosition.every(Number.isFinite)) roadPosition=value.roadPosition;
    for (const [key, t] of Object.entries(value.secondsByPlace || {}))
      if (Number.isFinite(t) && t >= 0) secondsByPlace[key] = t;
  }
} catch {}
const state = () => graph.states[number];
let passage = new Passage(data.regions, savedPassage, state().room, state().ending);
const openingWard = data.works.rooms.findIndex((r) => r.early);
const savedRoom = data.works.rooms[savedWorks?.chamber];
let works = new Underworks(
  data.works,
  savedWorks,
  savedRoom?.homeRoom ? (state().room===savedRoom.homeRoom && !state().ending) || (savedRoom.key==="RowanHollow" && state().room===0 && savedWorks?.returnTicket) : savedRoom?.prologue ? state().room === 0 :
    savedRoom?.middle ? state().room === 2 || (state().room === 0 && savedWorks?.returnTicket) : savedRoom?.early ? state().room === 1 && !state().ending : state().room === 3 && state().solved,
);
const pilgrim = new PilgrimJourney(data.pilgrimage, savedPilgrimage);
const roomRadius = () => {
  if (pilgrim.progress.active) {
    if (pilgrim.room.kind === "field") return pilgrim.field.span / 2;
    return (pilgrim.room.span || 22) / 2;
  }
  if (visiting) return places.get(visiting).halfSpan || 20;
  if (walking) return 84;
  return (works.active && works.room.halfSpan) || 20;
};
const locationKey = () =>
  works.active ? works.room.key : passage.active ? passage.region.key : graph.rooms[state().room];
if (!lastDistrict && (outing || visiting)) {
  lastDistrict = locationKey();
  outing = true;
}
const hasFloodBook = () =>
  !works.active && (state().room === 4 || state().ending !== 0) && !!works.signals.landed;
const locationName = () =>
  works.active ? works.room.title : passage.active ? passage.region.title : graph.titles[state().room];
const objective = () =>
  works.active ? works.objective() : passage.active ? passage.objective() :
    state().room===0 && !state().commissioned && works.progress.invited
      ? works.signals.paperCredit ? "Take the printed programme back to Tavi." : "Visit the blue playhouse door beside Tavi’s market stall."
      : state().objective;
function save(timerOnly = false) {
  try {
    const previous = localStorage.getItem(store);
    if (timerOnly && previous !== lastCheckpoint) return;
    const checkpoint = JSON.stringify({
      number,
      leaves,
      gloamWatch, gloamCoda,
      muted,
      pilgrimage: pilgrim.progress,
      passage: passage.progress,
      works: works.progress,
      secondsByPlace, minutes,
      lastDistrict, roadPosition, outing, visiting,
    });
    if (checkpoint !== previous) {
      // Commit progress first so a full browser store cannot spend its last bytes on the backup.
      localStorage.setItem(store, checkpoint);
      if (!timerOnly && decodeCheckpoint(previous)) {
        try { localStorage.setItem(store + ".previous", previous); } catch {}
      }
    }
    lastCheckpoint = checkpoint;
  } catch {}
}
function playTime() {
  const minutes = Math.floor(Object.values(secondsByPlace).reduce((s, t) => s + t, 0) / 60);
  return Math.floor(minutes / 60) + "h " + (minutes % 60) + "m";
}
window.addEventListener("pagehide", () => {
  shelterAudio.listen(false);
  if (started && !busy) save(true);
});
window.addEventListener("pageshow", () => shelterAudio.listen(roomAudible()));
document.addEventListener("visibilitychange", () => {
  shelterAudio.listen(roomAudible());
  if (document.hidden) marketAnimation?.silence();
  if (document.hidden && started && !busy) save(true);
});
function fail(error) {
  $("error").textContent = String(error);
  if (busy) {
    const retry = document.createElement("button");
    retry.textContent = "Reload last checkpoint";
    retry.onclick = () => location.reload();
    $("error").append(" ", retry);
  }
  $("error").hidden = false;
}
window.addEventListener("unhandledrejection", (e) => fail(e.reason));
const canvas = $("world"),
  renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(64, 1, 0.05, 115);
camera.rotation.order = "YXZ";
const hemi = new T.HemisphereLight(0xfff6db, 0x8f896f, 1.35),
  sun = new T.DirectionalLight(0xffedc5, 1.65);
sun.position.set(-9, 15, 8);
scene.add(hemi, sun);
const horizons = ["#d9caa8", "#aec3a1", "#b1c8bd", "#ccab90", "#9996b1"];
const sky = new T.Mesh(
  new T.SphereGeometry(96, 32, 16),
  new T.MeshBasicMaterial({ side: T.BackSide, depthWrite: false, fog: false }),
);
scene.add(sky);
const starTexture = new T.TextureLoader().load(data.streamed ? data.stars : "data:image/png;base64,"+data.stars);
starTexture.colorSpace=T.SRGBColorSpace;
const groundBrush = new T.TextureLoader().load(data.streamed ? data.groundBrush : "data:image/png;base64," + data.groundBrush);
groundBrush.wrapS = groundBrush.wrapT = T.RepeatWrapping;
groundBrush.anisotropy = 2;
const daylight=new ValleyLight(sky,hemi,sun,starTexture,data.outdoorSkies);
const modelFiles = new T.LoadingManager();
modelFiles.setURLModifier(url => {
  if (!url.startsWith("paint/")) return url;
  const name = url.slice(6, -4);
  if (!Object.hasOwn(data.paints, name)) throw Error("Unknown room painting " + name);
  return assetURL("paints", name, "image/png");
});
const loader = new GLTFLoader(modelFiles),
  look = new T.Vector3(),
  forward = new T.Vector3(),
  side = new T.Vector3(),
  step = new T.Vector3();
const capsule = new Capsule(new T.Vector3(), new T.Vector3(), 0.26);
const effects = new Map();
const shelterAudio = new ShelterAudio(key => assetURL("sounds", key, "audio/ogg"));
function roomAudible() {
  const session = renderer.xr.getSession();
  return !muted && !document.hidden && (!session || session.visibilityState === "visible");
}
function scoreVolume() {
  return shelterAudio.clip ? .15 : .35;
}
const instruments = new PalmInstruments();
let music = null,
  musicTheme = "",
  musicGeneration = 0;
const themeKey = () => (works.active ? works.room.theme : state().ending ? "Morning" : locationKey());
const pilgrimScore = {
  coast: ["PilgrimTide", "NightTide"],
  wood: ["PilgrimAlder", "NightAlder"],
  glass: ["PilgrimGlass", "NightEmber"],
  snow: ["PilgrimStars", "NightSnow"],
};
const musicKey = () =>
  pilgrim.progress.active
    ? pilgrimScore[pilgrim.volume.region]?.[pilgrim.room.road ? 1 : 0] || "StillBelfry"
    : visiting
      ? places.get(visiting).score || places.get(visiting).theme
      : walking ? "Bellmarket" : (works.active && works.room.score) || themeKey();
function assetURL(kind, name, mime) {
  return data.streamed
    ? data[kind][name]
    : "data:" + mime + ";base64," + data[kind][name];
}

function dropMusic() {
  if (!music) return;
  music.pause();
  music.removeAttribute("src");
  music.load();
  music = null;
  musicTheme = "";
}
function playMusic() {
  if (music && musicTheme === musicKey()) return;
  dropMusic();
  musicTheme = musicKey();
  musicGeneration++;
  music = new Audio(assetURL("sounds", musicTheme, "audio/ogg"));
  music.loop = true;
  music.volume = scoreVolume();
  music.muted = muted;
  music.play().catch(() => {});
}
const recentTones = [];
const rehearsal = [];
function cancelRehearsal() {
  for (const timer of rehearsal) clearTimeout(timer);
  rehearsal.length = 0;
}
function soundStation(station, scene) {
  let { tune, swing } = station;
  if (scene>=0 && works.signals.paperAct>scene) {
    tune=data.works.theatreCadences[scene];
    swing="PuppetArm"+works.signals.paperActor;
  }
  if (tune) {
    Array.from(tune, Number).forEach((pitch, i) => {
      if (i === 0) tone(pitch);
      else rehearsal.push(setTimeout(() => tone(pitch), i * 400));
    });
  } else if (nodes.SourceRoot && nodes["Hit_"+station.id.slice(2)]) {
    tone(station.note,["BeechHigh","BeechMiddle","BeechLow"][station.note]);
  } else tone(station.note);
  if (swing) {
    if (ring) ring.rotation.z = initialAngle;
    ring = nodes[swing];
    initialAngle = ring.rotation.z;
    ringTime = performance.now();
  }
}
const keeperCues = ["KeeperCue0", "KeeperCue1", "KeeperCue2"];
let keeperPitch = -1, keeperFlash = 0;
function tone(i, voice) {
  if (nodes.KeeperMask && i < 3) {
    keeperPitch = i;
    keeperFlash = performance.now() + 330;
  }
  if (__TEST__) {
    recentTones.push(i);
    if (recentTones.length > 12) recentTones.shift();
  }
  const key = voice || ["Leaf", "Ember", "Tide", "Toll"][i];
  playEffect(key, .5);
}
function playEffect(key, volume) {
  if (!effects.has(key)) effects.set(key, new Audio(assetURL("sounds", key, "audio/ogg")));
  const a = effects.get(key);
  a.currentTime = 0;
  a.volume = volume;
  a.muted = muted;
  a.play().catch(() => {});
}
let group = null,
  nodes = {},
  markers = [],
  tree,
  onFloor = true,
  vy = 0,
  yaw = 0,
  pitch = 0,
  started = false,
  busy = true,
  book = false,
  guide = null,
  surveyImage = null,
  roadPage = 0,
  journalPage = 0,
  album = null,
  albumPage = 0,
  illustratedPages = [],
  journalText = [],
  focus = "",
  timer = 0,
  speechEnd = 0,
  restartEnd = 0;
const keys = new Set(),
  ray = new T.Raycaster();
async function loadPackedAsset(source) {
  let payload;
  if (data.streamed) {
    const response = await fetch(source);
    if (!response.ok) throw Error("Could not load " + source + " (" + response.status + ")");
    payload = await response.arrayBuffer();
  } else payload = bytes(source);
  const header = new Uint8Array(payload, 0, 2);
  // Hosts that advertise Content-Encoding: gzip already deliver decoded bytes to fetch.
  if (header[0] !== 31 || header[1] !== 139) return payload;
  if (typeof DecompressionStream === "undefined") return gunzipSync(new Uint8Array(payload)).buffer;
  const stream = new Blob([payload]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}
async function loadModel(key) {
  return (await loader.parseAsync(await loadPackedAsset(data.models[key]), "")).scene;
}
// The avatar and the controller meshes are resident together and share one painted atlas.
let runnerCloth;
async function loadTrackedLimb(key) {
  const limb = await loadModel(key);
  limb.traverse(part => {
    if (!part.isMesh) return;
    const paint = part.material;
    if (paint.name === "BellrunnerCloth" && runnerCloth && runnerCloth !== paint) {
      part.material = runnerCloth;
      paint.map?.dispose();
      paint.dispose();
    } else {
      preparePaint(paint, paint.name);
      if (paint.name === "BellrunnerCloth") runnerCloth = paint;
    }
  });
  return limb;
}
// Five printable characters carry four bytes. Decode only the active room's blobs.
const base85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;:=>?@^_" + String.fromCharCode(96) + "{|}~";
const base85Digits = new Uint8Array(128);
for (let i = 0; i < 85; i++) base85Digits[base85.charCodeAt(i)] = i;
function bytes(encoded) {
  if (encoded.startsWith("~85:")) {
    const raw = new Uint8Array(Math.floor((encoded.length - 4) * 4 / 5));
    for (let i = 4, out = 0; i < encoded.length; i += 5, out += 4) {
      let n = 0;
      for (let j = 0; j < 5; j++)
        n = n * 85 + (i + j < encoded.length ? base85Digits[encoded.charCodeAt(i+j)] : 84);
      for (let j = 0; j < 4 && out + j < raw.length; j++)
        raw[out + j] = n >>> ((3 - j) * 8);
    }
    return raw.buffer;
  }
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(encoded).buffer;
  let b = atob(encoded),
    array = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) array[i] = b.charCodeAt(i);
  return array.buffer;
}
const runner = new Bellrunner(scene, loadTrackedLimb, gloamWatch === 7);
const runnerView = $("runner-view");
let turningRunner = null;
async function showRunner() {
  if (vr.session || runnerView.open) return;
  runnerView.showModal();
  $("runner-status").textContent = runner.body ? "" : "Opening…";
  try {
    await runner.ready();
    $("runner-status").textContent = "";
  } catch {
    $("runner-status").textContent = "The bellrunner could not load. Go back and try again.";
  }
}
$("runner-title").onclick = $("runner-book").onclick = showRunner;
$("runner-left").onclick = () => runner.turn(-Math.PI / 6);
$("runner-right").onclick = () => runner.turn(Math.PI / 6);
$("runner-close").onclick = () => runnerView.close();
runnerView.onclose = () => { turningRunner = null; };
runnerView.onpointerdown = event => {
  if (event.target.closest("button") || !event.isPrimary) return;
  turningRunner = event.clientX;
  runnerView.setPointerCapture(event.pointerId);
};
runnerView.onpointermove = event => {
  if (turningRunner === null || !event.isPrimary) return;
  runner.turn((event.clientX - turningRunner) * .012);
  turningRunner = event.clientX;
};
runnerView.onlostpointercapture = () => { turningRunner = null; };

const houses = new HouseVisits(data,scene,() => daylight.yardNight);
const pilgrimSet = new PilgrimScene(data, loadPackedAsset);
let pilgrimReplies = [],
  pilgrimReplyTitle = "",
  pilgrimFocus = "";
const activePlace = () =>
  pilgrim.progress.active
    ? pilgrim.volume.id
    : visiting || (walking ? "Highroad" : locationKey());

// TrackedRunner's field card uses four comfortable 830px lines of 32px type.
const pilgrimMeasure = document.createElement("canvas").getContext("2d");
function smallPages(text) {
  const pages = [],
    lines = [];
  let line = "";
  pilgrimMeasure.font = "32px Georgia, serif";
  for (const word of text.split(/\s+/)) {
    const next = line ? line + " " + word : word;
    if (line && pilgrimMeasure.measureText(next).width > 818) {
      lines.push(line);
      line = word;
      if (lines.length === 4) {
        pages.push(lines.join(" "));
        lines.length = 0;
      }
    } else line = next;
  }
  if (line) lines.push(line);
  if (lines.length) pages.push(lines.join(" "));
  return pages;
}
function pilgrimSpeak(title, text) {
  pilgrimReplies = vr.session ? smallPages(text) : [text];
  pilgrimReplyTitle = title;
  speak(title, pilgrimReplies.shift());
}
function advancePilgrimSpeech() {
  if (pilgrimReplies.length) speak(pilgrimReplyTitle, pilgrimReplies.shift());
  else endDialogue();
}
function pilgrimTarget() {
  return pilgrimSet.target(
    vr.session ? vr.head : camera.position,
    vr.session ? vr.direction : camera.getWorldDirection(forward),
  );
}
async function enterPilgrimChamber(from = null) {
  busy = true;
  keys.clear();
  $("veil").style.opacity = 1;
  const r = pilgrim.room;
  await loadingFrame();
  if (pilgrimSet.art !== r.art) {
    await pilgrimSet.load(r.art);
    if (group) {
      dispose(group, pilgrimSet.material);
      tree.clear();
    }
    group = pilgrimSet.group;
    tree = pilgrimSet.tree;
    scene.add(group);
    renderer.renderLists.dispose();
  }
  pilgrimSet.signs(pilgrim);
  await Promise.all([
    pilgrimSet.prints(pilgrim),
    pilgrimSet.resident(pilgrim),
    pilgrimSet.furniture(pilgrim),
  ]);
  pilgrimSet.notice(pilgrim);
  pilgrimFocus = "";
  nodes = { Spawn: { position: pilgrimSpawn(from, pilgrim, tree) } };
  const outdoors = r.kind === "field";
  const skyColor = {
    coast: 0x28394b,
    wood: 0x253347,
    glass: 0x362f49,
    snow: 0x2a354e,
  }[pilgrim.volume.region];
  const extent = outdoors
    ? pilgrim.field.span
    : r.kind === "vault"
      ? r.span
      : 30;
  camera.far = Math.max(115, extent * 3);
  camera.updateProjectionMatrix();
  sky.visible = !!r.road;
  scene.background = outdoors ? new T.Color(skyColor) : null;
  scene.fog = outdoors
    ? new T.Fog(skyColor, extent * 0.95, extent * 3.25)
    : null;
  daylight.release();
  sky.material.map?.dispose();
  sky.material.map = null;
  if (r.road) {
    const theme = { coast: "Saltwake", wood: "RootChoir", glass: "SaffronKilns", snow: "RimePost" }[pilgrim.volume.region];
    const panorama = await new T.TextureLoader().loadAsync(assetURL("skies", theme, "image/jpeg"));
    panorama.colorSpace = T.SRGBColorSpace;
    sky.material.map = panorama;
    sky.scale.setScalar(camera.far / 115);
    scene.fog.near = extent * .45;
    scene.fog.far = extent * 1.6;
    daylight.bind(theme, scene.fog, [], minutes);
  }
  sky.material.needsUpdate = true;
  resetFeet();
  if (outdoors || r.kind === "vault") {
    const pos = nodes.Spawn.position;
    yaw = Math.atan2(pos.x, pos.z);
    updateCamera();
  } else if (from !== null) {
    yaw = [Math.PI, Math.PI / 2, 0, -Math.PI / 2][from];
    updateCamera();
  }
  $("location").textContent = r.name;
  $("chapter").textContent =
    pilgrim.volume.title +
    " · " +
    (pilgrim.progress.dungeon + 1) +
    "/" +
    pilgrim.book.dungeons.length;
  $("journal").hidden = false;
  $("hud").dataset.pilgrimage = "";
  $("speech").hidden = true;
  $("prompt").hidden = true;
  $("clock").hidden = true;
  if (started) {
    playMusic();
    if (outdoors) say(pilgrim.field.title, pilgrim.page(), 10);
    if (
      r.kind === "vault" &&
      pilgrim.progress.visited.filter(
        (i) => pilgrim.volume.rooms[i].kind === "vault",
      ).length === 1
    )
      say(pilgrim.volume.vault.name, pilgrim.volume.vault.brief, 10);
  }
  busy = false;
  save();
  $("veil").style.opacity = 0;
  frameReport?.endTravel(vr.session, pilgrim.volume.id, performance.now());
}
async function usePilgrim() {
  if (dialogueShade.visible) {
    advancePilgrimSpeech();
    return;
  }
  const t = pilgrimTarget();
  if (!t) return;
  const before = pilgrim.progress,
    previousSeals = before.seals,
    previousRound = before.round,
    previousMark = before.surveyStep,
    previousPhases = before.phases,
    previousItems = before.items;
  const previousVolume = pilgrim.progress.dungeon;
  const r = pilgrim.activate(t.type, t.index);
  if (!r) return;
  if ((r.complete || pilgrim.progress.dungeon !== previousVolume) && actLetter(previousVolume)) {
    r.text += " Tavi slipped a letter into your relic album.";
  }
  if (t.type === "site") {
    const feet = vr.session ? vr.body.start : capsule.start;
    pilgrim.progress.camp = [
      feet.x,
      feet.y - (vr.session ? 0.23 : 0.26),
      feet.z,
    ];
  }
  save();
  if (r.travel && !pilgrim.progress.excursion && !pilgrim.due(state().room)) {
    pilgrim.progress.active = false;
    save();
    if (await room())
      pilgrimSpeak(
        r.title,
        r.text + " The path back to " + locationName() + " is open.",
      );
  } else if (r.travel) {
    frameReport?.beginTravel(vr.session, performance.now());
    await enterPilgrimChamber(r.from);
    if (r.text) pilgrimSpeak(r.title, r.text);
  } else if (r.complete) {
    if (await room()) pilgrimSpeak(r.title, r.text);
  } else if (r.turn) {
    tone(1);
    pilgrimSet.notice(pilgrim);
    pilgrimSet.updatePrint(pilgrim);
    if (r.text) say(r.title, r.text, 3);
    else $("speech").hidden = true;
  } else {
    if (r.chime) tone(2);
    if (
      (pilgrim.room.road && r.chime) ||
      previousSeals !== before.seals ||
      previousRound !== before.round ||
      previousMark !== before.surveyStep ||
      previousPhases !== before.phases ||
      previousItems !== before.items
    )
      pilgrimSet.signs(pilgrim);
    pilgrimSet.notice(pilgrim);
    pilgrimSet.updatePrint(pilgrim);
    pilgrimSpeak(r.title, r.text);
  }
}
// Treat the completed Bellmarket return as a visit outside the normal act gates.
function optionalVisitLabel() {
  const p = pilgrim.progress;
  if (
    !state().ending ||
    state().room !== 0 ||
    visiting ||
    walking ||
    houses.active ||
    passage.active ||
    works.active ||
    p.done
  )
    return "";
  if (p.excursion) return "Return to Bellmarket";
  return p.visited.length > 1 || p.dungeon
    ? "Resume the Watershed"
    : "Visit the Watershed";
}
function optionalVisitText() {
  return optionalVisitLabel() + " · B/Y in this book. " +
    (earnedRelics(pilgrim) ? "Click a stick for the relic album." : "Trigger turns the page.");
}
async function visitWatershed() {
  if (!book || busy || album || gloamReader.open || !optionalVisitLabel()) return;
  const p = pilgrim.progress;
  toggleBook(false);
  if (p.excursion && pilgrim.room.kind === "field") {
    const feet = vr.session ? vr.body.start : capsule.start;
    p.camp = [feet.x, feet.y - (vr.session ? 0.23 : 0.26), feet.z];
  }
  p.excursion = !p.excursion;
  p.active = p.excursion;
  save();
  if (await room())
    say(
      p.excursion ? pilgrim.volume.title : "Bellmarket",
      p.excursion
        ? "You can return to Bellmarket from your journal. " + pilgrim.page()
        : "Your place in the Watershed is saved.",
      9,
    );
}
function pilgrimBook() {
  const canvas = $("survey");
  canvas.hidden = false;
  canvas.closest("article").classList.add("survey-open");
  drawPilgrimMap(canvas, pilgrim, vr.session ? vr.head : camera.position);
  vr.surveyChanged();
  $("booktitle").textContent = pilgrim.volume.title + " · " + playTime();
  $("objective").textContent =
    pilgrim.room.name +
    " · " +
    pilgrim.count +
    "/" +
    pilgrim.volume.wings.length +
    " seals";
  const pages = pilgrim.notes();
  const milestone = Math.min(state().room * 8, pilgrim.book.dungeons.length);
  if (pilgrim.progress.excursion)
    pages.splice(
      1,
      0,
      "You may return to Bellmarket from this book. Your progress is saved.",
    );
  else
    pages.splice(
      1,
      0,
      "After volume " +
        milestone +
        ", return to " +
        graph.titles[state().room] +
        ". Current volume: " +
        (pilgrim.progress.dungeon + 1) +
        " of " +
        pilgrim.book.dungeons.length +
        ".",
    );
  const r = pilgrim.room;
  if (r.kind === "machine" || r.kind === "workshop") {
    pages.splice(1, 0, pilgrim.mechanism().rule + " " + pilgrim.page());
  } else if (r.kind === "proof") pages.splice(1, 0, pilgrim.wing.question);
  const visible = new Set(pilgrim.progress.visited);
  for (const i of pilgrim.progress.visited)
    for (const link of pilgrim.volume.rooms[i].links)
      if (link >= 0) visible.add(link);
  const entries = Array.from(visible)
    .sort((a, b) => a - b)
    .map((i) => i + 1 + ". " + pilgrim.volume.rooms[i].name);
  for (let i = 0; i < entries.length; i += 4)
    pages.push(entries.slice(i, i + 4).join(" · "));
  const list = $("leaves");
  list.replaceChildren();
  for (const page of pages) {
    const li = document.createElement("li");
    li.textContent = page;
    list.append(li);
  }
  journalPage = 0;
  journalText = ["Chamber map", ...pages.flatMap((p) => smallPages(p))];
  if (pilgrim.progress.excursion) journalText.unshift(optionalVisitText());
  else if (earnedRelics(pilgrim)) journalText.unshift("Click a stick for the relic album. Trigger turns the page to your map.");
}
function pilgrimFrame(time, delta) {
  if (!started) return;
  if (book) {
    if (vr.session) {
      if (journalText[journalPage] === "Chamber map") vr.showSurvey($("survey"));
      else
        vr.caption(
          "Field book · " + (journalPage + 1) + "/" + journalText.length,
          journalText[journalPage],
          gloamWatch ? "Right grip · The Gloam Watch" : "",
        );
    }
    return;
  }
  if (!dialogueShade.visible && !vr.session) {
    const sub = Math.max(1, Math.ceil(delta / 0.016));
    for (let i = 0; i < sub; i++) move(delta / sub);
  }
  if (time > speechEnd) $("speech").hidden = true;
  if (dialogueShade.visible) {
    $("prompt").hidden = true;
    if (vr.session) vr.caption($("act").textContent, $("words").textContent);
    return;
  }
  const t = pilgrimTarget(),
    r = pilgrim.room;
  pilgrimFocus = t ? t.type + ":" + t.index : "";
  const hint = t ? (t.type === "door" ? t.text : t.label) : pilgrim.page();
  let text = t ? "E / trigger · " + hint : hint;
  if (!t && r.kind === "field") {
    const f = vr.session ? vr.direction : camera.getWorldDirection(forward);
    const compass = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][
      (8 + Math.round(Math.atan2(f.x, -f.z) / (Math.PI / 4))) % 8
    ];
    text =
      compass +
      " · " +
      (r.road ? pilgrim.progress.job : pilgrim.progress.surveyStep) +
      "/" +
      (r.road ? pilgrim.field.jobs.length + " commissions" : pilgrim.field.route.length + " survey marks");
  }
  $("prompt").toggleAttribute("data-compass", !t && r.kind === "field");
  if ($("prompt").textContent !== text) $("prompt").textContent = text;
  $("prompt").hidden = !text;
  if (vr.session)
    vr.caption(
      t?.type === "door" ? t.label : r.name,
      !$("speech").hidden ? $("words").textContent : text,
    );
}

let houseNotice=null, houseTarget=null, houseReturn=null, handoffSpawn=null, streetTree=null;
function refreshHouseTarget(){
  if(!started || busy || book || dialogueShade.visible || (vr.session && vr.guard.visible))return null;
  const eye=vr.session?vr.head:camera.position;
  const facing=vr.session?vr.direction:camera.getWorldDirection(forward);
  const target=houses.target(eye,facing,tree);
  if(target && !walking && !visiting && focus && nodes[focus]){
    const aim=nodes[focus].position.clone().sub(eye);
    if(aim.length()<4.1 && aim.normalize().dot(facing)>.97 && aim.dot(facing)>target.p.clone().sub(eye).normalize().dot(facing))return null;
  }
  return target;
}
function housePrompt(){
  houseTarget=refreshHouseTarget();
  if(houseNotice!==houseTarget)houseNotice=null;
  if(!houseTarget)return false;
  const hint=houseNotice?"E / trigger · Close":"E / trigger · "+(houseTarget.openSpace?"Read sign":"Open door");
  $("prompt").hidden=false;
  if($("prompt").textContent!==hint)$("prompt").textContent=hint;
  if(vr.session)vr.caption(houseNotice?houseNotice.name:houseTarget.openSpace?"Signboard":"Doorway",houseNotice?houseNotice.lore:hint);
  return true;
}
async function visitHouse(d){
  if(d.openSpace){houseNotice=houseNotice===d?null:d;if(houseNotice)say(d.name,d.lore,14);else $("speech").hidden=true;return;}
  busy=true;$("veil").style.opacity=1;
  const feet=(vr.session?vr.body.start:capsule.start).clone();feet.y-=vr.session ? .23 : .26;
  try{
    await loadingFrame();await houses.enter(d);
    marketAnimation?.silence();
    forestCall.stop(); observation = null;
    clearPilotReply();
    cancelRehearsal();
    shelterAudio.enter(d.layout, roomAudible());
    if (music) music.volume = scoreVolume();
    houseReturn={feet,yaw,pitch,title:$("location").textContent,journalHidden:$("journal").hidden};
    $("journal").hidden=true;
    streetTree=tree;tree=houses.collision;group.visible=false;sky.visible=false;
    $("location").textContent=d.name||"A private house";$("speech").hidden=true;$("clock").hidden=true;
    focus="";houseTarget=null;resetFeet();yaw=0;updateCamera();
  }catch(e){say("Doorway","The room could not be loaded. Use the door to try again.",8);console.warn(e);}
  finally{busy=false;$("veil").style.opacity=0;}
}
function exitHouse(){
  shelterAudio.leave();
  if (music) music.volume = scoreVolume();
  const back=houseReturn;houses.leave();tree=streetTree;streetTree=null;group.visible=true;sky.visible=true;
  handoffSpawn=back.feet;resetFeet();yaw=back.yaw;pitch=back.pitch;updateCamera();
  if(!vr.session)handoffSpawn=null;
  $("journal").hidden=back.journalHidden;$("location").textContent=back.title;$("speech").hidden=true;houseReturn=null;focus="";houseTarget=null;
}
function arrival() {
  if(houses.active)return houseSpawn;
  if(handoffSpawn)return handoffSpawn;
  if (pilgrim.progress.active)return nodes.Spawn?.position;
  if (walking || visiting) return nodes.Spawn.position;
  const camp = works.active && works.progress.camp;
  return (camp && camp.startsWith("Rest") && nodes[camp]?.position) || nodes.Spawn?.position;
}
function roadFoot(x, y, z, rise = .35, drop = .60) {
  if (Math.abs(x) > roomRadius() || Math.abs(z) > roomRadius()) return null;
  const from = new T.Vector3(x, y + rise, z);
  const ground = tree.rayIntersect(new T.Ray(from, new T.Vector3(0, -1, 0)), rise + drop);
  if (!ground || ground.triangle.getNormal(new T.Vector3()).y <= .55) return null;
  return [x, ground.position.y + .08, z];
}
function resetFeet() {
  if (vr.session) vr.reset();
  const p = arrival();
  capsule.start.copy(p).y += 0.26;
  capsule.end.copy(p).y += 1.4;
  vy = 0;
  onFloor = false;
  yaw = walking && roadGoal ? Math.atan2(p.x-roadGoal.x,p.z-roadGoal.z) : 0;
  pitch = 0;
  updateCamera();
}
renderer.xr.enabled = true;
renderer.xr.addEventListener("sessionstart", () => {
  const session = renderer.xr.getSession();
  const changed = () => shelterAudio.listen(roomAudible());
  session.addEventListener("visibilitychange", changed);
  session.addEventListener("end", () => {
    session.removeEventListener("visibilitychange", changed);
    shelterAudio.listen(!muted && !document.hidden);
  }, { once: true });
});
const vr = new TrackedRunner(
  scene,
  camera,
  renderer,
  loadTrackedLimb,
  () => ({ tree, spawn: arrival(), radius: roomRadius() }),
  () => {
    if (gloamReader.open) turnGloam(1);
    else if (album) turnAlbum(1);
    else if (book) journalPage = (journalPage + 1) % journalText.length;
    else interact(focus);
  },
  () => toggleBook(!book),
  () => {
    if (pack.root.visible) togglePack();
    toggleBook(false);
    if (!busy && !dialogueShade.visible && nodes.Spawn) resetFeet();
  },
  callGuide,
  visitWatershed,
  toggleAlbum,
  () => gloamReader.open ? turnGloam(-1) : turnAlbum(-1),
  toggleGloam,
);
const gloamReader = new GloamReader(key => assetURL("gloamPrints", key, "image/png"), () => vr.surveyChanged());
const pack = new BarkCase(scene, data.packParts, key => {
  const path = key === "case" ? data.packPaint : data.pilgrimPaint;
  const map = new T.TextureLoader().load(data.streamed ? path : "data:image/png;base64," + path);
  map.colorSpace = T.SRGBColorSpace;
  map.magFilter = T.NearestFilter;
  return map;
}, index => pilgrimSet.resource(data.pilgrimRelicModels[index]));
vr.togglePack = togglePack;
vr.usePackedItem = () => {
  const item = pack.held?.entry;
  if (item?.action === "ring") playEffect("Leaf",.48);
  if (item?.action === "read") { togglePack(); toggleBook(true); }
};
function packPages() {
  const entry = (model, name, action) => ({model, name, action});
  const canRead = !walking && !houses.active && (!visiting || gloamWatch);
  const pages = [["Courier's case", [entry("Book","Witness book",canRead ? "read" : null), entry("Bell","Courier bell","ring"),
    leaves ? entry("Leaf","Witness leaves") : null, gloamWatch === 7 ? entry("Lamp","Watchlight") : null,
    works.signals.fenFork ? entry("Fork","Willa’s sounding fork") : null,
    works.signals.rookWarden ? entry("Whistle","Pilot whistle") : null]]];
  pages.push(["The Gloam Watch", [...data.gloamWatch.map((p,i) => (gloamWatch & p.bit) ? entry(["Slip","Alder","Sill"][i],p.title) : null),
    gloamCoda ? entry("Cup",data.gloamCoda.title) : null]]);
  const count = earnedRelics(pilgrim);
  for (let first = 0; first < count; first += 6) {
    const group = pilgrim.book.dungeons.slice(first, Math.min(first + 6,count));
    pages.push(["Watershed keepsakes",group.map((d,j) => ({name:d.relic, relic:first+j}))]);
  }
  return pages;
}
let beforePackPitch = 0;
function togglePack() {
  if (pack.root.visible) {
    pack.close();
    if (!vr.session) { pitch = beforePackPitch; updateCamera(); }
    $("pack-controls").hidden = true;
    $("hud").hidden = false;
  } else {
    if (!started || busy || book || dialogueShade.visible || houses.reading || runnerView.open || vr.guard.visible) return;
    if (vr.session && !vr.ready) return;
    keys.clear(); drag = false; focus = ""; vy = 0;
    beforePackPitch = pitch;
    if (!vr.session) { document.exitPointerLock?.(); pitch = 0; updateCamera(); }
    pack.open(vr.session ? vr.head : camera.position,
      vr.session ? vr.direction : camera.getWorldDirection(new T.Vector3()),packPages(),!vr.session,camera.aspect);
    $("hud").hidden = true;
    $("pack-controls").hidden = !!vr.session;
    if (vr.session) vr.caption("", "");
  }
  vr.inventoryOpen = pack.root.visible;
  vr.hands.forEach(h => { h.valid = h.contact = false; });
  vr.launch.set(0,0,0); vr.velocity.set(0,0,0);
}
$("pack-open").onclick = $("pack-close").onclick = togglePack;
$("pack-back").onclick = () => pack.turn(-1);
$("pack-next").onclick = () => pack.turn(1);
const watchByRoom = new Map(data.gloamWatch.map(page => [page.room, page]));
function collectGloam(page) {
  if (!page || (gloamWatch & page.bit)) return;
  gloamWatch |= page.bit;
  const receipt = $("gloam-receipt");
  receipt.textContent = "The Gloam Watch · " + page.title + " added to your journal";
  if (gloamWatch === 7) {
    runner.setWatchlight(true);
    receipt.textContent = "The Gloam Watch · Three accounts gathered. A watchlight hangs from your belt.";
  }
  receipt.hidden = false;
  playEffect("GloamChime", .38);
  if (visiting) $("journal").hidden = false;
  save();
}
function visitWitness() {
  const page = watchByRoom.get(visiting);
  return page && looksAtWatchMark(nodes.A_Talk, 4.1) ? page : null;
}
function looksAtWatchMark(marker, reach) {
  if (!marker || book || houses.active || dialogueShade.visible || vr.guard.visible) return false;
  const eye = vr.session ? vr.head : camera.position;
  const facing = vr.session ? vr.direction : camera.getWorldDirection(forward);
  look.copy(marker.position).sub(eye);
  const distance = look.length();
  if (distance > reach || look.normalize().dot(facing) < .72) return false;
  ray.set(eye, look);
  return !tree.rayBlocked(ray.ray, Math.max(.01, distance - .22));
}
function readGloamCoda() {
  const page = data.gloamCoda;
  if (gloamWatch === 7 && !gloamCoda) {
    gloamCoda = true;
    const receipt = $("gloam-receipt");
    receipt.textContent = "The belfry rubbing has been sewn into your Gloam Watch folio.";
    receipt.hidden = false;
    playEffect("GloamChime", .38);
    save();
  }
  speak(page.speaker, gloamCoda ? page.text : page.hint);
}
navigator.xr
  ?.isSessionSupported("immersive-vr")
  .then((on) => {
    $("vr").hidden = $("reenter").hidden = !on;
  })
  .catch(() => {});
$("reenter").onclick = $("vr").onclick = async () => {
  if (busy) return;
  if (book) toggleBook(false);
  try {
    if (!started) $("start").click();
    await vr.enter();
  } catch (e) {
    say("Headset", e.message, 12);
  }
};
function updateCamera() {
  if (vr.session) return;
  camera.position.copy(capsule.end).y += 0.22;
  camera.rotation.set(pitch, yaw, 0, "YXZ");
}
const dialogueShade = new T.Mesh(new T.PlaneGeometry(4,4),
  new T.MeshBasicMaterial({color:0x000000,transparent:true,opacity:.52,depthTest:false,depthWrite:false}));
dialogueShade.position.z=-.25;
dialogueShade.renderOrder=80;
dialogueShade.visible=false;
camera.add(dialogueShade);
function endDialogue() {
  $("gloam-receipt").hidden = true;
  pilgrimReplies=[];dialogueShade.visible=false;
  $("speech").hidden=true;
  speechEnd=0;
  keys.clear();
}
function speak(title,line) {
  keys.clear();
  vy=0;
  dialogueShade.visible=true;
  say(title+"   ·   E / trigger to continue",line,Infinity);
}
function say(title, line, seconds = 8) {
  $("act").textContent = title;
  $("words").textContent = line;
  $("speech").hidden = false;
  speechEnd = performance.now() + seconds * 1000;
}
function label(id) {
  if (id === "WatchInscription") return "Read the gatepost";
  if (works.active && works.progress.returnTicket && works.room.key==="RowanHollow" && id==="A_Gate") return "Return to Bellmarket";
  if (works.active) return works.progress.returnTicket && works.room.middle && id==="A_Gate" ? "Use your return ticket" : works.station(id).label;
  if (passage.active) return passage.label(id);
  if (id.startsWith("A_Key")) return state().keys[+id.slice(-1)];
  return {
    A_Talk: state().room === 4 && state().solved ? "Ina" : graph.speakers[state().room],
    A_Letter: "Witness leaf",
    A_Gate: state().ending ? "Begin again" : "Way arch",
    A_Ina: "Ina",
    A_Roster: "Watch roster",
    A_RoadBook: "Letters from the public road",
    A_Nameplate: "Fourth hand",
    A_End0: "Share the watch",
    A_End1: "Free the voice",
    A_Lens: "Casting cup",
    A_Meadow: "Long Meadow trail",
    A_Playhouse: "Paper theatre door",
    A_MorningSong: "Ina’s music box",
    A_Packet: "Sillwater packet counter",
    A_FenPass: "Drift Fen return fare",
    A_WoodWalk: "Rowan Hollow school path",
  }[id];
}
function dispose(old, retainedMaterial = null) {
  const geos = new Set(),
    materials = new Set(),
    textures = new Set();
  old.traverse((o) => {
    if (!o.isMesh) return;
    geos.add(o.geometry);
    for (const material of [].concat(o.material)) {
      if(material===retainedMaterial)continue;
      materials.add(material);
      for (const value of Object.values(material)) if (value?.isTexture) textures.add(value);
    }
  });
  geos.forEach((x) => x.dispose());
  materials.forEach((x) => x.dispose());
  const images = new Set();
  textures.forEach((x) => {
    images.add(x.source.data);
    x.dispose();
  });
  images.forEach((img) => img?.close?.());
  scene.remove(old);
}
const forestCall=new ForestCall();
const grove=new Grove();
let pilotReply = null, replyName = "";
function clearPilotReply() {
  if (!pilotReply) return;
  pilotReply.pause(); pilotReply.removeAttribute("src"); pilotReply.load();
  pilotReply=null; replyName="";
}
function answerPilot(key,position) {
  if (key!==replyName) {
    clearPilotReply();
    replyName=key;
    pilotReply=new Audio(assetURL("sounds",key+"Call","audio/ogg"));
  }
  pilotReply.currentTime=0;
  pilotReply.volume=.64/(1+.025*position.distanceTo(vr.session?vr.head:camera.position));
  pilotReply.muted=muted;
  pilotReply.play().catch(()=>{});
}
let resolveFrame, retired;
function loadingFrame() {
  return new Promise((resolve) => {
    resolveFrame = resolve;
  });
}
async function room() {
  try {
    if(houses.active)exitHouse();
    handoffSpawn=null;houseTarget=null;
    walking=!visiting && (outing || Boolean(lastDistrict && lastDistrict!==locationKey()));
    nearDoor=""; roadDoors=[];
    $("journal").hidden=walking || Boolean(visiting && !gloamWatch);
    await loadRoom();
    return true;
  } catch (error) {
    if (frameReport) frameReport.travel = null;
    fail(error);
    return false;
  }
}
async function loadRoom() {
  frameReport?.beginTravel(vr.session, performance.now());
  cancelRehearsal();
  busy = true;
  $("veil").style.opacity = 1;
  const s = state(),
    k = s.room;
  if (group) {
    if (__TEST__) retired = [group, tree, sky.material.map, pilotReply, forestCall.audio, forestCall.context, musicTheme !== musicKey() ? music : null].filter(Boolean).map((value) => new WeakRef(value));
    dispose(group);
    if(group===pilgrimSet.group)pilgrimSet.clear();
    group = null;
    tree.clear();
    tree = null;
    ring = null;
    sky.material.map?.dispose();
    sky.material.map = null;
    renderer.renderLists.dispose();
    if (musicTheme !== musicKey()) dropMusic();
  }
  clearPilotReply();
  forestCall.release();
  marketAnimation?.release();
  marketAnimation=null;waterwheel=null;
  daylight.release();
  grove.cells=[];
  for (const [key, audio] of effects) {
    if (!key.startsWith("Beech") && !key.startsWith("Gloam")) continue;
    audio.pause(); audio.removeAttribute("src"); audio.load(); effects.delete(key);
  }
  movingTrail = null;
  roadPage = 0;
  fixtures = [];
  motionLeft = 0;
  observation = null;
  surveyImage = null;
  uncoveredFind = null;
  forkRang = -Infinity;
  guide = null;
  passage.book = null;
  nodes = {};
  instruments.bind(nodes);
  markers = [];
  focus = "";
  // Submit an opaque frame in the headset as well as the desktop canvas.
  await loadingFrame();
  const ordinaryArrival = !walking && !visiting && !works.active && !passage.active;
  const optionalReturn = s.ending && s.room === 0 && pilgrim.progress.excursion && !pilgrim.progress.done;
  if (ordinaryArrival && (optionalReturn || (!s.ending && pilgrim.due(s.room)))) {
    houses.clearBoards();
    pilgrim.begin();
    lastDistrict = locationKey();
    roadPosition = null;
    await enterPilgrimChamber();
    return;
  }
  pilgrim.progress.active=false;
  pilgrim.progress.excursion=false;
  delete $("hud").dataset.pilgrimage;delete $("prompt").dataset.compass;
  sky.visible=true;scene.background=null;
  const key = visiting || (walking ? "Highroad" : locationKey()),
    theme = visiting ? places.get(visiting).theme : walking ? "Bellmarket" : themeKey();
  const [model, collision, panorama, booklet] = await Promise.all([
    loadModel(key),
    loadPackedAsset(data.collision[key]),
    new T.TextureLoader().loadAsync(assetURL("skies", theme, "image/jpeg")),
    passage.active && !walking && !visiting
      ? data.streamed
        ? new T.FileLoader().setResponseType("json").loadAsync(data.charts[key])
        : JSON.parse(new TextDecoder().decode(bytes(data.charts[key])))
      : null,
  ]);
  if (booklet) passage.bind(booklet);
  group = model;
  tree = loadCollision(collision);
  const palette = new Map();
  group.traverse((o) => {
    if (o.name) nodes[o.name] = o;
    if (o.name.startsWith("A_")) markers.push(o);
    if (o.isMesh) {
      const old = o.material;
      const nearLantern = key === "Bellmarket" && (old.name === "TaviAtelier" || old.name === "ResidentCloth");
      if (nearLantern) bakeMarketLamplight(o);
      if (works.active && old.name === key + "Survey") surveyImage = old.map.source.data;
      if (!palette.has(old)) {
        const paint = new T.MeshLambertMaterial({ map: old.map, color: old.color, side: T.DoubleSide });
        preparePaint(paint, old.name);
        if (nearLantern) applyMarketLamplight(paint);
        if (old.name === key + "Ground" && key !== "SillwaterOffice") {
          const p = data.groundPrints;
          const profile = p.field.includes(key) ? 0 : p.earth.includes(key) ? 1 : p.snow.includes(key) ? 3 : 2;
          fitGroundBrush(paint, groundBrush, profile);
        }
        if (old.name === "KilnFire") paint.emissive.setScalar(.35);
        if (["SeaGlass", "Amber"].includes(old.name)) {
          paint.emissive.copy(old.color).multiplyScalar(0.38);
          paint.emissiveMap = old.map;
        }
        palette.set(old, paint);
      }
      o.material = palette.get(old);
    }
  });
  instruments.bind(nodes);
  palette.forEach((_, old) => old.dispose());
  group.updateMatrixWorld(true);
  if (nodes.WatchScript) nodes.WatchScript.visible = gloamCoda;

  marketAnimation=marketLife(nodes,key=>assetURL("sounds",key,"audio/ogg"));
  if(nodes.MillWheel) {
    const wheel=nodes.MillWheel, axis=nodes.WheelAxle.getWorldPosition(new T.Vector3())
      .sub(wheel.getWorldPosition(new T.Vector3())).normalize().applyQuaternion(wheel.getWorldQuaternion(new T.Quaternion()).invert());
    waterwheel={wheel,axis,speed:(state().water&1) ? 27 : 0};
  }
  grove.bind(nodes);
  grove.update(nodes.Spawn.position);
  nodes.C_Solids.visible = false;
  scene.add(group);
  await houses.district(key);
  if (!walking && !visiting && works.active && works.room.early) {
    const body = new T.Group();
    group.add(body);
    for (const key of ["GuideBird", "GuideLeft", "GuideRight"]) body.attach(nodes[key]);
    guide = {
      body,
      points: [],
      cells: [],
      leg: 0,
      pos: new T.Vector3(),
      heading: new T.Vector3(),
      left: nodes.GuideLeft.rotation.z,
      right: nodes.GuideRight.rotation.z,
    };
    body.visible = false;
  }
  const color =
    works.active && works.room.fog
      ? works.room.fog
      : key === "Wrenfall"
        ? "#b7d2c2"
        : s.ending
          ? "#efd3a7"
          : passage.active
            ? ["#d3cd9d", "#c7dada", "#af9eab"][k]
            : horizons[k];
  const radius = roomRadius();
  scene.fog = new T.Fog(color, radius * 0.95, radius * 3.25);
  camera.far = Math.max(115, radius * 4);
  camera.updateProjectionMatrix();
  sky.scale.setScalar(camera.far / 115);
  panorama.colorSpace = T.SRGBColorSpace;
  sky.material.map = panorama;
  daylight.bind(theme,scene.fog,palette,minutes);
  sky.material.needsUpdate = true;
  // Spread texture uploads over loading frames before returning control to the player.
  const maps = new Set([panorama]);
  palette.forEach((material) => {
    if (material.map) maps.add(material.map);
  });
  let slice = performance.now();
  for (const map of maps) {
    renderer.initTexture(map);
    if (performance.now() - slice >= 3) {
      await loadingFrame();
      slice = performance.now();
    }
  }
  await renderer.compileAsync(scene, camera);
  ring = null;
  if (visiting) {
    // During a visit only permanent scenery and residents are present. The active quest
    // keeps its own actors, moving puzzle parts and state until its destination is entered.
    for(const child of group.children)
      if(!child.name.startsWith("Grove") && (child.isMesh || child.children.some(part=>part.isMesh)))
        child.visible=/^(Terrain|Rim|Set|Surroundings|BanksidePlants|Speaker(?:Head|Arm)?|GroveNear.*|MillWheel|MillSails|MarshHen.*|ReedHen.*)$/.test(child.name);
    visitExit=nodes.Spawn.position;
    resetFeet();
    $("chapter").textContent="Exploring the watershed";
    $("location").textContent=places.get(visiting).title;
    $("clock").hidden=true; $("speech").hidden=true;
    if (started) playMusic();
    busy=false;
    save();
    frameReport?.endTravel(vr.session,key,performance.now());
    $("veil").style.opacity=0;
    return;
  }
  if (walking) {
    roadDoors=Array.from(places.keys(),k=>[k,nodes["Road"+k].position]);
    const origin=nodes["Road"+lastDistrict].position;
    roadGoal=nodes["Road"+locationKey()].position;
    nodes.Spawn.position.copy(origin);
    if (returnGate) {
      const gate = nodes["Road" + returnGate].position;
      roadPosition = roadFoot(gate.x, gate.y, gate.z + 2.4, 2.4, 2.4) || gate.toArray();
      returnGate = null;
    } else if (roadPosition) roadPosition = roadFoot(...roadPosition);
    if (roadPosition) nodes.Spawn.position.fromArray(roadPosition);
    else if (outing) nodes.Spawn.position.z+=3;
    const beacon=new T.Mesh(new T.OctahedronGeometry(.64),new T.MeshBasicMaterial({color:0xffcf64}));
    beacon.position.copy(roadGoal).y+=4.25;
    group.add(beacon);
    resetFeet();
    yaw=Math.atan2(capsule.start.x-roadGoal.x,capsule.start.z-roadGoal.z);
    updateCamera();
    $("chapter").textContent="The watershed";
    $("location").textContent="Bellwake Highroad";
    $("prompt").hidden=true;
    $("clock").hidden=true;
    $("speech").hidden=true;
    if (started) playMusic();
    busy=false;
    save();
    frameReport?.endTravel(vr.session,key,performance.now());
    $("veil").style.opacity=0;
    return;
  }
  lastDistrict=key;
  roadPosition=null;
  resetFeet();
  if (works.active) {
    for (const v of works.room.visuals) if (v.mount) nodes[v.mount].attach(nodes[v.node]);
    if (nodes.Drum) {
      for (let j = 0; j < 3; j++) {
        const aim = nodes["Bearing" + j].position,
          center = nodes.Drum.position;
        drumAngles[j] = Math.atan2(aim.x - center.x, aim.z - center.z);
      }
    }
    if (nodes.RailStart) railAxis.subVectors(nodes.RailEnd.position, nodes.RailStart.position).normalize();
    fixtures = works.room.visuals.map((v) => ({
      v,
      obj: nodes[v.node],
      pos: nodes[v.node].position.clone(),
      rot: nodes[v.node].rotation.clone(),
    }));
    if (nodes.Roost0) {
      const roosts=Array.from({length:9},(_,i)=>nodes["Roost"+i]);
      for (const f of fixtures) if (f.v.kind==="perch")
        f.flight=new PilotFlight(f.obj,nodes[f.v.node+"Left"],nodes[f.v.node+"Right"],roosts,f.v.amount,pos=>answerPilot(f.v.node,pos));
    }
    animateWorks(1);
  }
  sync();
  timer = 32;
  focus = "";
  $("prompt").hidden = true;
  $("speech").hidden = true;
  $("chapter").textContent = works.active
    ? works.room.chapter || "The Lower Works"
    : passage.active
      ? "The witness road"
      : s.ending
        ? "Epilogue"
        : k
          ? "Chapter " + ["", "I", "II", "III", "IV"][k]
          : "The Long Meadow";
  $("location").textContent = locationName();
  if (started) playMusic();
  save();
  busy = false;
  frameReport?.endTravel(vr.session, key, performance.now());
  $("veil").style.opacity = 0;
}
let movingTrail = null,
  trailTime = 0;
const trailStart = new T.Vector3(),
  fromTile = new T.Vector3(),
  toTile = new T.Vector3();
function chartPoint(out, tile) {
  out.copy(nodes.NW.position);
  out.addScaledVector(step.subVectors(nodes.NE.position, nodes.NW.position), (tile % 7) / 6);
  return out.addScaledVector(
    step.subVectors(nodes.SW.position, nodes.NW.position),
    Math.floor(tile / 7) / 6,
  );
}
const railAxis = new T.Vector3(),
  railPoint = new T.Vector3(),
  drumAngles = [0, 0, 0];
let motionLeft = 0, fixturePasses = 0;
let fixtures = [],
  observation = null,
  voyageFraction = 0;
function animateWorks(mix, dt = 0) {
  if (__TEST__) fixturePasses++;
  for (const fixture of fixtures) {
    const { v, obj, pos, rot } = fixture;
    const n = works.signals[v.signal];
    if (v.kind === "perch") { fixture.flight.update(n,!!works.signals[v.visibleSignal],mix===1,dt); continue; }
    if (v.kind === "show") {
      obj.visible = n === v.match && (!v.visibleSignal || !!works.signals[v.visibleSignal]) && (v.node !== "CrewAshore" || voyageFraction >= 1);
      continue;
    }
    if (v.kind === "pointer") {
      const turn = rot.y + drumAngles[n] - drumAngles[0] - obj.rotation.y;
      obj.rotation.y += Math.atan2(Math.sin(turn), Math.cos(turn)) * mix;
      continue;
    }
    if (v.kind === "slide") {
      if (v.visibleSignal) obj.visible = !!works.signals[v.visibleSignal];
      railPoint.copy(pos).addScaledVector(railAxis, n * v.amount);
      if (v.stack) railPoint.y += works.signals[v.stack] * v.rise;
      obj.position.lerp(railPoint, mix);
      continue;
    }
    if (v.kind === "voyage") {
      const t = mix === 1 ? n : Math.min(n, (fixture.fraction || 0) + dt / v.amount);
      fixture.fraction = voyageFraction = t;
      const a = 1 - t;
      obj.position
        .copy(pos)
        .multiplyScalar(a * a)
        .addScaledVector(nodes[v.node + "Turn"].position, 2 * a * t)
        .addScaledVector(nodes[v.node + "Berth"].position, t * t);
      continue;
    }
    if (v.kind === "lift") obj.position.y += (pos.y + n * v.amount - obj.position.y) * mix;
    else {
      const axis = v.kind === "turn" ? "y" : "z",
        target = rot[axis] + (n * v.amount * Math.PI) / 180;
      const diff = target - obj.rotation[axis];
      obj.rotation[axis] += Math.atan2(Math.sin(diff), Math.cos(diff)) * mix;
    }
  }
}
function wakeMachinery() {
  motionLeft = fixtures.length ? 1.65 : 0;
  for (const f of fixtures) {
    if (f.v.kind === "perch") motionLeft=Math.max(motionLeft,f.v.amount+.15);
    if (f.v.kind === "voyage")
      motionLeft = Math.max(motionLeft, Math.abs(works.signals[f.v.signal]-(f.fraction||0))*f.v.amount+.1);
  }
}
function sync() {
  if (works.active) {
    wakeMachinery();
    animateWorks(0);
    syncFinds();
    return;
  }
  if (passage.active) {
    const page = passage.page,
      pos = passage.piece;
    const map = nodes.Chart.material.map;
    map.repeat.set(1 / 3, 1 / 3);
    map.offset.set((page % 3) / 3, Math.floor(page / 3) / 3);
    chartPoint(nodes.Pawn.position, pos.p);
    nodes.Cargo.visible = pos.c >= 0;
    if (nodes.Cargo.visible) chartPoint(nodes.Cargo.position, pos.c);
    nodes.GateLight.visible = passage.done;
    return;
  }
  const s = state();
  nodes.GateLight.visible = s.room === 0 ? s.commissioned : s.solved && s.room !== 4;
  for (const [name, on] of [
    ["Ina", s.ending === 2],
    ["A_Ina", s.ending === 2],
    ["RoadBook", !!s.ending && !!works.signals.RainCourtArch],
    ["A_RoadBook", !!s.ending && !!works.signals.RainCourtArch],
    ["NightRoll", !!s.ending && !!works.signals.named],
    ["A_Nameplate", !!s.ending && !!works.signals.named],
    ["Roster", s.ending === 1],
    ["A_Roster", s.ending === 1],
    ["HushWave", s.room === 4 && s.challenged && !s.solved],
  ])
    if (nodes[name]) nodes[name].visible = on;
  for (let i = 0; i < 3; i++) {
    if (nodes["Stray" + i]) nodes["Stray" + i].visible = s.beam === i + 1;
    if (nodes["Call" + i]) nodes["Call" + i].visible = s.challenged && !s.solved && s.called === i;
    if (nodes["Flow" + i]) nodes["Flow" + i].visible = !!(s.water & (1 << i));
    if (nodes["Choice" + i]) {
      nodes["Choice" + i].visible = s.solved;
      nodes["A_End" + i].visible = s.solved;
    }
    if (s.room === 3) nodes["Rotor" + i].rotation.y = s.lenses & (1 << i) ? 0 : Math.PI / 2;
  }
  if (s.room === 4) nodes.A_Gate.visible = false;
  for (let i = 0; i < 4; i++) if (nodes["Ray" + i]) nodes["Ray" + i].visible = i < s.beam;
}
function welcome() {
  if(pilgrim.progress.active){
    if(pilgrim.room.kind==="field")say(pilgrim.field.title,pilgrim.page(),10);
    else say(pilgrim.volume.keeper,pilgrim.room.kind==="entry"?pilgrim.volume.intro:pilgrim.room.name+" · Open the field book for your map and evidence.",10);
    return;
  }
  if (walking || visiting) return;
  const s = state();
  if (s.ending && !works.active)
    say(
      "Epilogue",
      (s.ending === 1
        ? "The long watch is over. Tonight the whole market takes its turn at the bell."
        : "At dawn the river sings with a human voice. Tavi has set two places for breakfast.") + (optionalVisitLabel() ? " Your journal holds the route to the Watershed." : ""),
      12,
    );
  else say(locationName(), objective(), 8);
}
async function interact(id, palm = -1) {
  if(pilgrim.progress.active){
    if(started && !busy && !book && palm<0 && (!vr.session || !vr.guard.visible))await usePilgrim();
    return;
  }
  if(dialogueShade.visible && pilgrimReplies.length && palm<0){advancePilgrimSpeech();return;}
  if(started && !busy && !book && palm<0 && id!=="Toll" && (!vr.session || !vr.guard.visible)){
    if(houses.active){
      if(houses.reading){houses.reading=false;$("speech").hidden=true;return;}
      const hit=houses.indoorTarget(vr.session?vr.head:camera.position,vr.session?vr.direction:camera.getWorldDirection(forward));
      if(hit==="exit")exitHouse();
      if(hit==="note"){houses.reading=true;say(houses.active.objectName,houses.active.lore,Infinity);}
      return;
    }
    const door=refreshHouseTarget();if(door){await visitHouse(door);return;}
  }
  if (started && !busy && !book && palm < 0 && id !== "Toll" && looksAtWatchMark(nodes.WatchInscription, 2.8)) {
    readGloamCoda();
    return;
  }
  if (walking || visiting) {
    if (!started || busy || book || palm >= 0 || (vr.session && (!vr.ready || vr.guard.visible))) return;
    if (dialogueShade.visible) { endDialogue(); return; }
    const page = visiting && visitWitness();
    if (page) {
      collectGloam(page);
      speak(page.speaker, page.text);
      return;
    }
    if (!nearDoor) return;
    if (visiting) {
      returnGate = visiting;
      visiting = null;
    } else if (nearDoor===locationKey()) {
      lastDistrict=locationKey(); outing=false; roadPosition=null;
    } else {
      visiting=nearDoor;
    }
    if(await room()) welcome();
    return;
  }
  if (dialogueShade.visible) {
    if (palm < 0 && id !== "Toll") endDialogue();
    return;
  }
  if (id !== "Toll" && vr.session && vr.guard.visible) return;
  if (!started || busy || book || !id) return;
  if (vr.session && nodes["Hit_" + id.slice(2)]) {
    if (!instruments.accepts(id, performance.now())) return;
    if (palm >= 0) {
      for (const input of vr.session.inputSources)
        if (input.handedness === (palm ? "right" : "left"))
          input.gamepad?.hapticActuators?.[0]?.pulse(.28, 35)?.catch(() => {});
    }
  }
  if (works.active) {
    const station = works.station(id);
    if (station.search && (station.id !== uncoveredFind || works.signals[station.evidence])) return;
    cancelRehearsal();
    if (id === "A_Book" && nodes.Linnet && works.signals.landed && voyageFraction < 1) {
      say(
        station.label,
        "Her sail is rounding the last stone. Elin will have the book when she makes fast.",
      );
      return;
    }
    if (station.sight && works.signals[station.prime || "charter"] && !works.signals[station.evidence]) {
      if (observation !== station) {
        observation = station;
        if (station.call) {
          forestCall.start(assetURL("sounds",station.call,"audio/ogg"),muted);
          forestCall.turn(listeningAngle());
        }
        say(station.label, station.direction, 18);
        return;
      }
      if (!bearingClear()) {
        say(station.label, station.call ? listeningHint() : "The mark is outside the sight. " + station.direction, 12);
        return;
      }
      forestCall.stop();
      observation = null;
    }
    const scene = works.room.prologue && id==="A_Light" ? works.signals.paperAct : -1;
    const name = label(id),
      result = works.use(id);
    if (result.to) {
      if (result.to === "@choir" || result.to === "@market" || result.to === "@reedwater") works.progress.active = false;
      if (result.to === "@glasscut") { works.progress.active=false; passage.progress.active=true; }
      if (result.to === "@final") {
        works.progress.active = false;
        number = state().moves.A_Gate[0];
      }
      if (await room()) welcome();
    } else {
      soundStation(station, scene);
      sync();
      save();
      if (station.style === "person") speak(name,result.line);
      else say(name, result.line, 10);
    }
    return;
  }
  if (id === "A_RoadBook" && state().ending && works.signals.RainCourtArch) {
    const leaf = data.works.roadLeaves[roadPage];
    say(
      leaf.name,
      (state().ending === 1 ? leaf.shared : leaf.freed) + "   •   E / trigger for the next letter.",
      12,
    );
    roadPage = (roadPage + 1) % data.works.roadLeaves.length;
    return;
  }
  if (id === "A_Nameplate" && state().ending && works.signals.named) {
    say(
      "Night roll",
      "Ina, fourth hand of the flood watch. Paid in full. Below the engraving hangs a left-handed pilot’s knot.",
    );
    return;
  }
  if (passage.active) {
    if (id === "A_Gate" && passage.done) {
      number = state().moves.A_Gate[0];
      passage.leave();
      if (state().room === 1 || (state().room === 2 && !works.signals.parishSigned)) {
        works.progress.chamber = state().room===1 ? openingWard : data.works.rooms.findIndex(r=>r.middle);
        works.progress.camp = "";
        works.progress.active = true;
      }
      if (await room()) welcome();
      return;
    }
    trailStart.copy(nodes.Pawn.position);
    const line = passage.use(id);
    movingTrail = passage.travel;
    trailTime = performance.now();
    if (id === "A_Talk") gestureEnd = performance.now() + 3000;
    if (id.startsWith("A_Key") || id === "A_Stamp") tone(passage.piece.win ? 0 : 1);
    sync();
    save();
    if (id === "A_Talk") speak(label(id),line);
    else say(label(id), line, 10);
    return;
  }
  if (id === "A_Meadow") {
    outing=true; roadPosition=null;
    await room();
    return;
  }
  const prev = state(),
    name = id === "Toll" ? "The hollow toll" : label(id);
  if (id === "A_MorningSong" || (prev.room===4 && prev.solved && works.signals.dawnStep>0 && id.startsWith("A_Key"))) {
    if (!prev.solved) { say(name,"The crank is caught on a little bronze latch. The latch trembles when the keeper rings."); return; }
    cancelRehearsal();
    const before=works.signals.dawnStep, wind=id==="A_MorningSong";
    const n=works.playMorningSong(wind?"wind":id.slice(-1));
    if (!wind) tone(+id.slice(-1));
    if (n === 10) speak("Ina","You know it. Knock that way when you come for breakfast.");
    else {
      const bar=Math.floor((n-1)/3);
      if (wind || bar>Math.floor((before-1)/3)) {
        soundStation({tune:data.works.dawnTunes[bar]},-1);
        speak("Ina", data.works.dawnVerses[bar]+" Play it back on the three seals.");
      } else say("Music box",n<=before?"The cylinder slips to the start of this verse. Wind the crank to hear it again.":"The next tooth clicks into place.");
    }
    save();
    return;
  }
  if (prev.ending && id === "A_Gate") {
    if (performance.now() > restartEnd) {
      restartEnd = performance.now() + 4000;
      say("Way arch", "Use the arch again within four seconds to begin a fresh journey.");
      return;
    }
    number = 0;
    leaves = 0;
    secondsByPlace = {};
    gloamWatch = 0;
    gloamCoda = false;
    runner.setWatchlight(false);
    passage = new Passage(data.regions, null, 0, 0);
    works = new Underworks(data.works, null, false);
    if (await room()) welcome();
    return;
  }
  if (id === "A_Talk") collectGloam(watchByRoom.get(graph.rooms[prev.room]));
  if (id === "A_Talk" && prev.room===0 && !prev.commissioned && !works.signals.paperCredit) {
    works.progress.invited = true;
    gestureEnd = performance.now() + 3000;
    save();
    speak("Tavi",data.works.theatreInvitation);
    return;
  }
  if (id === "A_Packet" || id === "A_FenPass" || id === "A_WoodWalk") {
    if (id === "A_WoodWalk") works.takeSchoolPath();
    else works.takePacket(id === "A_FenPass");
    if (await room()) welcome();
    return;
  }
  if (id === "A_Playhouse") {
    if (!prev.commissioned && !works.progress.invited) {
      say("Paper theatre door","Two names on a faded playbill. Tavi keeps the tickets at her stall.");
      return;
    }
    works.progress.active = true;
    works.progress.chamber = data.works.rooms.findIndex(r=>r.prologue);
    works.progress.camp = "";
    if (await room()) welcome();
    return;
  }
  if (id === "A_Talk") gestureEnd = performance.now() + 3000;
  const move = prev.moves[id];
  if (!move) return;
  if (id.startsWith("A_Key") && [1, 2].includes(prev.room)) {
    if (ring && prev.room === 1) ring.rotation.z = 0;
    ring = nodes["Rotor" + id.slice(-1)];
    ringTime = performance.now();
    initialAngle = ring.rotation.y;
  }
  if (
    id === "A_Gate" &&
    graph.states[move[0]].room !== prev.room &&
    prev.room < data.regions.length &&
    prev.room === passage.progress.completed
  ) {
    if (prev.room===2 && !works.signals.namedRunner && !works.signals.unnamedRunner) {
      works.progress.chamber=data.works.rooms.findIndex(r=>r.key==="SwallowLock");
      works.progress.active=true;
      works.progress.camp="";
    } else passage.progress.active = true;
    if (await room()) welcome();
    return;
  }
  if (id === "A_Gate" && prev.room === 3 && graph.states[move[0]].room === 4) {
    works.progress.active = true;
    works.progress.chamber = works.signals.pilotNo===3 ? 0 : data.works.rooms.findIndex(r=>r.key===(works.signals.glassProof===3?"GlassRookery":"GloamingPress"));
    works.progress.camp = "";
    if (await room()) welcome();
    return;
  }
  number = move[0];
  if (id === "A_Letter") leaves |= 1 << prev.room;
  if (prev.room !== state().room) {
    if (await room()) welcome();
    return;
  }
  if (id.startsWith("A_Key") || id === "Toll") {
    tone(id === "Toll" || state().hearts < prev.hearts ? 3 : +id.slice(-1));
    if (prev.room === 4) timer = 24;
  }
  if (!prev.challenged && state().challenged) timer = 32;
  sync();
  save();
  const dedication =
    (id === "A_Roster" || id === "A_Ina") && works.signals.named
      ? " Below it hangs a new brass plate: Ina, fourth hand of the night shift."
      : "";
  const pilotLine =
    (id === "A_Ina" || id === "A_Roster") && state().ending && hasFloodBook()
      ? " " + data.works.logEndings[state().ending - 1]
      : "";
  const supperLine = (id === "A_Ina" || id === "A_Roster") && state().ending && works.signals.supperServed
    ? " " + data.works.supperEndings[state().ending - 1] : "";
  const programme = id === "A_Talk" && state().ending && works.signals.paperCredit
    ? " " + data.works.theatreCredits[works.signals.paperCredit - 1] : "";
  const parishLine = (id === "A_Ina" || id === "A_Roster") && state().ending && works.signals.parishSigned
    ? " " + data.works.parishEndings[state().ending - 1] : "";
  const filing = works.signals.namedRunner ? 1 : works.signals.unnamedRunner ? 2 : 0;
  const swallowLine = (id === "A_Ina" || id === "A_Roster") && state().ending && filing
    ? " " + data.works.swallowEntries[filing-1] : "";
  const portrait = id === "A_Talk" && state().ending && works.signals.pilotNo===3
    ? " "+data.works.pilotEndings[state().ending-1] : "";
  const dawnSong = id==="A_Talk" && state().ending && works.signals.dawnStep===10 ? " "+data.works.dawnEnding[state().ending-1] : "";
  const line = move[1] + dawnSong + portrait + programme + pilotLine + supperLine + parishLine + swallowLine + dedication;
  if (id === "A_Talk" || id === "A_Ina") speak(name,line);
  else say(name,line,id === "A_Letter" ? 12 : 6);
}
function listeningAngle() {
  return callAngle(vr.session ? vr.head : camera.position,
    vr.session ? vr.direction : camera.getWorldDirection(forward), nodes[observation.sight].position);
}
function listeningHint() {
  const angle=listeningAngle();
  if (Math.abs(angle)<14*Math.PI/180) return "Straight ahead. Use the trigger or E to mark this bearing.";
  return angle>0 ? "The call is to your right." : "The call is to your left.";
}
function bearingClear() {
  if (observation.call) return Math.abs(listeningAngle())<14*Math.PI/180;
  const origin = vr.session ? vr.head : camera.position;
  if (vr.session) forward.copy(vr.direction);
  else camera.getWorldDirection(forward);
  look.copy(nodes[observation.sight].position).sub(origin);
  const distance = look.length();
  look.normalize();
  if (forward.dot(look) < 0.9984) return false;
  // The near section contains the instrument's barrel and sight rings.
  ray.set(origin, look);
  ray.ray.origin.addScaledVector(look, 3.2);
  const obstacle = tree.rayIntersect(ray.ray);
  if (!obstacle || obstacle.distance >= distance - 4.3) return true;
  // The tall invisible rim prevents climbing out of the map. Distant marks remain visible across it.
  const hit = obstacle.position;
  return Math.max(Math.abs(hit.x), Math.abs(hit.z)) >= roomRadius() - 0.35;
}
function pick() {
  focus = "";
  if (vr.session && vr.guard.visible) {
    $("prompt").hidden = true;
    return;
  }
  let best = Infinity;
  const origin = vr.session ? vr.head : camera.position;
  if (vr.session) forward.copy(vr.direction);
  else camera.getWorldDirection(forward);
  if (observation) {
    if (nodes[observation.id].position.distanceTo(origin) <= 4.3) {
      focus = observation.id;
      $("prompt").hidden = false;
      if (observation.call) forestCall.turn(listeningAngle());
      $("prompt").textContent = bearingClear() ? "E   ·   Record this bearing" : observation.call ? listeningHint() : "Sight the offshore mark";
      return;
    }
    forestCall.stop();
    observation = null;
  }
  for (const o of markers) {
    if (!o.visible) continue;
    look.copy(o.position).sub(origin);
    const distance = look.length();
    if (distance > 4.1) continue;
    look.normalize();
    const dot = forward.dot(look);
    if (dot < 0.64) continue;
    ray.set(origin, look);
    ray.far = Math.max(0.01, distance - 0.45);
    if (tree.rayBlocked(ray.ray, ray.far)) continue;
    const weight =
      passage.active || state().ending ? distance * 0.025 + 20 * (1 - dot) : distance + 4 * (1 - dot);
    if (weight < best) {
      best = weight;
      focus = o.name;
    }
  }
  if (looksAtWatchMark(nodes.WatchInscription, 2.8)) focus = "WatchInscription";
  $("prompt").hidden = !focus;
  if (focus) $("prompt").textContent = "E   ·   " + label(focus);
}
function move(dt) {
  yaw += ((keys.has("ArrowLeft") ? 1 : 0) - (keys.has("ArrowRight") ? 1 : 0)) * dt * 1.75;
  pitch = T.MathUtils.clamp(
    pitch + ((keys.has("ArrowUp") ? 1 : 0) - (keys.has("ArrowDown") ? 1 : 0)) * dt * 1.15,
    -1.25,
    1.25,
  );
  forward.set(-Math.sin(yaw), 0, -Math.cos(yaw));
  side.set(Math.cos(yaw), 0, -Math.sin(yaw));
  step
    .set(0, 0, 0)
    .addScaledVector(forward, +keys.has("KeyW") - +keys.has("KeyS"))
    .addScaledVector(side, +keys.has("KeyD") - +keys.has("KeyA"))
    .normalize()
    .multiplyScalar(dt * (keys.has("ShiftLeft") ? 6.5 : 4));
  vy = Math.max(-22, vy - 12 * dt);
  step.y = vy * dt;
  capsule.translate(step);
  const hit = tree.capsuleIntersect(capsule);
  onFloor = false;
  if (hit) {
    separateBody(capsule, hit, step.y < 0 && step.x === 0 && step.z === 0);
    if (hit.normal.y > 0 && vy < 0) {
      onFloor = true;
      vy = 0;
    }
  }
  if (
    capsule.start.y < -1 ||
    Math.max(Math.abs(capsule.start.x), Math.abs(capsule.start.z)) > roomRadius() + 0.65
  )
    resetFeet();
  updateCamera();
}
let uncoveredFind = null, forkRang = -Infinity;
const forkOffset = new T.Vector3();
function poseFork(time) {
  const whistle=nodes.HandWhistle;
  const tool = whistle || nodes.HandFork;
  if (!tool) return;
  const vrMode = !!vr.session;
  const equipped=whistle ? works.signals.rookWarden : works.signals.fenFork;
  tool.visible = !!equipped && started && !book && (!vrMode || (vr.ready && vr.hands[0].valid));
  (whistle ? nodes.BenchWhistle : nodes.BenchFork).visible = !equipped;
  if (!tool.visible) return;
  const anchor = vrMode ? vr.palms[0] : camera;
  tool.quaternion.copy(anchor.quaternion);
  forkOffset.set(...(vrMode ? vrForkPosition : desktopForkPosition)).applyQuaternion(anchor.quaternion);
  tool.position.copy(anchor.position).add(forkOffset);
  tool.scale.setScalar(.49);
  tool.rotateX(vrMode ? -.46 : -.53);
  const age = (time-forkRang)*.001;
  if (age>=0 && age<.85) tool.rotateZ(.11*Math.exp(-age*5)*Math.sin(age*49));
}
const desktopForkPosition = [-.23,-.32,-.47], vrForkPosition = [0,.018,-.045];
const relativeBearings = ["ahead", "ahead to your right", "to your right", "behind you to the right", "behind you", "behind you to the left", "to your left", "ahead to your left"];
function syncFinds() {
  for (const s of works.room.stations) {
    if (!s.search) continue;
    const shown = uncoveredFind === s.id && !works.signals[s.evidence];
    nodes[s.search].visible = shown;
    nodes[s.id].visible = shown;
  }
}
function soundFork() {
  const title = "Willa’s sounding fork";
  if (!works.signals.fenFork) { say(title, "Willa has the fork at the ferry."); return; }
  forkRang = performance.now();
  const origin = vr.session ? vr.head : camera.position;
  let nearest = Infinity, match = null;
  for (const s of works.room.stations) {
    if (!s.search || works.signals[s.evidence]) continue;
    const d = origin.distanceTo(nodes[s.id].position);
    if (d < nearest) { nearest = d; match = s; }
  }
  if (!match) { say(title, "Four loads marked. Only the wind answers now."); return; }
  const target = nodes[match.id].position;
  uncoveredFind = nearest <= 3.35 && Math.abs(target.y-origin.y)<2.4 ? match.id : null;
  syncFinds();
  tone(uncoveredFind ? 2 : nearest < 13 ? 1 : 0);
  if (uncoveredFind) { say(title,"The ground rings clear. Look down and lift the "+match.label.toLowerCase()+"."); return; }
  const f = vr.session ? vr.direction : camera.getWorldDirection(forward);
  const x = target.x-origin.x, z = target.z-origin.z;
  const sector = (Math.round(Math.atan2(-f.z*x+f.x*z,f.x*x+f.z*z)*4/Math.PI)+8)%8;
  say(title,(nearest<13?"A strong reply ":nearest<32?"A soft reply ":"A distant reply ")+relativeBearings[sector]+". Ring again after moving.",6);
}
function callGuide() {
  if(pilgrim.progress.active)return;
  if (walking || visiting) return;
  if (dialogueShade.visible) return;
  if (!started || book || busy || (vr.session && vr.guard.visible)) return;
  if (works.active && works.room.key === "DriftFen") { soundFork(); return; }
  if (nodes.HandWhistle) {
    if (!works.signals.rookWarden) { say("Pilot whistle","Orla keeps the whistle beside the south lodge."); return; }
    forkRang=performance.now();
    if (/^A_P[0-8]$/.test(focus)) interact(focus);
    else say("Pilot whistle","Face the numbered brass plate on a nearby perch, then whistle.",5);
    return;
  }
  if (!guide) return;
  const origin = nodes.MapSW.position,
    east = nodes.MapSE.position,
    north = nodes.MapNW.position;
  const head = vr.session ? vr.head : camera.position;
  const col = T.MathUtils.clamp(Math.floor((15 * (head.x - origin.x)) / (east.x - origin.x)), 0, 14);
  const row = T.MathUtils.clamp(Math.floor((15 * (head.z - origin.z)) / (north.z - origin.z)), 0, 14);
  const cells = works.guideTrail(col + 15 * row);
  if (!cells.length) return;
  guide.cells = cells;
  guide.points = cells.map(
    (id) =>
      new T.Vector3(
        origin.x + (east.x - origin.x) * (((id % 15) + 0.5) / 15),
        works.room.ground[id] + 1.66,
        origin.z + (north.z - origin.z) * ((Math.floor(id / 15) + 0.5) / 15),
      ),
  );
  guide.leg = 0;
  guide.pos
    .copy(head)
    .addScaledVector(vr.session ? vr.direction : camera.getWorldDirection(guide.heading), 0.55);
  guide.body.visible = true;
  guide.body.position.copy(guide.pos);
}
function flyGuide(dt, t) {
  const { pos, body, points, heading } = guide,
    target = points[guide.leg];
  if (target) {
    heading.subVectors(target, pos);
    const distance = heading.length();
    if (heading.x * heading.x + heading.z * heading.z > 0.002)
      body.rotation.y = Math.atan2(-heading.x, -heading.z);
    if (distance <= 3.4 * dt) {
      pos.copy(target);
      guide.leg++;
    } else pos.addScaledVector(heading, (3.4 * dt) / distance);
  }
  body.position.copy(pos);
  body.position.y += 0.05 * Math.sin(t * 5);
  const flap = 0.49 * Math.sin(t * 18);
  nodes.GuideLeft.rotation.z = guide.left + flap;
  nodes.GuideRight.rotation.z = guide.right - flap;
}
function drawSurvey() {
  const canvas = $("survey");
  canvas.hidden = !surveyImage;
  canvas.closest("article").classList.toggle("survey-open", !!surveyImage);
  if (!surveyImage) return;
  const origin = nodes.MapSW.position,
    east = nodes.MapSE.position,
    north = nodes.MapNW.position;
  const pos = vr.session ? vr.head : capsule.start;
  const u = (pos.x - origin.x) / (east.x - origin.x),
    v = (pos.z - origin.z) / (north.z - origin.z);
  const c = canvas.getContext("2d");
  const pilotPage = nodes["Page"+works.signals.pilotNo];
  c.drawImage(nodes.Roost0 && works.signals.rookWarden && pilotPage ? pilotPage.material.map.source.data : surveyImage,0,0,768,544);
  if (works.active) {
    c.save();
    c.beginPath(); c.rect(16,32,480,480); c.clip();
    for (const station of works.room.stations) {
      if (!station.call || !works.signals[station.evidence]) continue;
      const horn=nodes[station.id].position, source=nodes[station.sight].position;
      const px=p=>16+480*(p.x-origin.x)/(east.x-origin.x);
      const py=p=>512-480*(p.z-origin.z)/(north.z-origin.z);
      c.strokeStyle={RainWoodCall:"#325c79",RootWoodCall:"#76482d",WrenWoodCall:"#9b3931"}[station.call];
      c.lineWidth=2.5; c.beginPath(); c.moveTo(px(horn),py(horn));
      c.lineTo(px(horn)+(px(source)-px(horn))*1.15,py(horn)+(py(source)-py(horn))*1.15); c.stroke();
    }
    c.restore();
  }
  const x = 16 + 480 * u,
    y = 512 - 480 * v;
  c.fillStyle = "#c83422";
  c.strokeStyle = "#fff8d6";
  c.lineWidth = 3;
  c.beginPath();
  c.arc(x, y, 7, 0, Math.PI * 2);
  c.fill();
  c.stroke();
  c.fillStyle = "#9d211b";
  c.font = "bold 14px sans-serif";
  c.fillText("●  You are here", 515, 443);
  vr.surveyChanged();
}
function addBookPrint(key, caption, alt) {
  const leaves = $("leaves"), item = document.createElement("li"), print = document.createElement("img");
  item.textContent = caption;
  print.alt = alt;
  print.dataset.illustration = key;
  print.width = 768;
  print.height = 544;
  if (!vr.session) print.src = assetURL("letters", key, "image/jpeg");
  item.append(print);
  leaves.append(item);
  illustratedPages[leaves.children.length] = print;
}
function drawAlbumPage() {
  const page = album[albumPage];
  $("album-title").textContent = page.title;
  $("album-text").textContent = page.text;
  $("album-position").textContent = (albumPage + 1) + " / " + album.length;
}
function turnAlbum(direction) {
  if (!album) return;
  albumPage = (albumPage + direction + album.length) % album.length;
  drawAlbumPage();
}
function setGloam(open) {
  if (open) {
    const pages = data.gloamWatch.filter(page => gloamWatch & page.bit);
    if (gloamCoda) pages.push(data.gloamCoda);
    gloamReader.show(pages, gloamWatch === 7 && !gloamCoda ? data.gloamCoda.clue : "");
  } else {
    gloamReader.close();
    vr.releaseSheet();
  }
  $("book").querySelector("article").classList.toggle("gloam-open", open);
  $("book-label").textContent = open ? "The Gloam Watch" : "Witness book";
  $("gloam-toggle").setAttribute("aria-expanded", String(open));
  $("gloam-toggle").textContent = open ? (visiting ? "Back to the path (G)" : "Back to witness book (G)") : "The Gloam Watch (G)";
}
function turnGloam(step) {
  if (gloamReader.turn(step)) playEffect("GloamPaper", .32);
}
function toggleGloam() {
  if (!book || busy || !gloamWatch) return;
  if (visiting && gloamReader.open) { toggleBook(false); return; }
  if (album) toggleAlbum();
  setGloam(!gloamReader.open);
}
function toggleAlbum() {
  if (!book || busy || visiting || !earnedRelics(pilgrim)) return;
  if (gloamReader.open) setGloam(false);
  if (album) {
    album = null;
  } else {
    album = relicLeaves(pilgrim, vr.session ? smallPages : text => [text]);
    albumPage = 0;
    vr.releaseSheet();
    drawAlbumPage();
  }
  $("album-reader").hidden = !album;
  $("book").querySelector("article").classList.toggle("album-open", Boolean(album));
  $("album-toggle").textContent = album ? "Back to witness book (R)" : "Relic album (R)";
}
function toggleBook(open) {
  if(houses.active)return;
  if (dialogueShade.visible) endDialogue();
  if (!started || busy || walking || (visiting && !gloamWatch)) return;
  if (gloamReader.open) setGloam(false);
  $("gloam-toggle").hidden = !gloamWatch;
  album = null;
  $("album-reader").hidden = true;
  $("book").querySelector("article").classList.remove("album-open");
  $("album-toggle").hidden = !!visiting || !earnedRelics(pilgrim);
  $("album-toggle").textContent = "Relic album (R)";
  book = open;
  if (book) { forestCall.stop(); observation = null; }
  keys.clear();
  $("book").hidden = !open;
  $("hud").hidden = open;
  if (!open) {
    vr.releaseSheet();
    illustratedPages.length = 0;
    $("leaves").replaceChildren();
  } else {
    document.exitPointerLock?.();
    if (visiting) { setGloam(true); return; }
    const visit = optionalVisitLabel();
    $("watershed").hidden = !visit;
    $("watershed").textContent = visit ? visit+" (V)" : "";
    $("timings").hidden = !frameReport?.rooms.size;
    if(pilgrim.progress.active){pilgrimBook();return;}
    drawSurvey();
    $("booktitle").textContent = locationName() + "   ·   " + playTime();
    $("objective").textContent = objective() + "   ·   " + state().seals + " of 3 vows";
    $("leaves").replaceChildren();
    if(pilgrim.progress.dungeon || pilgrim.progress.done){
      const entry=document.createElement("li"), count=pilgrim.progress.done?pilgrim.book.dungeons.length:pilgrim.progress.dungeon;
      const next=pilgrim.book.dungeons[count];
      entry.textContent="Pilgrimage · "+count+"/"+pilgrim.book.dungeons.length+" relics restored."+(next?" Next regional volume: "+next.title+".":" The four regional ledgers are reunited.");
      $("leaves").append(entry);
    }
    if (works.signals.pilotNo===3)
      addBookPrint("Tavi", data.works.pilotMail, "Ina’s charcoal portrait of Tavi, with a note from the night of the flood.");
    if (works.signals.glassProof===3)
      addBookPrint("ContactSheet", data.works.pressEntry, "Three prints from the flood, mounted in Ossa’s contact book.");
    if (works.signals.rainMended && works.signals.rootMended && works.signals.wrenMended)
      addBookPrint("RowanLinen", data.works.woodEntry, "Linn’s letter to Ina beside six embroidered bearings and a red darn.");
    for (const account of data.works.reliefAccounts) {
      if (!works.signals[account.key+"Mark"]) continue;
      const entry = document.createElement("li");
      const alternate = works.signals[account.key+"SecondAccount"];
      const text = alternate ? account.second : account.first;
      const replies = alternate ? account.secondReplies : account.firstReplies;
      entry.textContent = account.title + "   ·   " + text + (state().ending ? " " + replies[state().ending-1] : "");
      $("leaves").append(entry);
    }
    if (works.signals.dawnStep===10) {
      const song=document.createElement("li");
      song.textContent=data.works.dawnEntry;
      $("leaves").append(song);
    }
    if (works.signals.parishSigned) {
      const page = document.createElement("li");
      page.textContent = data.works.parishLedger;
      $("leaves").append(page);
    }
    if (works.kitchenJournal()) {
      const slip = document.createElement("li");
      slip.textContent = "The supper call   ·   " + works.kitchenJournal();
      $("leaves").append(slip);
    }
    if (hasFloodBook()) {
      const page = document.createElement("li");
      page.textContent = data.works.logTitle + "   ·   " + data.works.logEntry;
      $("leaves").append(page);
    }
    if (works.active && !works.room.homeRoom && !works.room.early && !works.room.prologue && !works.room.middle) {
      const item = document.createElement("li");
      item.textContent = works.register();
      $("leaves").append(item);
    }
    for (let i = 0; i < 5; i++)
      if (leaves & (1 << i)) {
        const li = document.createElement("li");
        li.textContent = graph.states
          .find((x) => x.room === i)
          .moves.A_Letter[1].split(" / ")
          .pop().trim();
        $("leaves").append(li);
      }
    if (!leaves) {
      const li = document.createElement("li");
      li.textContent = "Look for a witness leaf on the stone lectern in each district.";
      $("leaves").append(li);
    }
    journalPage = 0;
    journalText = [
      $("objective").textContent + "   •   Trigger for next page. A/X to close.",
      ...Array.from($("leaves").children, (li) => li.textContent),
    ];
    if (visit) journalText[0] = optionalVisitText();
    else if (earnedRelics(pilgrim)) journalText[0] = "Click a stick for the relic album. " + journalText[0];
    if (surveyImage && (visit || earnedRelics(pilgrim))) journalText.push("Survey map");
  }
}
$("start").onclick = () => {
  if (busy) return;
  started = true;
  runner.ready().catch(() => {
    say("Bellrunner", "Open Your bellrunner in the witness book to reload your model.", 6);
  });
  resetFeet();
  $("cover").hidden = true;
  $("hud").hidden = false;
  playMusic();
  welcome();
};
$("gloam-toggle").onclick = toggleGloam;
$("gloam-next").onclick = () => turnGloam(1);
$("gloam-previous").onclick = () => turnGloam(-1);
$("album-toggle").onclick = toggleAlbum;
$("album-previous").onclick = () => turnAlbum(-1);
$("album-next").onclick = () => turnAlbum(1);
$("watershed").onclick = visitWatershed;
$("journal").onclick = () => toggleBook(true);
$("close").onclick = () => toggleBook(false);
$("timings").onclick = () => {
  if (!frameReport) return;
  const blob = new Blob([JSON.stringify(frameReport.summary(), null, 2)], {type:"application/json"});
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "Bellwake-headset-timings.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
$("sound").onclick = () => {
  muted = !muted;
  shelterAudio.listen(roomAudible());
  if (muted) marketAnimation?.silence();
  effects.forEach((a) => (a.muted = muted));
  if (music) music.muted = muted;
  if (pilotReply) pilotReply.muted=muted;
  if (forestCall.audio) forestCall.audio.muted=muted;
  $("sound").textContent = muted ? "Enable sound" : "Mute sound";
  save();
};
$("sound").textContent = muted ? "Enable sound" : "Mute sound";
addEventListener("keydown", (e) => {
  if (runnerView.open) {
    const direction = e.code === "ArrowLeft" ? -1 : e.code === "ArrowRight" ? 1 : 0;
    if (direction) {
      e.preventDefault();
      runner.turn(direction * Math.PI / 12);
    }
    return;
  }
  if (!started) return;
  if (e.code === "KeyI" || pack.root.visible) {
    e.preventDefault();
    if (e.repeat) return;
    if (e.code === "KeyI" || e.code === "Escape") togglePack();
    else if (e.code === "KeyE") vr.usePackedItem();
    else if (e.code === "ArrowLeft") pack.turn(-1);
    else if (e.code === "ArrowRight") pack.turn(1);
    return;
  }
  if (["Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.code)) e.preventDefault();
  if (e.repeat) return;
  if (e.code === "KeyJ" || (e.code === "Escape" && book)) {
    toggleBook(!book);
    return;
  }
  if (dialogueShade.visible) {
    if(e.code==="KeyE")advancePilgrimSpeech();
    else if(e.code==="Escape"){pilgrimReplies=[];endDialogue();}
    return;
  }
  if (book && e.code === "KeyG") { toggleGloam(); return; }
  if (gloamReader.open && ["KeyE", "ArrowRight", "KeyQ", "ArrowLeft"].includes(e.code)) {
    turnGloam(e.code === "KeyE" || e.code === "ArrowRight" ? 1 : -1);
    return;
  }
  if (book && e.code === "KeyR") {
    toggleAlbum();
    return;
  }
  if (album && ["KeyE", "ArrowRight", "KeyQ", "ArrowLeft"].includes(e.code)) {
    turnAlbum(e.code === "KeyE" || e.code === "ArrowRight" ? 1 : -1);
    return;
  }
  if (book && e.code === "KeyV") {
    visitWatershed();
    return;
  }
  if (book || busy) return;
  keys.add(e.code);
  if (e.code === "KeyQ" && !houses.active) callGuide();
  if (e.code === "KeyE") interact(focus);
  if (e.code === "Space" && onFloor) {
    vy = 4.5;
    onFloor = false;
  }
});
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => keys.clear());
let drag = false;
canvas.onpointerdown = (e) => {
  if (pack.root.visible) {
    const rect = canvas.getBoundingClientRect();
    pack.pointer(camera, 2*(e.clientX-rect.left)/rect.width-1, 1-2*(e.clientY-rect.top)/rect.height);
    return;
  }
  if (!started || book) return;
  drag = true;
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointerup = () => (drag = false);
canvas.onpointercancel = () => (drag = false);
canvas.ondblclick = () => {
  if (started && !book && !pack.root.visible) canvas.requestPointerLock?.()?.catch(() => {});
};
addEventListener("pointermove", (e) => {
  if(pack.root.visible && !vr.session && e.target===canvas){
    const rect=canvas.getBoundingClientRect();
    pack.pointer(camera,2*(e.clientX-rect.left)/rect.width-1,1-2*(e.clientY-rect.top)/rect.height,true);
    return;
  }
  if (started && !book && !pack.root.visible && (drag || document.pointerLockElement === canvas)) {
    yaw -= e.movementX * 0.0035;
    pitch = T.MathUtils.clamp(pitch - e.movementY * 0.0035, -1.25, 1.25);
  }
});
function resize() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
}
addEventListener("resize", resize);
resize();
let previous = 0,
  accum = 0,
  frameWindow = 0,
  severe = 0,
  slow = 0,
  fast = 0;
function adapt(interval) {
  // UI stays at native resolution. Scale only the 3D buffer on a slow renderer.
  if (interval > 1200 || interval <= 0 || document.hidden) return;
  severe = interval > 100 ? severe + 1 : 0;
  frameWindow++;
  if (interval > 26) slow++;
  if (interval < 19) fast++;
  if (frameWindow < 42 && severe < 8) return;
  let ratio = renderer.getPixelRatio(),
    next = ratio;
  if (severe >= 8 || slow > 23) next = Math.max(0.5, ratio * 0.8);
  else if (fast > 39) next = Math.min(Math.min(devicePixelRatio, 1.5), ratio + 0.05);
  if (Math.abs(next - ratio) > 0.025) {
    renderer.setPixelRatio(next);
    resize();
  }
  frameWindow = 0;
  severe = 0;
  slow = 0;
  fast = 0;
}
const runnerDirection = new T.Vector3();
function renderWorld(delta) {
  const xr = Boolean(vr.ready && vr.session);
  const eye = xr ? vr.head : camera.position;
  const direction = xr ? vr.direction : camera.getWorldDirection(runnerDirection);
  const floor = xr ? vr.body.start.y - .23 : capsule.start.y - .26;
  if (nodes.WatchScript && nodes.WatchInscription)
    nodes.WatchScript.visible = gloamCoda || (gloamWatch === 7 && !houses.active && eye.distanceToSquared(nodes.WatchInscription.position) < 3.2 * 3.2);
  runner.follow(eye, direction, floor, started && !book && !dialogueShade.visible && !vr.guard.visible, xr, delta);
  renderer.render(scene, camera);
}
function loop(time, frame) {
  if (runnerView.open && !vr.session) {
    previous = time;
    runner.portrait(renderer, innerWidth / innerHeight);
    // An in-flight room load can be waiting for a presentation frame.
    if (resolveFrame) {
      const ready = resolveFrame;
      resolveFrame = null;
      ready();
    }
    return;
  }
  updatePaintClock(time * .001);
  const interval = time - previous;
  frameReport?.frame(vr.session, time, started && !busy && !book, activePlace(), renderer.info.memory);
  if (
    started &&
    !busy &&
    !book && !pack.root.visible &&
    (!state().ending || pilgrim.progress.excursion) &&
    interval > 0 &&
    interval < 1000 &&
    (vr.session ? vr.session.visibilityState === "visible" : !document.hidden && document.hasFocus())
  ) {
    const key = activePlace();
    secondsByPlace[key] = (secondsByPlace[key] || 0) + interval / 1000;
  }
  if (previous && !busy && !book && !vr.session) adapt(time - previous);
  const delta = Math.min(0.066, Math.max(0, (time - previous) / 1000));
  previous = time;
  if (busy) {
    renderer.clear();
    if (resolveFrame) {
      const ready = resolveFrame;
      resolveFrame = null;
      ready();
    }
    return;
  }
  if (!group) return;
  if (started && !document.hidden && !houses.active && !pilgrim.progress.active) {
    minutes=(minutes+delta*1.5)%1440;
    lightInterval+=delta;
    if(lightInterval>=.25){daylight.apply(minutes);lightInterval=0;}
    if(waterwheel){
      const target=(state().water&1) ? 27 : 0;
      waterwheel.speed+=T.MathUtils.clamp(target-waterwheel.speed,-12*delta,12*delta);
      if(waterwheel.speed>0)waterwheel.wheel.rotateOnAxis(waterwheel.axis,waterwheel.speed*delta*Math.PI/180);
    }
    marketAnimation?.update(delta,daylight.yardNight,vr.session ? vr.head : camera.position,muted);
  }
  if (vr.session) {
    vr.update(frame, delta, book || pack.root.visible || dialogueShade.visible || houses.reading, dialogueShade.visible);
    // A book action can unload the room synchronously from inside the tracked
    // input poll. Yield the frame before the old scene or new targets are used.
    if (busy || !group) return;
  }
  if (pack.root.visible) {
    pack.update(delta,vr);
    renderWorld(delta);
    return;
  }
  if (gloamReader.open) {
    if (vr.session) vr.showSurvey(gloamReader.sheet);
    renderWorld(delta);
    return;
  }
  if (album) {
    if (vr.session) {
      const leaf = album[albumPage];
      vr.caption(leaf.title + "  " + (albumPage + 1) + "/" + album.length, leaf.text,
        "Trigger · Next     Left grip · Previous     Stick · Witness book");
    }
    renderWorld(delta);
    return;
  }
  if(handoffSpawn && !vr.pending)handoffSpawn=null;
  if (pilgrim.progress.active) {
    if (started && pilgrim.room.road && !book && !document.hidden) {
      minutes=(minutes+delta*1.5)%1440;
      lightInterval+=delta;
      if (lightInterval>=.25) {
        daylight.apply(minutes);
        lightInterval=0;
      }
    }
    pilgrimFrame(time,delta);
    sky.position.copy(vr.session ? vr.head : camera.position);
    renderWorld(delta);
    return;
  }
  if(houses.active){
    if (vr.session) shelterAudio.listen(roomAudible());
    shelterAudio.at(vr.ready && vr.session ? vr.head : camera.position);
    if(!vr.session && !houses.reading){const n=Math.max(1,Math.ceil(delta/.016));for(let i=0;i<n;i++)move(delta/n);}
    const at=houses.indoorTarget(vr.session?vr.head:camera.position,vr.session?vr.direction:camera.getWorldDirection(forward));
    const d=houses.active,caption=houses.reading?d.lore:at==="exit"?"E / trigger · Go outside":at==="note"?"E / trigger · Read the record":"";
    $("prompt").textContent=houses.reading?"E / trigger · Close":caption;$("prompt").hidden=!caption;
    if(vr.session)vr.caption(houses.reading?d.objectName:d.name||"A private house",caption);
    renderWorld(delta);return;
  }
  if (walking || visiting) {
    if (visiting && grove.cells.length) grove.update(vr.session ? vr.head : camera.position);
    if (started && dialogueShade.visible) {
      $("prompt").hidden = true;
      if (vr.session) vr.caption($("act").textContent, $("words").textContent, $("gloam-receipt").hidden ? "" : $("gloam-receipt").textContent);
    } else if (started) {
      if (!vr.session) {
        const sub=Math.max(1,Math.ceil(delta/.016));
        for (let i=0;i<sub;i++) move(delta/sub);
      }
      const feet=vr.session ? vr.body.start : capsule.start;
      const atDoor=housePrompt();
      if (visiting) {
        const distance=Math.hypot(visitExit.x-feet.x,visitExit.z-feet.z);
        nearDoor=distance<=2.6 && Math.abs(visitExit.y-feet.y)<2 ? visiting : "";
        const witness = visitWitness();
        focus = witness ? "A_Talk" : "";
        const inscription = looksAtWatchMark(nodes.WatchInscription, 2.8);
        if (inscription) focus = "WatchInscription";
        const hint=inscription ? "E / trigger · Read the gatepost" : witness ? "E / trigger · Talk to " + witness.speaker : nearDoor ? "E / trigger · Return to the highroad" : "Highroad entrance · "+Math.ceil(visitExit.distanceTo(feet))+" m";
        if(!atDoor){$("prompt").textContent=hint; $("prompt").hidden=false;
          if(vr.session) vr.caption(places.get(visiting).title,hint); }
      } else {
        nearDoor=roadDoors.find(([,p])=>Math.hypot(p.x-feet.x,p.z-feet.z)<2.6 && Math.abs(p.y-feet.y)<2)?.[0] || "";
        const dx=roadGoal.x-feet.x, dz=roadGoal.z-feet.z, distance=Math.hypot(dx,dz);
        let compass=["N","NE","E","SE","S","SW","W","NW"][(8+Math.round(Math.atan2(dx,-dz)/(Math.PI/4)))%8];
        const hint=nearDoor ? "E / trigger · Enter "+places.get(nearDoor).title : locationName()+"   ·   "+Math.ceil(distance)+" m "+compass+"   ·   Gold marker";
        if(!atDoor){$("prompt").textContent=hint; $("prompt").hidden=false;
          if (vr.session) vr.caption("Bellwake Highroad",hint); }
        if ((!vr.session || (vr.ready && !vr.pending)) && !busy) {
          if (!outing && distance<1.35 && Math.abs(feet.y-roadGoal.y)<2 && (!vr.session || !vr.guard.visible)) {
            lastDistrict=locationKey();
            roadPosition=null;
            room().then(ok=>{if(ok) welcome();});
            return;
          }
          if(time>=nextRoadSave) {
            const grounded = roadFoot(feet.x, feet.y, feet.z);
            if (grounded) roadPosition = grounded;
            save(true);
            nextRoadSave=time+2000;
          }
        }
      }
    }
    sky.position.copy(vr.session ? vr.head : camera.position);
    renderWorld(delta);
    return;
  }
  if (grove.cells.length) grove.update(vr.session ? vr.head : camera.position);
  if (nodes.HandFork || nodes.HandWhistle) poseFork(time);
  if (instruments.targets.length) {
    for (let i = 0; i < 2; i++) {
      const point = vr.ready && !vr.guard.visible && !dialogueShade.visible && !book && vr.hands[i].valid ? vr.palms[i].position : null;
      const id = instruments.strike(i, point);
      if (id) interact(id, i);
    }
  }
  if (!started) {
    camera.position.set(11 + Math.sin(time * 0.00012) * 1.3, 5.6, 15.8);
    camera.lookAt(-3.5, 2, -3);
  } else if (dialogueShade.visible) {
    if (!vr.session) updateCamera();
  } else if (!book) {
    if (!vr.session) {
      const sub = Math.ceil(delta / 0.016);
      for (let i = 0; i < sub; i++) move(delta / sub);
    }
    accum += delta;
    if (accum >= 0.08) {
      pick();
      accum = 0;
    }
    if (time > speechEnd) $("speech").hidden = true;
    const fight = state().room === 4 && state().challenged && !state().solved;
    $("clock").hidden = !fight;
    if (fight) {
      timer -= delta;
      $("clock").textContent =
        state().keys[state().called] +
        "   ·   " +
        Math.ceil(timer) +
        "s   ·   " +
        state().hearts +
        " breaths";
      if (timer <= 0) interact("Toll");
    }
    if (fight && nodes.HushWave) nodes.HushWave.scale.setScalar(1 + 12 * (1 - Math.min(1, timer / 24)));
    if (nodes.GreatBell) nodes.GreatBell.rotation.z = Math.sin(time * 0.0018) * (fight ? 0.12 : 0.017);
  }
  if (guide?.body.visible && !book) flyGuide(delta, time / 1000);
  if (works.active && motionLeft > 0) {
    motionLeft = Math.max(0, motionLeft-delta);
    animateWorks(motionLeft === 0 ? 1 : 1-Math.exp(-delta*8), delta);
  }
  if (passage.active && movingTrail) {
    const t = Math.max(0, (time - trailTime) / 90),
      leg = Math.floor(t);
    if (leg < movingTrail.length) {
      const a = leg === 0 ? trailStart : chartPoint(fromTile, movingTrail.charCodeAt(leg - 1) - 65);
      nodes.Pawn.position.lerpVectors(a, chartPoint(toTile, movingTrail.charCodeAt(leg) - 65), t - leg);
    } else {
      chartPoint(nodes.Pawn.position, passage.piece.p);
      movingTrail = null;
    }
  }
  if (ring) {
    let age = (time - ringTime) / 1000;
    if (state().room === 2) ring.rotation.y = initialAngle + Math.PI * 0.5 * Math.min(1, age * 2);
    else ring.rotation.z = Math.sin(age * 15) * 0.32 * Math.exp(-age * 4);
    if (works.active) ring.rotation.z += initialAngle;
    if (age > 1.4) {
      if (works.active) ring.rotation.z = initialAngle;
      ring = null;
    }
  }
  if (nodes.KeeperMask) {
    const s=state(), calling=s.challenged && !s.solved;
    const call=calling ? s.called : -1;
    const urgency=calling ? 1-Math.min(1, timer/24) : 0;
    const mix=Math.min(1,delta*5), mask=nodes.KeeperMask;
    const side=call===0 ? -1 : call===2 ? 1 : 0;
    mask.rotation.y=T.MathUtils.lerp(mask.rotation.y,side*1.02,mix);
    mask.rotation.x=T.MathUtils.lerp(mask.rotation.x,s.solved ? .22 : call===1 ? -.18 : 0,mix);
    for (let i=0;i<2;i++) {
      const wing=i===0 ? nodes.KeeperLeft : nodes.KeeperRight, sign=i===0 ? -1 : 1;
      const angle=calling && (side===sign || !side) ? (side===0 ? .52 : 1.07)+urgency*.16 : s.solved ? -.17 : .055;
      wing.rotation.z=T.MathUtils.lerp(wing.rotation.z,sign*angle,mix);
    }
    nodes.KeeperLamp.visible=calling || s.solved;
    for(let i=0;i<3;i++) nodes[keeperCues[i]].visible=keeperFlash>time && keeperPitch===i;
  }
  if (nodes.SpeakerHead) {
    const head = nodes.SpeakerHead,
      viewer = vr.session ? vr.head : camera.position;
    look.copy(viewer).sub(head.position);
    const turn = look.lengthSq() < 72 ? T.MathUtils.clamp(Math.atan2(look.x, look.z), -0.56, 0.56) : 0;
    head.rotation.y = T.MathUtils.lerp(head.rotation.y, turn, Math.min(1, delta * 5));
    const remain = Math.max(0, (gestureEnd - time) / 1000),
      amount = Math.min(1, remain) * Math.min(1, (3 - remain) * 4);
    nodes.SpeakerArm.rotation.x =
      0.032 * Math.sin(time * 0.0016) + amount * (0.28 + 0.085 * Math.sin(time * 0.005));
  }
  if (nodes.Familiar) nodes.Familiar.rotation.y = Math.sin(time * 0.00085) * 0.14;
  const atDoor=housePrompt();
  if (vr.session && !atDoor) {
    const text = book
      ? journalText[journalPage]
      : observation?.call ? listeningHint()
      : !$("speech").hidden
        ? $("words").textContent
        : focus
          ? nodes["Hit_" + focus.slice(2)] ? "Strike with either palm or press a trigger." : "Press a trigger to interact."
          : !$("clock").hidden
            ? $("clock").textContent
            : "";
    const title = book
      ? "Witness book   ·   " + (journalPage + 1) + "/" + journalText.length
      : observation?.call ? observation.label
      : !$("speech").hidden
        ? $("act").textContent
        : focus
          ? label(focus)
          : "The keeper calls";
    if (book && surveyImage && journalPage === ((optionalVisitLabel() || earnedRelics(pilgrim)) ? journalText.length-1 : 0)) vr.showSurvey($("survey"));
    else if (book && illustratedPages[journalPage]) {
      const image = illustratedPages[journalPage];
      if (!image.hasAttribute("src")) image.src = assetURL("letters", image.dataset.illustration, "image/jpeg");
      if (image.naturalWidth) vr.showSurvey(image);
      else vr.caption(title, text);
    }
    else {
      const footer = book && gloamWatch ? "Right grip · The Gloam Watch" :
        dialogueShade.visible && !$("gloam-receipt").hidden ? $("gloam-receipt").textContent : "";
      vr.caption(title, text, footer);
    }
  }
  sky.position.copy(vr.session ? vr.head : camera.position);
  renderWorld(delta);
}
if (__TEST__)
  window.bellProbe = () => ({
    pack: pack.root.visible ? {index:pack.index, selected:pack.selected?.entry.name, captionUpdates:pack.caption.material.map.version, turning:!!pack.flip, pages:pack.pages.length, held:pack.held?.entry.name || null,
      inPalm:!!pack.held && !pack.desktop && pack.held.mesh.parent===vr.palms[pack.hand] && pack.held.mesh.position.y>.06,
      names:pack.items.map(s=>s.entry.name), dynamic:pack.items.filter(s=>s.dynamic).length,
      screen:pack.items.map(s=>pack.page.localToWorld(s.pos.clone()).project(camera).toArray()),
      targets:pack.items.map(s=>pack.page.localToWorld(s.pos.clone()).toArray()),
      tabs:pack.buttons.map(b=>b.getWorldPosition(new T.Vector3()).toArray())} : null,
    shelterSound: shelterAudio.clip, shelterVoice: !!shelterAudio.voice, shelterPlaying: !!shelterAudio.voice && !shelterAudio.voice.paused, scoreVolume: music?.volume, shelterGain: shelterAudio.voice?.volume,
    gloamWatch, gloamCoda, watchlight: !!runner.lamp?.visible, watchScript: !!nodes.WatchScript?.visible,
    watchMark: nodes.WatchInscription?.position.toArray(),
    number,
    pilgrimage:pilgrim.progress.active?{...pilgrim.progress,title:pilgrim.volume.title,kind:pilgrim.room.kind,aim:pilgrimFocus,targets:pilgrimSet.targets.concat(pilgrimSet.plates||[]).map(t=>({type:t.type,index:t.index,position:t.p.toArray(),label:t.label}))}:null,
    altarSculpture: pilgrimSet.fixture && pilgrimSet.fixture.name === pilgrim.volume.id
      ? { id: pilgrimSet.fixture.name, triangles: pilgrimSet.fixture.geometry.index.count / 3,
          position: pilgrimSet.fixture.position.toArray(),
          sharesPaint: pilgrimSet.fixture.material === pilgrimSet.material }
      : null,
    gpu: { ...renderer.info.memory, programs: renderer.info.programs.length },
    countryVisible: !!nodes.Surroundings?.visible,
    geometryLimit:(()=>{const geometries=new Set();scene.traverse(o=>{if(o.geometry)geometries.add(o.geometry)});return geometries.size})(),
    wheelSpeed:waterwheel?.speed, wheelAngle:waterwheel?.wheel.quaternion.toArray(),
    skyNight:daylight.night.value, minutes, millAngle:nodes.MillSails?.quaternion.toArray(),
    yardFowl:nodes.MarshHenFar ? ["MarshHen","ReedHen"].map(key=>({
      near:nodes[key].visible, far:nodes[key+"Far"].visible,
      body:nodes[key].getWorldPosition(new T.Vector3()).toArray(),
      distant:nodes[key+"Far"].getWorldPosition(new T.Vector3()).toArray()
    })) : null,
    recentTones: recentTones.slice(),
    instruments: Object.fromEntries(instruments.targets.map(t => [t.id, {centre:t.centre.toArray(),radius:t.radius}])),
    handPositions: vr.palms?.map(p => p.position.toArray()),
    playhouse: nodes.PuppetArm0 ? {
      figures: [0,1,2].filter(i=>nodes["Figure"+i].visible),
      places: [0,1,2].filter(i=>nodes["Place"+i].visible),
      props: [0,1,2].filter(i=>nodes["Prop"+i].visible),
      lamps: [0,1,2,3].filter(i=>nodes["LitShell"+i].visible).length,
      gesture: ring?.name
    } : null,
    threads: fixtures.filter(f=>f.v.node.startsWith("Thread") && f.obj.visible).map(f=>f.v.node).sort(),
    meal: nodes.ServedTable ? { served: nodes.ServedTable.visible, crew: nodes.MessCrew.visible, lamp: nodes.KitchenLamp.visible } : null,
    retiredAlive: retired?.filter((ref) => ref.deref()).length || 0,
    trees: tree ? 1 : 0,
    music: music ? 1 : 0,
    musicTheme,
    musicGeneration,
    effects: effects.size,
    sets: group && scene.children.includes(group) ? 1 : 0,
    secondsByPlace: { ...secondsByPlace },
    room: state().room,
    district: visiting || (walking ? "Highroad" : locationKey()),
    visiting, nearDoor, house:houses.active?.name, insideHouse:!!houses.active, houseReading:houses.reading, houseTarget:houseTarget?.name,
    road:walking ? {to:locationKey(), from:lastDistrict, target:roadGoal?.toArray()} : null,
    dialogue: dialogueShade.visible,
    roadBook: !!nodes.RoadBook?.visible,
    dedication: !!nodes.NightRoll?.visible,
    works: works.active ? { ...works.progress, signals: { ...works.signals } } : null,
    passage:
      passage.active && passage.book
        ? { ...passage.progress, hint: passage.piece.hint, win: passage.piece.win }
        : null,
    grove: grove.cells.map(c=>[c.near.visible,c.far.visible]),
    forestAudio: forestCall.audio ? {playing:!forestCall.audio.paused,position:forestCall.pan.positionX.value} : null,
    sight: observation
      ? { target: nodes[observation.sight].position.toArray(), linedUp: bearingClear() }
      : null,
    guide: guide?.body.visible ? { cells: guide.cells, pos: guide.body.position.toArray() } : null,
    press: nodes.MirrorFork ? {
      angles: Object.fromEntries(fixtures.filter(f=>f.v.kind==="tilt" || f.v.kind==="turn").map(f=>{
        const axis=f.v.kind==="turn"?"y":"z";
        return [f.v.node,Math.round((f.obj.rotation[axis]-f.rot[axis])*180/Math.PI)];
      })),
      light: fixtures.filter(f=>f.v.node.startsWith("LightPath") && f.obj.visible).map(f=>f.v.node).sort(),
      prints: fixtures.filter(f=>f.v.node.startsWith("Print") && f.obj.visible).map(f=>f.v.node).sort()
    } : null,
    keeper: nodes.KeeperMask ? {yaw:nodes.KeeperMask.rotation.y, nod:nodes.KeeperMask.rotation.x,
      left:nodes.KeeperLeft.rotation.z, right:nodes.KeeperRight.rotation.z, lamp:nodes.KeeperLamp.visible,
      verse:works.signals.dawnStep,lit:[0,1,2].filter(i=>nodes["KeeperCue"+i].visible)} : null,
    pilotCall: replyName,
    pilots: nodes.Roost0 ? fixtures.filter(f=>f.flight).map(f=>({visible:f.obj.visible, position:f.obj.position.toArray(),target:nodes["Roost"+works.signals.birdAt].position.toArray(),wing:f.flight.wings[0].rotation.z})) : null,
    vrMap: !!vr.mapMode,
    vrContact: !!(vr.mapMode && vr.mapInk.image?.dataset?.illustration === "ContactSheet"),
    vrPortrait: !!(vr.mapMode && vr.mapInk.image?.dataset?.illustration === "Tavi"),
    sheetAllocated: !!vr.mapInk,
    fixturePasses, motionLeft,
    handFork: nodes.HandFork?.visible ? nodes.HandFork.position.toArray() : null,
    uncovered: uncoveredFind && nodes[uncoveredFind]?.visible ? uncoveredFind : null,
    machinery: Object.fromEntries(
      fixtures
        .filter((f) => f.v.kind === "slide" || f.v.node === "Drum" || f.v.node === "Heddle0")
        .map((f) => [
          f.v.node,
          { position: f.obj.position.toArray(), visible: f.obj.visible, turn: f.obj.rotation.y },
        ]),
    ),
    vessel: nodes.Linnet?.position.toArray(),
    crew: nodes.CrewAshore?.visible,
    focus,
    busy,
    started,
    leaves,
    ending: state().ending,
    yaw,
    pitch,
    feet: capsule.start.toArray(),
    markers: Object.fromEntries(markers.map((m) => [m.name, m.position.toArray()])),
    vr: !!vr.ready,
    vrHead: vr.head.toArray(),
    vrForward: vr.direction.toArray(),
    palms: vr.hands.map((h) => h.valid),
    planted: vr.hands.map((h) => h.contact),
    releaseVelocity: vr.velocity.toArray(),
    headObstructed: vr.guard.visible,
    ratio: renderer.getPixelRatio(),
    calls: renderer.info.render.calls,
    tris: renderer.info.render.triangles,
    timer,
    book,
    journalPage,
    journalCaption: book ? journalText[journalPage] : "",
  });
if (__TEST__) {
  window.bellTestHighroad = async () => { lastDistrict=locationKey(); visiting=null; outing=true; await room(); };
  window.bellDoors = () => houses.addresses.map(d=>({point:d.point,normal:d.normal,name:d.name,openSpace:d.openSpace}));
  window.bellGround = (x,y,z) => roadFoot(x,y,z,1.6,5);
  window.bellSetClock = t => {minutes=t;daylight.apply(minutes);};
  window.bellStand = (feet, facing, tilt) => {
    capsule.start.set(...feet).y+=.26; capsule.end.set(...feet).y+=1.4;
    vy=0; yaw=facing; pitch=tilt; updateCamera();
  };
}
if (__TEST__)
  window.bellTravel = async (index) => {
    if (busy) throw Error("Travel already in progress");
    lastDistrict=null; roadPosition=null; visiting=null; outing=false;
    pilgrim.progress.active=false;
  pilgrim.progress.excursion=false;
    const expansion = index - graph.rooms.length;
    const chamber = expansion - data.regions.length;
    const early = data.works.rooms[chamber]?.early, prologue = data.works.rooms[chamber]?.prologue, middle=data.works.rooms[chamber]?.middle;
    const homeRoom = data.works.rooms[chamber]?.homeRoom;
    const base = chamber >= 0 ? (homeRoom || (prologue ? 0 : middle ? 2 : early ? 1 : 3)) : expansion >= 0 ? expansion : index;
    const target = graph.states.findIndex(
      (s) => s.room === base && (prologue ? !s.commissioned : expansion < 0 || s.commissioned) && (chamber < 0 || homeRoom || prologue || middle || early || s.solved),
    );
    if (target < 0 || chamber >= data.works.rooms.length) throw Error("Unknown district");
    number = target;
    passage = new Passage(data.regions, null, base, 0);
    passage.progress.active = expansion >= 0 && chamber < 0;
    works = new Underworks(data.works, { active: chamber >= 0, chamber }, true);
    await room();
  };
renderer.setAnimationLoop(loop);
room()
  .then((loaded) => {
    if (!loaded) return;
    $("start").disabled = $("vr").disabled = false;
    $("start").textContent = number || works.active || works.signals.paperAct ? "Continue journey" : "Begin journey";
  })
  .catch(fail);
