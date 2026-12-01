import * as T from "three";

const centres = [[-.106,.065],[.106,.065],[-.106,-.065],[.106,-.065]];
const tabs = [[-.203,-.148],[.203,-.148]];
function geometry(part) {
  const mesh = new T.BufferGeometry();
  mesh.setAttribute("position",new T.Float32BufferAttribute(part.pos,3));
  mesh.setAttribute("uv",new T.Float32BufferAttribute(part.uv,2));
  mesh.setAttribute("color",new T.Float32BufferAttribute(part.light.flatMap(v=>[v,v,v]),3));
  mesh.setIndex(part.indices);
  mesh.computeVertexNormals();
  return mesh;
}
function lettering(width,height) {
  const canvas=document.createElement("canvas");
  canvas.width=768;canvas.height=64;
  const map=new T.CanvasTexture(canvas);
  map.colorSpace=T.SRGBColorSpace;
  const mesh=new T.Mesh(new T.PlaneGeometry(width,height),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}));
  mesh.write=text=>{
    const c=canvas.getContext("2d");c.clearRect(0,0,768,64);
    c.textAlign="center";c.fillStyle="#ffedb9";c.font="bold 44px Georgia";
    c.shadowColor="#27190e";c.shadowBlur=3;c.fillText(text,384,47,748);map.needsUpdate=true;
  };
  return mesh;
}
export class BarkCase {
  constructor(scene,parts,texture,relic) {
    this.scene=scene;this.parts=parts;this.texture=texture;this.relic=relic;
    this.root=new T.Group();this.page=new T.Group();this.root.add(this.page);
    this.root.visible=false;scene.add(this.root);
    this.vec=new T.Vector3();this.ray=new T.Raycaster();
    this.pressed=[false,false];this.items=[];this.version=0;
  }
  init() {
    if (this.models) return;
    this.models=new Map(this.parts.map(p=>[p.name,geometry(p)]));
    this.material=new T.MeshBasicMaterial({map:this.texture("case"),vertexColors:true,side:T.DoubleSide});
    this.page.add(new T.Mesh(this.models.get("Tray"),this.material));
    this.buttons=tabs.map(([x,y],i)=>{
      const arrow=new T.Mesh(this.models.get("Arrow"),this.material);
      arrow.position.set(x,y,.002);arrow.rotation.z=i?0:Math.PI;
      this.page.add(arrow);return arrow;
    });
    this.title=lettering(.34,.026);this.title.position.set(0,.149,.009);this.page.add(this.title);
    this.caption=lettering(.34,.026);this.caption.position.set(0,-.146,.014);this.page.add(this.caption);
  }
  open(eye,direction,pages,desktop,aspect) {
    this.init();this.pages=pages;this.desktop=desktop;
    const yaw=Math.atan2(-direction.x,-direction.z);
    const forward=new T.Vector3(-Math.sin(yaw),0,-Math.cos(yaw));
    this.root.position.copy(eye).addScaledVector(forward,desktop ? .54 : .42);
    this.root.position.y-=desktop?0:.15;
    this.root.rotation.set(desktop?0:-.23,yaw,0,"YXZ");
    this.root.scale.setScalar(desktop?Math.min(1.38,1.66*aspect):1);
    this.root.visible=true;this.pressed=[true,true];this.flip=null;this.show(0);
  }
  close() {
    this.release();this.clearPage();this.root.visible=false;this.flip=null;this.version++;
  }
  clearPage() {
    for(const slot of this.items) {
      this.page.remove(slot.mesh);
      if(slot.dynamic) slot.mesh.geometry.dispose();
    }
    this.items=[];
  }
  turn(step) {
    this.release();
    const from = this.flip ? this.flip.to : this.index;
    if (this.flip && !this.flip.swapped) this.show(from);
    this.flip = {to:(from+step+this.pages.length)%this.pages.length,step,time:0,swapped:false};
  }
  show(index) {
    this.release();this.clearPage();
    const version=++this.version;
    this.index=(index+this.pages.length)%this.pages.length;
    this.page.rotation.y=0;
    const [title,entries]=this.pages[this.index];
    this.title.write(title);this.defaultCaption=(this.index+1)+" / "+this.pages.length+"   ·   "+(this.desktop?"Select an item":"Grip to lift");
    this.caption.write(this.defaultCaption);
    entries.forEach((entry,i)=>{
      if(!entry)return;
      const [x,y]=centres[i];
      const mesh=new T.Mesh(this.models.get(entry.model||"Coin"),this.material);
      mesh.position.set(x,y+.002,-.006);mesh.rotation.x=entry.model==="Coin"?.96:-.18;
      const slot={entry,mesh,pos:mesh.position.clone(),rot:mesh.quaternion.clone(),dynamic:false};
      this.items.push(slot);this.page.add(mesh);
      if(entry.relic!==undefined){
        this.relic(entry.relic).then(part=>{
          if(this.version!==version)return;
          const g=geometry(part);g.center();g.computeBoundingBox();
          const size=g.boundingBox.getSize(new T.Vector3());
          const scale=.078/Math.max(size.x,size.y,size.z);g.scale(scale,scale,scale);
          this.relicPaint ||= new T.MeshBasicMaterial({map:this.texture("relic"),vertexColors:true,side:T.DoubleSide});
          mesh.geometry=g;mesh.material=this.relicPaint;slot.dynamic=true;
        }).catch(()=>{ /* The earned relic stays selectable as a stamped token. */ });
      }
    });
  }
  release() {
    if(!this.held)return;
    const {mesh,pos,rot}=this.held;
    this.page.add(mesh);mesh.position.copy(pos);mesh.quaternion.copy(rot);
    this.held=null;this.caption.write(this.defaultCaption);
  }
  take(slot,hand) {
    this.release();this.held=slot;this.hand=hand;
    this.caption.write(slot.entry.name + (slot.entry.action ? "  ·  "+(this.desktop?"E":"Trigger")+" to "+slot.entry.action : ""));
  }
  pointer(camera,x,y) {
    if(this.held){this.release();return;}
    this.ray.setFromCamera({x,y},camera);
    // Hit the plane of the slot openings so thin pieces are easy to lift.
    this.page.updateWorldMatrix(true,false);
    const normal=new T.Vector3(0,0,1).transformDirection(this.page.matrixWorld);
    const plane=new T.Plane().setFromNormalAndCoplanarPoint(normal,this.page.getWorldPosition(this.vec));
    if(!this.ray.ray.intersectPlane(plane,this.vec))return;
    this.page.worldToLocal(this.vec);this.hit(this.vec,-1);
  }
  hit(p,hand) {
    if(this.flip || Math.abs(p.z)>.072)return;
    for(let i=0;i<2;i++)if(Math.hypot(p.x-tabs[i][0],p.y-tabs[i][1])<.044){
      this.turn(i?1:-1);return;
    }
    for(const slot of this.items)if(Math.abs(p.x-slot.pos.x)<.083 && Math.abs(p.y-slot.pos.y)<.05){
      this.take(slot,hand);return;
    }
  }
  update(dt,vr) {
    if (this.flip) {
      const flip=this.flip;
      flip.time=Math.min(1,flip.time+dt/.36);
      const t=flip.time*flip.time*(3-2*flip.time);
      if (t>=.5 && !flip.swapped) { this.show(flip.to); flip.swapped=true; }
      this.page.rotation.y=flip.step*Math.PI*(flip.swapped ? t-1 : t);
      if (flip.time===1) this.flip=null;
    }
    if(this.desktop){
      if(this.held){
        this.held.mesh.position.z=T.MathUtils.damp(this.held.mesh.position.z,.102,14,dt);
        this.held.mesh.rotation.y+=dt*.82;
      }
      return;
    }
    for(let i=0;i<2;i++){
      const side=i?"right":"left";
      let source;
      for(const input of vr.session.inputSources) if(input.handedness===side) source=input;
      const down=!!(vr.hands[i].valid && !vr.guard.visible && source?.gamepad?.buttons[1]?.pressed);
      if(this.held && this.hand===i){
        if(!down)this.release();
        else if(this.held.mesh.parent!==vr.palms[i]) {
          vr.palms[i].add(this.held.mesh);
          // Keep the miniature above the painted mitten, between thumb and fingers.
          this.held.mesh.position.set(i ? -.038 : .038,.073,-.052);
          this.held.mesh.rotation.set(-.27,0,i ? -.12 : .12);
        }
      } else if(!this.held && down && !this.pressed[i]){
        vr.palms[i].getWorldPosition(this.vec);this.page.worldToLocal(this.vec);this.hit(this.vec,i);
      }
      this.pressed[i]=down;
    }
  }
}
