import * as T from "three";


const up = new T.Vector3(0,1,0);
const localTurn = new T.Quaternion();
const position = o => o.getWorldPosition(new T.Vector3());
const restRotation = o => o.getWorldQuaternion(new T.Quaternion());
const smooth = (x,a,b) => T.MathUtils.smoothstep(x,a,b);

function bird(nodes, prefix, time, period) {
  const body=nodes[prefix], far=nodes[prefix+"Far"], end=position(nodes[prefix+"Trail"]);
  const origin=position(body);
  const right=up.clone().cross(end.clone().sub(origin)).normalize();
  const joints=["Head","Left","Right"].map(key => {
    const part=nodes[prefix+key];
    const axis=right.clone().applyQuaternion(restRotation(part).invert());
    body.attach(part);
    return {part, axis, rest:part.quaternion.clone()};
  });
  const legHeight=position(joints[1].part).y-origin.y;
  const stepUp=body.parent.worldToLocal(origin.clone().add(up));
  body.parent.worldToLocal(origin);
  stepUp.sub(origin).multiplyScalar(legHeight);
  body.parent.worldToLocal(end);
  const facing=body.quaternion.clone();
  const vertical=up.clone().applyQuaternion(restRotation(body.parent).invert());
  const world=new T.Vector3();
  let distant=false;
  far.visible=false;
  return (dt,ear) => {
    time=(time+dt)%period;
    const t=time/period;
    body.position.lerpVectors(origin,end,smooth(t,.13,.4)-smooth(t,.64,.91));
    const turn=Math.PI*(smooth(t,.46,.61)+smooth(t,.92,1));
    body.quaternion.setFromAxisAngle(vertical,turn).multiply(facing);
    const limit=distant ? 12 : 14;
    distant=body.getWorldPosition(world).distanceToSquared(ear)>limit*limit;
    body.visible=!distant;
    far.visible=distant;
    if(distant){
      far.position.copy(body.position);
      far.quaternion.copy(body.quaternion);
      return;
    }
    const walk=t>.13 && t<.4 ? (t-.13)/.27 : t>.64 && t<.91 ? (t-.64)/.27 : 0;
    const gait=Math.sin(walk*8*Math.PI)*Math.sin(walk*Math.PI)*24;
    const angle=Math.abs(gait)*Math.PI/180;
    body.position.addScaledVector(stepUp,1.025*(Math.cos(angle)-1)+.62*Math.sin(angle));
    const peck=walk>0 ? 3*Math.sin(walk*16*Math.PI) : 30*Math.pow(Math.max(0,Math.cos(t*14*Math.PI)),4);
    for(let i=0;i<joints.length;i++){
      const {part,axis,rest}=joints[i];
      const degrees=i===0 ? peck : i===1 ? gait : -gait;
      part.quaternion.copy(rest).multiply(localTurn.setFromAxisAngle(axis,degrees*Math.PI/180));
    }
  };
}

export function marketLife(nodes,soundURL) {
  const sails=nodes.MillSails;
  if (!sails) return null;
  const axis=position(nodes.MillAxis).sub(position(sails)).normalize()
    .applyQuaternion(restRotation(sails).invert());
  const birds=[bird(nodes,"MarshHen",0,15),bird(nodes,"ReedHen",7.7,19)];
  const mill=position(sails), yard=position(nodes.MarshHen), voices=new Map();
  let age=0, nextMill=0, nextHen=2.8, nextListen=0;
  function voice(key,volume,loop=false) {
    let audio=voices.get(key);
    if(!audio) {
      audio=new Audio(soundURL(key));audio.loop=loop;voices.set(key,audio);
    }
    audio.volume=volume;
    if(!loop || audio.paused) audio.play().catch(()=>{});
  }
  return {
    update(dt,night,ear,muted) {
      sails.rotateOnAxis(axis,dt*13*Math.PI/180);
      for (const step of birds) step(dt*(1-.92*night),ear);
      age+=dt;
      if(age<nextListen)return;
      nextListen=age+.2;
      const byYard=Math.max(0,1-ear.distanceTo(yard)/16);
      const byMill=Math.max(0,1-ear.distanceTo(mill)/48);
      voices.forEach(a=>a.muted=muted);
      if(age>=nextHen) {
        if(!muted && byYard>0 && night<.45) voice("YardHen",.21*byYard);
        nextHen=age+5+3*Math.abs(Math.sin(age*1.26));
      }
      if(age>=nextMill) {
        if(!muted && byMill>0) voice("MillBearing",.15*byMill);
        nextMill=age+360/(4*13);
      }
      if(!muted && byYard>0 && night>.15) voice("YardDusk",night*.08*byYard,true);
      else voices.get("YardDusk")?.pause();
    },
    silence() {
      for (const audio of voices.values()) audio.pause();
    },
    release() {
      for (const audio of voices.values()){
        audio.pause();audio.removeAttribute("src");audio.load();
      }
      voices.clear();
    },
  };
}

export class ValleyLight {
  constructor(sky,hemi,sun,stars,outdoors) {
    this.outdoors=new Set(outdoors);
    this.sky=sky; this.hemi=hemi; this.sun=sun;
    this.azimuth={value:new T.Vector3()};
    this.panorama={value:null};
    this.night={value:1}; this.outside={value:0};
    this.horizon=new T.Color(0x626d82);
    this.indoorFog=new T.Color(0x504554);
    this.roomFog=new T.Color();
    this.moonlight=new T.Color(0xc1d3f1);
    this.candlelight=new T.Color(0xffcca0);
    sky.material.onBeforeCompile = shader => {
      shader.uniforms.map=this.panorama;
      shader.uniforms.valleyOutside=this.outside;
      shader.uniforms.valleyMoon=this.azimuth;
      shader.uniforms.valleyStars={value:stars};
      shader.vertexShader="varying vec3 valleyDirection;\n"+shader.vertexShader.replace(
        "#include <begin_vertex>","#include <begin_vertex>\nvalleyDirection=position;");
      shader.fragmentShader="varying vec3 valleyDirection; uniform vec3 valleyMoon; uniform float valleyOutside; uniform sampler2D valleyStars;\n"+shader.fragmentShader.replace(
        "#include <map_fragment>",`#include <map_fragment>
        if(valleyOutside>.5){
          vec3 d=normalize(valleyDirection);
          float above=smoothstep(.50,.60,d.y);
          float moon=dot(d,valleyMoon);
          float skyLuma=dot(diffuseColor.rgb,vec3(.21,.72,.07));
          float clearSky=1.-smoothstep(.035,.17,skyLuma);
          diffuseColor.rgb+=texture2D(valleyStars,vMapUv).rgb*above*clearSky*.70;
          float airglow=smoothstep(.983,1.,moon);
          float silverRing=smoothstep(.988,.991,moon)*(1.-smoothstep(.991,.994,moon));
          diffuseColor.rgb+=above*(airglow*airglow*vec3(.039,.049,.070)
                           + silverRing*vec3(.016,.021,.030))
                           + smoothstep(.99958,.99976,moon)*vec3(.83,.90,.89);
        }`);
    };
  }
  release() {
    // A hidden sky never renders a frame to replace the previous panorama sampler.
    this.panorama.value=null;
    this.windows=[]; this.fog=null;
  }
  bind(theme,fog,palette,minutes) {
    this.exterior=this.outdoors.has(theme);
    this.moonFloor=(theme==="RimePost" || theme==="Cairnwatch") ? .64 : .50;
    this.fog=fog; this.roomFog.copy(fog.color);
    this.windows=[];
    for(const [old,paint] of palette) if(old.name==="WindowLight" || old.name==="WindowDark" || old.name==="ShopWindows") {
      // Glazing is a separate mesh from the dark timber crossbars.
      this.windows.push([paint,old.name==="WindowLight" ? .76 : old.name==="ShopWindows" ? .56 : .30]);
    }
    this.outside.value=this.exterior ? 1 : 0;
    this.apply(minutes);
  }
  apply(minutes) {
    if(!this.fog)return;
    // The original clock still drives schedules. The moon circles above the
    // painted ridges, so a long visit never abruptly relights the landscape.
    const phase=minutes/1440*2*Math.PI, height=this.moonFloor+.07*(1+Math.cos(phase));
    this.azimuth.value.set(Math.sin(phase),height,Math.cos(phase)).normalize();
    this.night.value=this.exterior ? 1 : 0;
    this.yardNight=1-smooth(Math.sin(phase-Math.PI*.5),-.25,.32);
    if(this.exterior){
      this.hemi.color.setHex(0xb0c5db); this.hemi.groundColor.setHex(0x737783);
      this.hemi.intensity=1.04;
      this.sun.color.copy(this.moonlight); this.sun.intensity=.88+.12*Math.cos(phase);
      this.sun.position.copy(this.azimuth.value);
      this.fog.color.copy(this.horizon);
    } else {
      this.hemi.color.setHex(0xc7c5d4); this.hemi.groundColor.setHex(0x867878);
      this.hemi.intensity=1.10;
      this.sun.color.copy(this.candlelight); this.sun.intensity=1.29;
      this.sun.position.set(-9,15,8);
      this.fog.color.copy(this.indoorFog).lerp(this.roomFog,.10);
    }
    for(const [paint,glow] of this.windows)
      paint.emissive.setRGB(1,.45,.11).multiplyScalar(glow*(this.exterior ? 1 : .65));
  }
}
