import * as T from "three";

export class Bellrunner {
  constructor(world, load, wearsWatchlight) {
    this.wearsWatchlight = wearsWatchlight;
    this.world = world;
    this.load = load;
    this.showcase = new T.Scene();
    this.showcase.background = new T.Color(0x192e32);
    this.camera = new T.PerspectiveCamera(31, 1, .02, 20);
    const key = new T.DirectionalLight(0xffdda9, 2.1);
    key.position.set(-2, 3, 3);
    const rim = new T.DirectionalLight(0xadc8ff, 1.5);
    rim.position.set(2, 1, -2);
    this.showcase.add(key, rim, new T.HemisphereLight(0xfbf1d5, 0x8b8482, 1.55));
    this.bounds = new T.Box3();
    this.size = new T.Vector3();
    this.aim = new T.Vector3();
    this.heading = new T.Vector3();
    this.last = new T.Vector3();
    this.stride = 0;
    this.swing = 0;
    this.angle = .27;
  }

  ready() {
    if (!this.loading) {
      this.loading = this.load("BellrunnerPreview").then(model => {
        this.body = model;
        this.figure = model.clone(true);
        this.figure.rotation.y = this.angle;
        this.world.add(this.body);
        this.showcase.add(this.figure);
        this.lamp = model.getObjectByName("Watchlight");
        this.showcaseLamp = this.figure.getObjectByName("Watchlight");
        this.setWatchlight(this.wearsWatchlight);
        this.bounds.setFromObject(this.figure);
        this.bounds.getSize(this.size);
        this.bounds.getCenter(this.aim);
        model.getObjectByName("RunnerHead").visible = false;
        this.restingArms = ["LeftArm", "RightArm", "LeftPalm", "RightPalm"].map(name => model.getObjectByName(name));
        this.boots = ["LeftBoot", "RightBoot"].map(name => {
          const mesh = model.getObjectByName(name);
          return { mesh, rest: mesh.rotation.x };
        });
        this.body.visible = false;
      }).catch(error => {
        this.loading = null;
        throw error;
      });
    }
    return this.loading;
  }

  setWatchlight(worn) {
    this.wearsWatchlight = worn;
    if (this.lamp) this.lamp.visible = worn;
    if (this.showcaseLamp) this.showcaseLamp.visible = worn;
  }

  turn(radians) {
    this.angle += radians;
    if (this.figure) this.figure.rotation.y = this.angle;
  }

  portrait(renderer, aspect) {
    if (this.figure) {
      this.camera.aspect = aspect;
      this.camera.updateProjectionMatrix();
      const radius = Math.max(this.size.y * .69, Math.hypot(this.size.x, this.size.z) * .52 / aspect);
      const distance = radius / Math.tan(T.MathUtils.degToRad(this.camera.fov * .5));
      this.camera.position.set(0, this.aim.y + distance * .08, this.aim.z + distance + this.size.z * .3);
      this.camera.lookAt(0, this.aim.y, this.aim.z);
    }
    renderer.render(this.showcase, this.camera);
  }

  follow(eye, direction, floor, visible, tracked, dt) {
    if (!this.body) return;
    const height = Math.max(.12, eye.y - floor);
    const body = this.body;
    const travel = Math.hypot(eye.x - this.last.x, eye.z - this.last.z);
    this.last.copy(eye);
    const step = visible && travel < .55 ? Math.min(travel, .28) : 0;
    this.stride += step * 7;
    const speed = dt > 0 ? Math.min(1, step / dt * .65) : 0;
    this.swing = T.MathUtils.damp(this.swing, speed * .30, 12, dt);
    this.boots.forEach(({ mesh, rest }, i) => {
      mesh.rotation.x = rest + (i ? -1 : 1) * this.swing * Math.sin(this.stride);
    });
    body.visible = visible;
    if (!visible) return;
    if (tracked !== this.tracked) {
      for (const arm of this.restingArms) arm.visible = !tracked;
      this.tracked = tracked;
    }
    this.heading.set(direction.x, 0, direction.z);
    if (this.heading.lengthSq() > .012) body.rotation.y = Math.atan2(direction.x, direction.z);
    // Keep the boots at floor height and the collar below even a crouching headset.
    body.scale.setScalar(Math.min(2.2, height / (this.size.y * .84)));
    const back = .065 * body.scale.x;
    body.position.set(eye.x - Math.sin(body.rotation.y) * back, floor, eye.z - Math.cos(body.rotation.y) * back);
  }
}
