// Compare the shipped archive acceleration data with Three's source-mesh collisions.
// Run from anywhere with node Tools/bellwake/web/test_pilgrim_collision.mjs.
import assert from "node:assert/strict";
import fs from "node:fs";
import { pathToFileURL } from "node:url";
import { gunzipSync } from "node:zlib";
import { BufferGeometry, Float32BufferAttribute, Mesh, Ray, Sphere, Triangle, Vector3 } from "three";
import { Capsule } from "three/examples/jsm/math/Capsule.js";
import { Octree } from "three/examples/jsm/math/Octree.js";
import { PilgrimCollision } from "./pilgrim_collision.js";
import { separateBody } from "./collision.js";

const index = process.argv[2] ? pathToFileURL(process.argv[2]) : new URL("../../../Play/index.html", import.meta.url);
const play = new URL(".", index);
const html = fs.readFileSync(index, "utf8");
const marker = "window.BELLWAKE=";
const start = html.indexOf(marker) + marker.length;
const manifest = JSON.parse(html.slice(start, html.indexOf("</script>", start)).trim().replace(/;$/, ""));

function rest(tree, x, y, z) {
  const body = new Capsule(new Vector3(x,y+.24,z), new Vector3(x,y+1.44,z), .24);
  for (let i = 0; i < 7; ++i) {
    body.translate(new Vector3(0,-.012,0));
    const contact = tree.capsuleIntersect(body);
    if (contact) separateBody(body, contact, true);
  }
  return body.start;
}

let queries = 0;
for (const [id, asset] of Object.entries(manifest.pilgrimCollision)) {
  const room = JSON.parse(gunzipSync(fs.readFileSync(new URL(manifest.pilgrimRooms[id], play))));
  const mesh = new BufferGeometry();
  mesh.setAttribute("position", new Float32BufferAttribute(room.collision.pos, 3));
  mesh.setIndex(room.collision.indices);
  const old = new Octree().fromGraphNode(new Mesh(mesh, null));
  const bytes = gunzipSync(fs.readFileSync(new URL(asset, play)));
  const actual = new PilgrimCollision(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), room.collision);
  const face = new Triangle();
  const direction = new Vector3();
  const centre = new Vector3();
  const read = (v, i) => v.fromBufferAttribute(mesh.attributes.position, mesh.index.getX(i));
  const step = 3 * Math.max(1, Math.floor(mesh.index.count / (3 * 120)));
  for (let i = 0; i < mesh.index.count; i += step) {
    read(face.a, i); read(face.b, i + 1); read(face.c, i + 2);
    face.getMidpoint(centre); face.getNormal(direction);
    if (!direction.lengthSq()) continue;
    const ray = new Ray(centre.clone().addScaledVector(direction, .63), direction.clone().negate());
    const hit = actual.rayIntersect(ray), expected = old.rayIntersect(ray);
    assert.equal(!!hit, !!expected, id + " ray hit");
    if (hit) {
      assert(hit.distance === expected.distance && hit.position.equals(expected.position)
        && hit.triangle.equals(expected.triangle), id + " ray contact");
    }
    const palm = new Sphere(centre.clone().addScaledVector(direction, .11), .18);
    const touch = actual.sphereIntersect(palm), expectedTouch = old.sphereIntersect(palm);
    assert.equal(!!touch, !!expectedTouch, id + " sphere hit");
    if (touch)
      assert(touch.depth === expectedTouch.depth && touch.normal.equals(expectedTouch.normal), id + " palm contact");
    if (direction.y > .65)
      assert(rest(actual, centre.x, centre.y, centre.z).equals(rest(old, centre.x, centre.y, centre.z)), id + " feet");
    queries++;
  }
  if (id === "snowVault3") {
    // Reordering neighboring faces at these two rail posts previously displaced
    // a standing player by almost one metre. Both points must stay on the bridge.
    for (const x of [-14, -13]) {
      const foot = rest(actual, x, 2.61, -11);
      assert(foot.y > 2.83 && foot.y < 2.87);
      assert(foot.equals(rest(old, x, 2.61, -11)));
    }
  }
  actual.clear();
  assert.equal(actual.words, null);
  assert.equal(actual.faces, null);
  mesh.dispose();
}
console.log(`Matched ${queries} source-mesh samples across ${Object.keys(manifest.pilgrimCollision).length} streamed environments.`);
