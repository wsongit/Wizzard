import { Box3, Triangle } from "three";
import { Octree } from "three/examples/jsm/math/Octree.js";

// The same Blender surface can resolve overlapping contacts differently if its faces
// arrive in a different order. Store Three's original octants and triangle order.
const magic = 0x3154434f; // OCT1
const headerBytes = 56;

export function bakePilgrimCollision(mesh) {
  class IndexedOctree extends Octree {
    build() {
      this.triangles.forEach((t, i) => { t.bakeIndex = i; });
      super.build();
    }
  }
  const tree = new IndexedOctree().fromGraphNode(mesh);
  const words = [];
  function write(node) {
    if (node.triangles.length) {
      words.push(node.triangles.length);
      for (const t of node.triangles) words.push(t.bakeIndex);
      return;
    }
    const start = words.length;
    words.push(0, 0);
    let mask = 0;
    for (const child of node.subTrees) {
      const min = node.box.min, c = child.box.min;
      const octant = (c.x > min.x ? 4 : 0) + (c.y > min.y ? 2 : 0) + (c.z > min.z ? 1 : 0);
      mask |= 1 << octant;
      write(child);
    }
    words[start] = -mask;
    words[start + 1] = words.length - start;
  }
  write(tree);
  const buffer = new ArrayBuffer(headerBytes + 4 * words.length);
  new Uint32Array(buffer, 0, 2).set([magic, mesh.geometry.index.count / 3]);
  const bounds = new Float64Array(buffer, 8, 6);
  tree.box.min.toArray(bounds, 0);
  tree.box.max.toArray(bounds, 3);
  new Int32Array(buffer, headerBytes).set(words);
  return new Uint8Array(buffer);
}

export class PilgrimCollision extends Octree {
  constructor(buffer, collision) {
    super();
    const header = new Uint32Array(buffer, 0, 2);
    if (header[0] !== magic || header[1] * 3 !== collision.indices.length)
      throw Error("Chapter collision mesh and tree differ");
    const bounds = new Float64Array(buffer, 8, 6);
    this.bounds.min.fromArray(bounds);
    this.bounds.max.fromArray(bounds, 3);
    this.words = new Int32Array(buffer, headerBytes);
    this.points = new Float32Array(collision.pos);
    this.indices = new Uint32Array(collision.indices);
    this.faces = new Array(header[1]);
    this.seen = new Uint32Array(header[1]);
    this.query = 0;
    this.testBox = new Box3();
  }
  collect(shape, out) {
    if (++this.query > 0xffffffff) {
      this.seen.fill(0);
      this.query = 1;
    }
    const { min, max } = this.bounds;
    this.visit(shape, out, 0, min.x, min.y, min.z, max.x, max.y, max.z);
  }
  visit(shape, out, pos, x, y, z, xx, yy, zz) {
    const nodes = this.words, count = nodes[pos];
    if (count >= 0) {
      for (let j = pos + 1; j <= pos + count; j++) {
        const i = nodes[j];
        if (this.seen[i] === this.query) continue;
        this.seen[i] = this.query;
        let t = this.faces[i];
        if (!t) {
          t = this.faces[i] = new Triangle();
          const start = i * 3;
          t.a.fromArray(this.points, 3 * this.indices[start]);
          t.b.fromArray(this.points, 3 * this.indices[start + 1]);
          t.c.fromArray(this.points, 3 * this.indices[start + 2]);
        }
        out.push(t);
      }
      return;
    }
    const dx = (xx - x) * .5, dy = (yy - y) * .5, dz = (zz - z) * .5;
    let child = pos + 2;
    for (let octant = 0; octant < 8; octant++) {
      if (!(-count & (1 << octant))) continue;
      const a = x + ((octant & 4) ? dx : 0);
      const b = y + ((octant & 2) ? dy : 0);
      const c = z + ((octant & 1) ? dz : 0);
      const box = this.testBox;
      box.min.set(a, b, c);
      box.max.set(a + dx, b + dy, c + dz);
      if (shape.intersectsBox(box)) this.visit(shape, out, child, a, b, c, a + dx, b + dy, c + dz);
      child += nodes[child] < 0 ? nodes[child + 1] : nodes[child] + 1;
    }
  }
  getRayTriangles(ray, out) { this.collect(ray, out); }
  getSphereTriangles(sphere, out) { this.collect(sphere, out); }
  getCapsuleTriangles(capsule, out) { this.collect(capsule, out); }
  rayBlocked(ray, limit) {
    const hit = this.rayIntersect(ray);
    return !!hit && hit.distance < limit;
  }
  clear() {
    super.clear();
    this.faces = this.points = this.indices = this.seen = this.words = null;
  }
}
