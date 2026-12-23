/* Shared combat explorer used by the desktop, Pages and log server. */
(function () {
  "use strict";
const buildLabel=x=>String(x??'').replace(/version:product:([0-9.]+)/g,(_,v)=>'Product version '+v.split('.').slice(0,4).join('.')).replace(/build:steam:[0-9]{1,12}:([0-9]{1,20})/g,'Legacy build $1 · Steam').replace(/build:purple:A2_[A-Z0-9_]{1,80}_PURPLE:([0-9]{1,20})/g,'Legacy build $1 · PURPLE');
  const defaults = {gladiator:"#c69b6d",templar:"#f58cba",assassin:"#fff468",ranger:"#aad372",sorcerer:"#3fc7eb",spiritmaster:"#8788ee",cleric:"#ffffff",chanter:"#ff7c0a",brawler:"#00c98d"};
  // Named class-colour palettes (app customization presets). Each sets all nine
  // classes (the Brawler too) at once wherever class colours are used — the meter, combat review,
  // charts and the overlay bars. "Colourblind-friendly" uses the Okabe–Ito set,
  // chosen to stay distinct for the common red/green colour-vision deficiencies.
  const PALETTES = {
    "Default (class colours)": defaults,
    "Colourblind-friendly": {gladiator:"#e69f00",templar:"#cc79a7",assassin:"#f0e442",ranger:"#009e73",sorcerer:"#56b4e9",spiritmaster:"#0072b2",cleric:"#bbbbbb",chanter:"#d55e00",brawler:"#aa4499"},
    "High contrast": {gladiator:"#ff9f1c",templar:"#ff5dd2",assassin:"#ffe600",ranger:"#4cff4c",sorcerer:"#36d6ff",spiritmaster:"#7c6cff",cleric:"#ffffff",chanter:"#ff5a2a",brawler:"#00ffc8"},
    "Pastel": {gladiator:"#e6c79c",templar:"#f5b8d6",assassin:"#fff3a3",ranger:"#c3e6a3",sorcerer:"#a7dcef",spiritmaster:"#bcbdf0",cleric:"#eaeaea",chanter:"#ffc49c",brawler:"#a3f0d4"},
    "Vivid": {gladiator:"#ff8c00",templar:"#ff2fae",assassin:"#ffe000",ranger:"#2ecc40",sorcerer:"#00bfff",spiritmaster:"#6a5cff",cleric:"#f5f5f5",chanter:"#ff4500",brawler:"#00e6a8"},
    // The live overlay's own default tints (overlay.js OVERLAY_CLASS_COLORS); applying it
    // here carries the same colours into the review pages and charts.
    "Overlay (cool)": {gladiator:"#c8474f",templar:"#c9772b",assassin:"#4caf6e",ranger:"#b9962a",sorcerer:"#3a86c8",spiritmaster:"#7a63d8",cleric:"#3fb4b0",chanter:"#b84f9e",brawler:"#7f9a3a"}
  };
  const esc = x => String(x ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const number = x => Math.round(x || 0).toLocaleString();
  // The movement replay's arena shape, kept for every log on this device: a circle unless the viewer chose square.
  const ROOM_KEY = "a2-replay-arena";
  // The replay's playback speed, kept on this device (0.2.393): 1× plays the fight in real seconds.
  const SPEED_KEY = "a2-replay-speed", SPEEDS = [0.25, 0.5, 1, 2, 4, 8];
  const replaySpeed = () => { try { const v = Number(localStorage.getItem(SPEED_KEY)); return SPEEDS.includes(v) ? v : 1; } catch (e) { return 1; } };
  // A token the replay has not seen for a while leaves it (0.2.393): a summon, an add or another enemy after 20 s
  // (one that despawned or died sends no last word, so it would stay faded at its last place for the rest of the
  // fight), a player or a boss after a minute (they stay in the fight while they stand still, and a dead player's ✕
  // stays where they fell). It shows again as soon as it is seen again.
  const GONE = 20, GONE_LONG = 60;
  // Skill ids carry their class in their first two digits (16 xx xx xx: a Spiritmaster's, a spirit's included).
  const SKILL_CLASS = {11: "gladiator", 12: "templar", 13: "assassin", 14: "ranger", 15: "sorcerer", 16: "spiritmaster", 17: "cleric", 18: "chanter", 19: "brawler"};
  const skillClass = id => { const n = Number(id); return n >= 11e6 && n < 2e7 ? SKILL_CLASS[Math.floor(n / 1e6)] || null : null; };
  const roomShape = () => { try { return localStorage.getItem(ROOM_KEY) === "square" ? "square" : "circle"; } catch (e) { return "circle"; } };
  // The measured areas of boss skills (0.2.365): aoe-shapes.json beside this script, written by
  // ``python -m aion2calc aoe-shapes --write`` from who stood where when each cast's hits landed in the public
  // recordings (docs/generated/aoe-shapes.md lists them). A server that does not carry the file draws no areas.
  // The log server re-measures nightly (0.2.366): a page that knows its log server (the Pages site's A2.base) asks it
  // first and falls back to the copy beside this script; the desktop serves the newer of the two itself.
  const AOE_URLS=(()=>{const urls=[];try{const base=window.A2&&typeof window.A2.base==="function"?String(window.A2.base()||"").replace(/\/$/,""):"";if(base)urls.push(base+"/static/aoe-shapes.json");}catch(e){/* no server configured */}
    try{urls.push(new URL("aoe-shapes.json",document.currentScript.src).href);}catch(e){/* not loaded from a script tag */}return [...new Set(urls)];})();
  let aoeShapes=null,aoeRedraw=null;
  if(AOE_URLS.length&&typeof fetch==="function")(async()=>{for(const url of AOE_URLS){try{const r=await fetch(url);if(!r.ok)continue;const d=await r.json();if(d&&d.shapes){aoeShapes=d.shapes;if(aoeRedraw)aoeRedraw();return;}}catch(e){/* try the next copy */}}})();
  // A fight's recorded movement on a 100×100 view, north up (0.2.350): ``at(position)`` is where it is drawn (clamped
  // to the view, and whether it fell outside), ``rooms`` a boss fight's arena as a circle and as a square, in view
  // units, or null. The view frames the bosses' ground with room around it, or without a boss the middle 90% of
  // the positions; anything outside it (a party member back at a respawn point) is drawn faded at its edge.
  function frameMovement(world, isBoss, bossNamed) {
    let rooms=null;
    const quantile=(values,f)=>{const s=values.slice().sort((m,n)=>m-n);return s[Math.round(f*(s.length-1))];};
    const bosses=world.filter(p=>isBoss(p.entity)),basis=bosses.length?bosses:world,f=bosses.length?0:.05;
    const bx=basis.map(p=>p.x),by=basis.map(p=>p.y),bx0=quantile(bx,f),bx1=quantile(bx,1-f),by0=quantile(by,f),by1=quantile(by,1-f);
    const pad=Math.max(bosses.length?3000:500,(bx1-bx0)/2,(by1-by0)/2);
    const ground=world.filter(p=>p.x>=bx0-pad&&p.x<=bx1+pad&&p.y>=by0-pad&&p.y<=by1+pad);
    const bounds=list=>list.reduce(([a,b,c,e],p)=>[Math.min(a,p.x),Math.max(b,p.x),Math.min(c,p.y),Math.max(e,p.y)],[Infinity,-Infinity,Infinity,-Infinity]);
    const [x0,x1,y0,y1]=bounds(ground);
    let span=Math.max(1,x1-x0,y1-y0)*1.1,cx=(x0+x1)/2,cy=(y0+y1)/2;
    if(bosses.length||bossNamed){
      // A boss fight's room (0.2.353): the ground the fight covered, as the smallest circle holding it or as
      // its bounding square, a tenth larger since nobody stands against the walls. It leaves out the farthest
      // hundredth of the positions from their middle (someone walking in or out), which are drawn where they
      // were, beyond the edge or faded at the view's. The view fits both shapes, so switching between them
      // only redraws the edge.
      const mx=quantile(ground.map(p=>p.x),.5),my=quantile(ground.map(p=>p.y),.5),reach=p=>Math.hypot(p.x-mx,p.y-my);
      const far=ground.map(reach).sort((m,n)=>m-n),limit=far[far.length-1-Math.floor(far.length/100)],floor=ground.filter(p=>reach(p)<=limit);
      const [f0,f1,g0,g1]=bounds(floor),room=r=>Math.max(800,1.1*r),c=enclosingCircle(floor);
      rooms={circle:{x:c.x,y:c.y,r:room(c.r)},square:{x:(f0+f1)/2,y:(g0+g1)/2,r:room(Math.max(f1-f0,g1-g0)/2)}};
      const all=Object.values(rooms),ux0=Math.min(...all.map(a=>a.x-a.r)),ux1=Math.max(...all.map(a=>a.x+a.r)),uy0=Math.min(...all.map(a=>a.y-a.r)),uy1=Math.max(...all.map(a=>a.y+a.r));
      span=1.04*Math.max(ux1-ux0,uy1-uy0);cx=(ux0+ux1)/2;cy=(uy0+uy1)/2;
      for(const a of all)Object.assign(a,{x:50+100*(a.x-cx)/span,y:50-100*(a.y-cy)/span,r:100*a.r/span});
    }
    const at=p=>{const x=50+100*(p.x-cx)/span,y=50-100*(p.y-cy)/span;return [Math.min(99,Math.max(1,x)),Math.min(99,Math.max(1,y)),x<0||x>100||y<0||y>100];};
    return {at,rooms,scale:r=>100*r/span};
  }
  // A claimed character carries the server's verified mark; one hidden by its player shows the server's stand-in
  // name and says so (see the log server's identity module).
  const actorLabel=e=>e ? `${e.name || e.id}${e.verified ? " ✓" : ""}${e.pseudonym ? " (hidden by its player)" : ""}${e.server ? " · " + worldFor(e.server, e.server_name) : ""}` : "Unknown / not recorded";
  // The actors of one fight of a log, by id: its players and entities, with their profiles and pets' classes.
  function segmentRefs(doc, segment, everyone) {
    const active=new Set(segment.party_members || []);
    for(const e of segment.events || []){if(e.source)active.add(e.source);if(e.target)active.add(e.target);}
    for(const h of segment.hits || []){for(const key of ['player','source','target','pet'])if(h[key])active.add(h[key]);}
    const entities=segment.entities || [];
    for(let i=0;i<entities.length;i++)for(const e of entities)if(active.has(e.id) && e.owner)active.add(e.owner);
    // Roster for the selected segment: keep only actors that took part in it (active = its
    // party_members + everyone in its events/hits + pet owners), so a multi-encounter log never
    // shows another encounter's players/builds here. Fall back to all (``everyone``) when a segment has no actors.
    const keep=id=>active.size?active.has(id):everyone;
    const r={};for(const e of [...(doc.players || []).filter(p=>keep(p.id)),...entities.filter(e=>keep(e.id))])r[e.id]={...r[e.id],...e};
    for(const e of [...(doc.players || []),...doc.segments.flatMap(s=>s.entities || [])])if(e.profile_snapshot && r[e.id])r[e.id].profile_snapshot=e.profile_snapshot;
    for(const e of Object.values(r))if(e.owner)e.class=r[e.owner]?.class;
    return r;
  }
  // A Raid Planner plan (a2plan) from a fight's recorded movement (``tokens``: each entity's positions, in time order):
  // every player, pet and enemy that moved becomes a token that moves as it did. The plan's map is the fight's arena
  // (its square, which a circle arena fills), or without one the whole view.
  // Each token is on the map while the fight had it (0.2.372): from its first position (an add or a summon that came
  // mid-fight) until it fades, FADE s after its last, as the replay fades it; the planner kept a summon such as a
  // Cleric's Divine Aura at its last place to the plan's end. ``areas`` are the boss casts' measured areas
  // (``castAreas``), each an area token of its shape for as long as the replay draws it.
  const FADE=8;
  function planOf(name, duration, tokens, r, at, room, shape, hidden=()=>false, areas=[]) {
    const [ox,oy,size]=room?[room.x-room.r,room.y-room.r,2*room.r]:[0,0,100],unit=v=>Math.min(1,Math.max(0,v)),tenth=v=>Math.round(v*10)/10;
    const share=v=>Math.round(1e4*v/size)/1e4;
    return {format:"a2plan",version:1,meta:{name:name || "Recorded replay"},duration,arena:{kind:room?shape:"square"},
      tokens:[...Object.entries(tokens).map(([id,frames])=>({id,kind:r[id]?.kind==="enemy"?"enemy":"player",label:actorLabel(r[id]),cls:r[id]?.class,color:color(r[id]?.class),
        ...(hidden(id)?{hidden:true}:{}),...(frames.length&&frames[0].t>1?{from:tenth(frames[0].t)}:{}),
        ...(frames.length&&frames[frames.length-1].t+FADE<duration?{until:tenth(frames[frames.length-1].t+FADE)}:{}),
        keyframes:frames.map(p=>{const [x,y]=at(p);return {t:p.t,x:unit((x-ox)/size),y:unit((y-oy)/size)};})})),
        ...areas.map((a,i)=>({id:"aoe:"+i,kind:"aoe",label:a.label,color:"#f06060",shape:a.shape,radius:share(a.radius||a.length||0),
          ...(a.inner?{inner:share(a.inner)}:{}),...(a.shape==="cone"?{angle:a.angle}:{}),...(a.shape==="line"?{length:share(a.length),width:share(a.width)}:{}),
          ...(a.facing!=null?{facing:tenth(a.facing)}:{}),from:tenth(a.t),until:tenth(a.until),
          keyframes:[{t:tenth(a.t),x:unit((a.x-ox)/size),y:unit((a.y-oy)/size)}]}))],buffs:[]};
  }
  // The measured areas of a fight's boss casts, where and for as long as the replay draws them (0.2.372), in the
  // replay's view units: around the aim or the caster, or along the caster's facing (the cast's own, else the caster's
  // heading, else the way to a distant aim). A cast whose skill has no measured area, or whose caster has no position
  // then, gives none; neither does a shape that needs a facing the recording does not have.
  const aoeLife=a=>Math.max(1.5,(a.delay||0)+1);
  // The log server 0.2.172 catalog (meta.extra_version 1) adds to a skill a ``path`` (a dash along the caster's track
  // for ``span`` s, or a trail whose every part stays ``duration`` s after the caster passed it, ``half_width`` wide)
  // and ``arcs`` (wedges around the caster at the cast, ``segments`` [a0, a1] degrees from its facing, the gaps
  // between them safe); a skill the fit could not size otherwise has one as its own ``shape``. Either is drawn
  // instead of the skill's older shape (one arc over its safe gaps); an older catalog draws as before (0.2.393).
  const aoeExtras=a=>({path:a.path||(a.shape==="dash"||a.shape==="trail"?a:null),arcs:a.arcs||(a.shape==="arcs"?a:null)});
  const areaLife=a=>{const {path,arcs}=aoeExtras(a);let life=0;if(path)life=Math.max(life,(path.span||0)+(path.shape==="trail"?path.duration||0:.6));if(arcs)life=Math.max(life,aoeLife(arcs));return life||aoeLife(a);};
  function castAreas(segment, tokens, r, at, scale, shown=()=>true) {
    if(!aoeShapes||!scale)return [];
    const worldAt=(frames,t)=>{if(!frames)return null;let lo=0,hi=frames.length;while(lo<hi){const m=(lo+hi)>>1;if(frames[m].t<=t)lo=m+1;else hi=m;}return lo?frames[lo-1]:null;};
    const out=[];
    for(const c of segment.npc_casts || []){
      if(!tokens[c.source]||!Number.isFinite(c.t)||!shown(c.source))continue;
      const a=aoeShapes[String(c.skill_id)]||aoeShapes[`${r[c.source]?.name||""}|${c.skill_id}`];if(!a)continue;
      const t0=a.anchor==="hit"?c.t+(a.delay||0):c.t,bw=worldAt(tokens[c.source],t0)||worldAt(tokens[c.source],c.t);if(!bw)continue;
      const tw=c.target&&tokens[c.target]?worldAt(tokens[c.target],c.t):null,aim=c.pos?{x:c.pos[0],y:c.pos[1]}:tw||bw;
      const [bx,by]=at(bw),[ax,ay]=at(aim);
      let facing=c.facing!=null?c.facing:bw.heading!=null?bw.heading:null;if(facing==null&&Math.hypot(aim.x-bw.x,aim.y-bw.y)>100)facing=Math.atan2(aim.y-bw.y,aim.x-bw.x)*180/Math.PI;
      const base={t:c.t,until:c.t+aoeLife(a),label:`${r[c.source]?.name||actorLabel(r[c.source])}: ${c.skill||c.skill_id}`};
      const extra=aoeExtras(a);
      if(extra.arcs||extra.path){                    // never one arc over the safe gaps (0.2.393)
        if(extra.arcs&&facing!=null)for(const [a0,a1] of extra.arcs.segments || [])out.push({...base,until:c.t+aoeLife(extra.arcs),shape:"cone",x:bx,y:by,radius:scale(extra.arcs.radius),angle:(a1-a0)/2,facing:facing+(a0+a1)/2});
        if(extra.path){const p0=worldAt(tokens[c.source],c.t),p1=worldAt(tokens[c.source],c.t+(extra.path.span||0));
          if(p0&&p1){const [x0,y0]=at(p0),length=Math.hypot(p1.x-p0.x,p1.y-p0.y);
            if(length>0)out.push({...base,until:c.t+areaLife(a),shape:"line",x:x0,y:y0,length:scale(length),width:2*scale(extra.path.half_width||0),facing:Math.atan2(p1.y-p0.y,p1.x-p0.x)*180/Math.PI});}}
        continue;
      }
      if(a.shape==="circle_aim")out.push({...base,shape:"circle",x:ax,y:ay,radius:scale(a.radius)});
      else if(a.shape==="circle_caster"||(a.shape==="cone"&&a.angle>=180))out.push({...base,shape:"circle",x:bx,y:by,radius:scale(a.radius)});
      else if(a.shape==="ring")out.push({...base,shape:"ring",x:bx,y:by,radius:scale(a.radius),inner:scale(a.inner)});
      else if(facing!=null&&a.shape==="cone")out.push({...base,shape:"cone",x:bx,y:by,radius:scale(a.radius),angle:a.angle,facing});
      else if(facing!=null&&a.shape==="line")out.push({...base,shape:"line",x:bx,y:by,length:scale(a.length),width:2*scale(a.half_width),facing});
    }
    return out;
  }
  // The Raid Planner's import (0.2.353): the fights of a log that hold recorded movement, then one of them as a plan,
  // as the replay's Open in Raid Planner makes it (the arena in the shape last chosen in a replay).
  function movementFights(doc) {
    return (doc?.segments || []).map((s,index)=>({index,name:s.boss || s.label || `Fight ${index+1}`,duration:s.duration || 0,
      positions:(s.movement || []).length,boss:!!(s.boss || (s.entities || []).some(e=>e.is_boss))})).filter(f=>f.positions);
  }
  function movementPlan(doc, index, shape=roomShape()) {
    const segment=doc?.segments?.[index],world=segment?.movement || [];
    if(!world.length)throw Error("This fight holds no recorded movement.");
    const r=segmentRefs(doc,segment,true),{at,rooms,scale}=frameMovement(world,id=>r[id]?.is_boss,!!segment.boss),tokens={};
    for(const p of world)(tokens[p.entity] ||= []).push(p);
    for(const frames of Object.values(tokens))frames.sort((a,b)=>a.t-b.t);
    return planOf(segment.boss || segment.label,segment.duration,tokens,r,at,rooms?.[shape],shape,()=>false,castAreas(segment,tokens,r,at,scale));
  }
  // The smallest circle holding every point ({x, y}): Welzl's incremental algorithm over the points' convex hull,
  // which keeps it to a few dozen corners however long the fight.
  function enclosingCircle(points) {
    const pts=points.map(p=>[p.x,p.y]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
    if(!pts.length)return {x:0,y:0,r:0};
    const cross=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);
    const chain=list=>{const h=[];for(const p of list){while(h.length>=2&&cross(h[h.length-2],h[h.length-1],p)<=0)h.pop();h.push(p);}h.pop();return h;};
    const hull=pts.length<3?pts:[...chain(pts),...chain(pts.slice().reverse())];
    const holds=(c,p)=>Math.hypot(p[0]-c.x,p[1]-c.y)<=c.r+1e-6*(1+c.r);
    const two=(a,b)=>({x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,r:Math.hypot(a[0]-b[0],a[1]-b[1])/2});
    const three=(a,b,c)=>{
      const det=2*(a[0]*(b[1]-c[1])+b[0]*(c[1]-a[1])+c[0]*(a[1]-b[1]));
      if(Math.abs(det)<1e-9)return [two(a,b),two(a,c),two(b,c)].reduce((m,o)=>o.r>m.r?o:m);   // in a line: the widest pair
      const sa=a[0]*a[0]+a[1]*a[1],sb=b[0]*b[0]+b[1]*b[1],sc=c[0]*c[0]+c[1]*c[1];
      const x=(sa*(b[1]-c[1])+sb*(c[1]-a[1])+sc*(a[1]-b[1]))/det,y=(sa*(c[0]-b[0])+sb*(a[0]-c[0])+sc*(b[0]-a[0]))/det;
      return {x,y,r:Math.hypot(a[0]-x,a[1]-y)};
    };
    let c={x:hull[0][0],y:hull[0][1],r:0};
    for(let i=1;i<hull.length;i++)if(!holds(c,hull[i])){c={x:hull[i][0],y:hull[i][1],r:0};
      for(let j=0;j<i;j++)if(!holds(c,hull[j])){c=two(hull[i],hull[j]);
        for(let k=0;k<j;k++)if(!holds(c,hull[k]))c=three(hull[i],hull[j],hull[k]);}}
    return c;
  }
  // The date with the time of day, in the computer's clock: 2026-10-23 15:04:05.
  const whenAt = (x) => { if (x == null || x === "") return "—"; const d = new Date(x); if (!Number.isFinite(d.getTime())) return "—"; const p = (n) => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`; };
  // A server by its world name: the one the log carries, else the bundled list (2102 -> Zikel), else the ID.
  const worldFor = (id, name) => name || (id ? (window.A2Servers ? A2Servers.label(id, String(id)) : String(id)) : "");
  // The profile lookup's server dropdown (0.2.375): a global region's servers by name, Elyos before Asmodian (every
  // region's, grouped by region, when none is chosen), the recorded server selected, and offered even where the
  // bundled list places it in no region. Without the bundled list (an older page) the lookup asks for the number.
  const PROFILE_REGIONS = {nae:"North America",eu:"Europe",as:"Asia",la:"Latin America"};
  const tr = (text) => window.A2I18n && A2I18n.t ? A2I18n.t(text) : text;
  const serverList = () => window.A2Servers && A2Servers.regions && A2Servers.faction ? A2Servers : null;
  const serverOptions = (region, selected) => {
    const S = serverList(), chosen = String(selected ?? "").trim();
    const regions = region && S.regions[region] ? [region] : Object.keys(S.regions);
    const groups = [], shown = new Set();
    for (const r of regions) for (const side of ["Elyos", "Asmodian"]) {
      const ids = S.regions[r].filter(id => S.faction(id) === side);
      ids.forEach(id => shown.add(id));
      if (ids.length) groups.push(`<optgroup label="${esc((regions.length > 1 ? tr(PROFILE_REGIONS[r] || r) + " · " : "") + tr(side))}">${ids.map(id => `<option value="${id}" translate="no"${id === chosen ? " selected" : ""}>${esc(S.name(id) || id)}</option>`).join("")}</optgroup>`);
    }
    const extra = chosen && !shown.has(chosen) ? `<option value="${esc(chosen)}" translate="no" selected>${esc(S.label(chosen))}</option>` : "";
    return `<option value="">Choose a server</option>${extra}${groups.join("")}`;
  };
  // Verified local NPC-role corrections, mirroring the client's
  // meter/a2parser/data/npc_role_overrides.json. A log may carry a stale
  // is_boss flag (recorded or server-classified before the catalog fix), so the
  // viewer suppresses these minibosses everywhere it marks or counts a boss.
  const MINIBOSS_CODES = new Set(["2300907","2310907","2320907"]);   // Shining Mau Totem
  const bossEntity = e => !!(e && e.is_boss && !MINIBOSS_CODES.has(String(e.mob_code)));
  // How the encounter list names a boss fight's stray pieces the log server puts with the fight.
  const PIECE_LABELS = {after_kill: " (after the kill)", opening_blow: " (the boss's opening blow)"};
  const bossKeyIsMiniboss = key => MINIBOSS_CODES.has(String(key || "").replace(/^npc:/, ""));
  function preferences() { try {return JSON.parse(localStorage.getItem("a2-combat-colors")) || {};} catch (_) {return {}; } }
  // A log names a party player's class in lower case ("ranger") and an entity's capitalised ("Ranger"), as an opponent's is.
  function color(cls) { const key=String(cls || "").toLowerCase(); const pref=preferences(); const candidate=(pref.colors || {})[key] || defaults[key] || "#e8cf8e"; return pref.enabled === false ? "#e8cf8e" : /^#[0-9a-f]{6}$/i.test(candidate) ? candidate : "#e8cf8e"; }
  // The class colours chosen in Settings, of the preference it keeps. Versions before 0.2.566 kept all nine whenever one
  // was changed, the others as the review draws them: in such a save the ones at the review's own are not choices.
  // (One may be: High contrast's white cleric.)
  function chosenColors(pref) {
    const own={}, classes=Object.keys(defaults);
    for(const c of classes){const v=((pref||{}).colors||{})[c];if(typeof v==="string"&&/^#[0-9a-f]{6}$/i.test(v))own[c]=v.toLowerCase();}
    const left=classes.filter(c=>own[c]===defaults[c]);
    if(left.length>1&&classes.every(c=>own[c]))left.forEach(c=>delete own[c]);
    return own;
  }
  // The class colours' panel: a class left alone shows its colour in `shown`, the review's own unless the caller has
  // others (the overlay's settings show the overlay's tints), and only the classes chosen are kept.
  function settings(root,onSave,shown=defaults) {
    const pref=preferences();let own=chosenColors(pref);
    root.innerHTML=`<label><input type="checkbox" data-enable ${pref.enabled!==false?"checked":""}> Use class colors</label><div class="row" style="gap:6px;margin:6px 0"><label>Palette <select data-palette><option value="">Choose a palette…</option>${Object.keys(PALETTES).map(n=>`<option value="${esc(n)}">${esc(n)}</option>`).join("")}</select></label><button class="btn small" data-apply-palette>Apply</button></div><div class="cr-colors">${Object.keys(defaults).map(c=>`<label>${esc(c)} <input type="color" data-color="${c}" value="${own[c]||shown[c]}"></label>`).join("")}</div><button class="btn small" data-reset>Reset class colors</button>`;
    const save=()=>{const pref={enabled:root.querySelector("[data-enable]").checked,colors:{...own}};localStorage.setItem("a2-combat-colors",JSON.stringify(pref));if(onSave)onSave(pref);};
    // the palette chosen saves nothing until Apply (its change saved the colours unchanged, a request of its own)
    // a class's colour chosen turns class colours on, so that it shows
    root.onchange=e=>{if(e.target.matches("[data-palette]"))return;if(e.target.dataset.color){own[e.target.dataset.color]=e.target.value;root.querySelector("[data-enable]").checked=true;}save();};root.querySelector("[data-reset]").onclick=()=>{localStorage.removeItem("a2-combat-colors");settings(root,onSave,shown);if(onSave)onSave({});};
    root.querySelector("[data-apply-palette]").onclick=()=>{const pal=PALETTES[root.querySelector("[data-palette]").value];if(!pal)return;root.querySelector("[data-enable]").checked=true;own=chosenColors({colors:pal});root.querySelectorAll("[data-color]").forEach(e=>{e.value=own[e.dataset.color]||shown[e.dataset.color];});save();};
  }
  const table = (headers,rows) => `<div class="cr-scroll"><table class="t"><thead><tr>${headers.map(h=>`<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("") || `<tr><td colspan="${headers.length}">No recorded events.</td></tr>`}</tbody></table></div>`;
  // Small inline NPC portrait from the bundled/community asset map (behind the
  // curated table via npc-portraits.js). Self-removes if the image fails to load.
  const npcPortrait = code => {
    const url = code!=null && window.A2BundledAssets && window.A2BundledAssets.npcs && window.A2BundledAssets.npcs[String(code)];
    if(!url) return "";
    const src = window.A2AssetHealth ? A2AssetHealth.source(url) : url;
    return `<img class="cr-npc-portrait" width="22" height="22" loading="lazy" referrerpolicy="no-referrer" src="${esc(src)}" alt="" onerror="this.remove()"> `;
  };
  // NPC display name. The backend labels an id the catalog doesn't map as "#<code>";
  // when a community name overlay (npc-portraits.js) knows that id, show the real name.
  const npcName = e => {
    const nm = (e.name!=null && e.name!=="") ? String(e.name) : String(e.id ?? "");
    if(e.mob_code!=null && /^#\d+$/.test(nm) && window.A2CommunityNames){
      const c = window.A2CommunityNames[String(e.mob_code)];
      if(c) return c;
    }
    return nm;
  };
  // What was pasted to compare as a log's ID: the ID itself, or a link to the log (the website's log.html?id=…, the
  // log server's /l/<id>, or an API path); and the encounter such a link names (its segment), else the first.
  const logIdOf = text => {
    const s = String(text || "").trim();
    if(/^[A-Za-z0-9]{6,16}$/.test(s)) return s;
    const m = s.match(/[?&]id=([A-Za-z0-9]{6,16})(?=[&#]|$)/) || s.match(/\/(?:l|logs)\/([A-Za-z0-9]{6,16})(?=[/?#]|$)/);
    return m ? m[1] : "";
  };
  const segmentOf = text => {const m = String(text || "").match(/[?&]segment=(\d{1,6})(?=[&#]|$)/);return m ? Number(m[1]) : 0;};
  function mount(root, doc, options={}) {
    if(doc.meta?.reconstruction || doc.meta?.capture_quality?.reconstructed)options={...options,rankings:undefined,lookupProfile:undefined,publish:undefined,saveMetadata:undefined,report:undefined,movement:undefined,combined:undefined};
    let state={followLatest:!!options.live,mode:["pve","pvp"].includes(options.mode)?options.mode:"",run:"",segment:0,metric:"summary",view:"table",graph:true,timeline:true,graphMode:"total",timelineWindow:30,timelineStart:0,skills:true,deaths:true,heals:true,pets:true,combine:true,actor:"",page:0,enemy:"",hidden:new Set(),actions:"rotation",detail:"contribution",hideProcs:true, ...options.state};
    let sourceView=null,archiveFirst=1,archiveLast=doc.meta?.archive?.part || 1;
    let comparisons=[], ranks=null, rankRequest=0, replayFrame=null, profileRequest=0;
    // One fight combined by the log server from every public recording of it (log server 0.2.149, ``options.combined``):
    // while it is in view ``own`` holds this recording's document; ``loading`` and ``error`` are its request's.
    const ownFight=()=>({segment:-1,own:null,loading:false,error:''});
    let fight=ownFight();
    let efOptions={};          // the events filters' values per column, as last drawn (0.2.409)
    // the replay's key entries the viewer unticked: "boss", "pet", "enemy", "trail", "arena", or a player's "id:<id>"
    // ("class:<class>" when the key lists classes); kept while the review is open
    const replayHidden=new Set();
    // per document and segment: the movement the log server merged from other recordings of the fight (log server
    // 0.2.144), so a combined review never shows a part's merge
    const mergedMoves=new WeakMap(),mergedFor=()=>{let moves=mergedMoves.get(doc);if(!moves)mergedMoves.set(doc,moves=new Map());return moves;};
    let reportReason='privacy',reportDetails='',reportStatus='',reportBusy=false;
    const previews=new Map();
    let timelineDetail="",graphModel=null;
    const timelineHidden=new Set(),timelineCollapsed=new Set();
    let archivePage=null,archiveOffset=0,archiveBusy=false,archiveError="",archiveOpen=false,archiveOffer=0,archiveRequest=0,disposed=false;
    const clock=(t,precise=false)=>{t=Math.max(0,precise?Math.round(t*100)/100:Math.floor(t));return `${Math.floor(t/60)}:${(precise?(t%60).toFixed(2):String(t%60)).padStart(precise?5:2,'0')}`;};
    const skillSource=id=>{const n=Number(id);if(!Number.isSafeInteger(n)||n<=0)return '';const source=options.skillIcon?options.skillIcon(n):'https://metabot.gg/web/aion2/skills/'+(Math.floor(n/10000)*10000)+'.webp';return window.A2AssetHealth?A2AssetHealth.source(source):source;};
    const modeOf=segment=>(segment.encounter_type||doc.meta?.encounter_type||'').startsWith('pvp_')?'pvp':'pve';
    const matchesMode=segment=>!state.mode||modeOf(segment)===state.mode;
    function selectLatest() {
      if(!options.live || !state.followLatest)return false;
      let index=doc.segments.length-1;
      while(index>=0 && !matchesMode(doc.segments[index]))index--;
      if(index<0)return false;
      state.run='';
      if(index===state.segment)return false;
      timelineHidden.clear();timelineCollapsed.clear();state.segment=index;state.actor='';state.enemy='';state.page=0;state.timelineStart=0;timelineDetail='';ranks=null;
      return true;
    }
    const refs=()=>segmentRefs(doc,doc.segments[state.segment] || {},!state.run);
    const label=actorLabel;
    const character=e=>e && ((doc.players || []).some(p=>p.id===e.id) || e.is_player || e.kind==="player");
    const actorHTML=e=>character(e)?`<button class="btn small" data-character="${esc(e.id)}" style="color:${color(e.class)}">${esc(label(e))}</button>`:esc(label(e));
    function profileHTML() {
      if(!state.character)return "";
      const actor=refs()[state.character];if(!actor)return "";
      const saved=actor.profile_snapshot, preview=previews.get(actor.id), snapshot=preview || saved;
      const stamp=x=>x?whenAt(x*1000):"Not recorded";
      const data=snapshot?.data || {};
      // The lookup's region: the character's own, else its recorded server's, else the recording's.
      const lookupRegion=actor.region || (serverList()?A2Servers.regionOf(actor.server):null) || doc.meta?.region || "";
      return `<section class="win"><div class="wh"><h3>Character build · ${esc(label(actor))}</h3><button class="btn small" data-profile-close>← Back to log</button></div><div class="wb"><p class="note">${preview?"Current profile preview; this is not the historical build for this encounter.":saved?"Saved at upload time. Gear may have changed between the encounter and the official lookup. This snapshot will not refresh to newer gear.":"No historical official profile was saved with this log."}</p>
        <p>Status: ${esc(snapshot?.status || "unavailable")} · ${esc(snapshot?.reason || "")}<br>Upload received: ${esc(stamp(saved?.uploaded_at))} · Official fetch completed: ${esc(stamp(snapshot?.fetched_at))}</p>
        ${snapshot?.data?`<p>${esc(snapshot.source)} · ${esc(snapshot.identity?.name)} · ${esc(snapshot.identity?.region)} · Server ${esc(worldFor(snapshot.identity?.server))}</p>${window.A2CharacterView?A2CharacterView.details(data,snapshot.identity?.region||data.region):'<p>Update this viewer to show character details.</p>'}<h3>Full recorded build information</h3><p class="small muted">Expand a section for equipment rolls, specialties, titles, skins, board nodes and other fields supplied by the official service.</p>${Object.entries(data).map(([key,value])=>`<details><summary>${esc(key.replaceAll('_',' '))}</summary><pre class="cr-profile-json">${esc(JSON.stringify(value,null,2))}</pre></details>`).join('')}<button class="btn small" data-profile-download>Export this profile JSON</button>${window.A2AssetHealth?'<button class="btn small" data-export-images>Export image failures</button>':''}`:""}
        ${options.openBuildWorkspace&&saved?.data?'<button class="btn small" data-build-workspace>Open saved character in Builds</button>':""}${preview?'<button class="btn small" data-profile-saved>Return to saved historical profile</button>':""}${options.lookupProfile?`<div class="row"><label>Region <select data-profile-region><option value="">${serverList()?"All regions":"Detect from server ID"}</option>${Object.entries(PROFILE_REGIONS).map(([key,value])=>`<option value="${key}" ${key===lookupRegion?"selected":""}>${value}</option>`).join("")}</select></label>${serverList()?`<label>Character server <select data-profile-server>${serverOptions(lookupRegion,actor.server)}</select></label>`:`<label>Character server ID <input data-profile-server type="number" min="1" step="1" value="${esc(actor.server || '')}" placeholder="Required when not recorded"></label>`}<button class="btn small" data-profile-current>Fetch current official profile (not historical)</button></div><p class="small muted">Use this character's home server, not your own server. Manual lookup only previews current gear; it does not change the saved historical profile.</p>`:""}${snapshot?.status==="pending"?'<p class="small muted">The server is fetching this profile. Reopen the shared log in a moment to load its saved result.</p>':""}<span data-profile-message role="status"></span></div></section>`;
    }
    function bindImageExport(){
      root.querySelectorAll('[data-export-images]').forEach(button=>button.onclick=()=>{
        A2AssetHealth.exportReport();const previous=button.textContent;button.textContent='Export requested · check Downloads';setTimeout(()=>{button.textContent=previous;},4000);
      });
    }
    function bindProfile(){
      bindImageExport();
      const workspace=root.querySelector('[data-build-workspace]');if(workspace)workspace.onclick=()=>options.openBuildWorkspace(refs()[state.character],state.segment);
      const close=root.querySelector('[data-profile-close]');if(close)close.onclick=()=>{state.character="";profileRequest++;render();};
      const saved=root.querySelector('[data-profile-saved]');if(saved)saved.onclick=()=>{previews.delete(state.character);render();};
      const regionPick=root.querySelector('[data-profile-region]'),serverPick=root.querySelector('select[data-profile-server]');if(regionPick&&serverPick&&serverList())regionPick.onchange=()=>{serverPick.innerHTML=serverOptions(regionPick.value,serverPick.value);};
      const current=root.querySelector('[data-profile-current]');if(current)current.onclick=async()=>{const id=state.character,request=++profileRequest;current.disabled=true;root.querySelector('[data-profile-message]').textContent='Fetching current official profile…';try{const actor=refs()[id],server=root.querySelector('[data-profile-server]').value.trim(),region=root.querySelector('[data-profile-region]').value || (serverList()&&A2Servers.regionOf(server)) || '';if(!server)throw Error('Choose this character’s home server before fetching.');const result=await options.lookupProfile({...actor,server,region},region);if(request!==profileRequest)return;previews.set(id,result);render();}catch(e){if(request===profileRequest)root.querySelector('[data-profile-message]').textContent=e.message;}finally{if(current.isConnected)current.disabled=false;}};
      const download=root.querySelector('[data-profile-download]');if(download)download.onclick=()=>{const snapshot=previews.get(state.character) || refs()[state.character]?.profile_snapshot;const url=URL.createObjectURL(new Blob([JSON.stringify(snapshot,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='character-profile.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
    }
    const rootOwner=(id,r)=>{const seen=new Set();while(r[id]?.owner && !seen.has(id)){seen.add(id);id=r[id].owner;}return id;};
    const owner=(id,r)=>state.combine?rootOwner(id,r):id;
    // The enemies the review is filtered to: one name's entities, their ids comma-separated in ``state.enemy``.
    let enemyKey=null,enemyIds=new Set();
    const isEnemy=id=>{if(state.enemy!==enemyKey){enemyKey=state.enemy;enemyIds=new Set(String(state.enemy || '').split(',').filter(Boolean));}return enemyIds.has(id);};
    // The fight's events and the totals of its players. ``foe``, a PvP opponent's id, reads the fight from their side
    // as it reads a party player's: their damage done and taken, healing and deaths (``rows`` then holds them).
    function data(foe='') {
      const segment=doc.segments[state.segment] || {duration:1,hits:[]};const r=refs();
      const recorded=segment.events || [];
      let events=(recorded.length ? recorded : (segment.hits || []).map(h=>({kind:"damage",t:h.t,source:h.source || h.player,target:h.target,amount:h.damage,skill:h.skill,skill_id:h.skill_id}))).slice().sort((a,b)=>a.t-b.t);
      const friendly=new Set((doc.players || []).map(p=>p.id));
      // Which side an actor is on: the party (its players and their summons), or from an opponent's side theirs.
      const party=id=>friendly.has(rootOwner(id,r));
      const member=foe?id=>id===foe:id=>friendly.has(id);
      const ours=foe?id=>rootOwner(id,r)===foe:id=>friendly.has(id) || !!r[id]?.owner;
      const oursRoot=foe?ours:party;
      // A heal between the two sides of a PvP fight is nobody's (0.2.399). A meter before recorded a shield's absorb of
      // a hit as a heal by the attacker, of what was left of the shield: the party's shields as an opponent's heals on
      // it (in a recorded arena match a Templar's Nezekan's Shield, Poach and Guarding Seal at the moment of the
      // Ranger's hits), an opponent's as the party's heals on them. The shield's caster is in no record, so these are
      // left out of both sides' healing and counted. A log the app or the log server has read since then holds only
      // the count (``unattributed_heals``); an opponent's view counts the ones on or from them.
      const enemySide=id=>{const root=rootOwner(id,r);return !friendly.has(root) && r[root]?.kind==='enemy';};
      const stored=segment.unattributed_heals;
      let unattributed=stored?.records?{count:stored.records,amount:stored.amount || 0,skills:new Map(Object.entries(stored.skills || {}))}:null;
      if(modeOf(segment)==='pvp')events=events.filter(e=>{
        if(e.kind!=='heal' || !(party(e.source) && enemySide(e.target) || enemySide(e.source) && party(e.target)))return true;
        if(!foe || ours(e.source) || ours(e.target)){
          unattributed ||= {count:0,amount:0,skills:new Map()};unattributed.count++;unattributed.amount+=e.amount || 0;
          const skill=e.skill || e.skill_id || 'Unknown';unattributed.skills.set(skill,(unattributed.skills.get(skill) || 0)+1);}
        return false;});
      const enemy=foe?'':state.enemy;                // the enemy filter narrows the party's side only
      const seenDeaths=new Set();
      const rows=new Map();
      const row=id=>{const key=owner(id,r);if(!key)return null;if(!rows.has(key)) rows.set(key,{...(r[key] || {id:key,name:key}),damage:0,taken:0,healing:0,deaths:0,revives:0,hits:0,struck:0,heals:0});return rows.get(key);};
      for(const e of events) {
        if(e.kind==="death") {const key=e.target+":"+e.t;if(seenDeaths.has(key))continue;seenDeaths.add(key);if(member(e.target) || (!state.combine && ours(e.target) && r[e.target]?.owner)) {const p=row(e.target);if(p)p.deaths++;}continue;}
        if(e.kind==="revive") {if(member(e.target)) {const p=row(e.target);if(p)p.revives++;}continue;}
        if(e.kind==="damage") {
          if(ours(e.source) && (!enemy || isEnemy(e.target))) {const p=row(e.source);if(p){p.damage+=e.amount;p.hits++;}}
          // Friendly fire never happens: the recordings hold a summon's own strikes with its owner as the target (a
          // spirit's Basic Attack on its Spiritmaster, 0.2.393), which are no damage taken.
          if(ours(e.target) && !oursRoot(e.source) && (!enemy || isEnemy(e.source))) {const p=row(e.target);if(p){p.taken+=e.amount;p.struck++;}}
        }
        if(e.kind==="heal" && ours(e.source)) {const p=row(e.source);if(p){p.healing+=e.amount;p.heals++;}}
      }
      const outgoing=events.filter(e=>e.kind==='damage' && oursRoot(e.source) && !oursRoot(e.target));
      const firstDamage=outgoing.length?outgoing[0].t:0;
      const dpsDuration=Math.max(1,new Set(outgoing.map(e=>Math.floor(Math.max(0,e.t-firstDamage)))).size);
      return {segment,r,events,rows:[...rows.values()],friendly,dpsDuration,foe,ours,party,unattributed};
    }
    // A fight's PvP opponents: the enemy players in it, offered under Player beside the party.
    const opponentsOf=d=>modeOf(d.segment)==='pvp'?Object.values(d.r).filter(e=>e.kind==='enemy' && e.is_player && !d.friendly.has(e.id)):[];
    function visibleEvents(d) {
      return d.events.filter(e=>(!state.actor || owner(e.source,d.r)===state.actor || owner(e.target,d.r)===state.actor)
        && (!state.enemy || d.foe || e.kind!=="damage" || isEnemy(e.target) || isEnemy(e.source))
        && (state.pets || (!d.r[e.source]?.owner && !d.r[e.target]?.owner))
        && (state.metric==="summary" || (state.metric==="damage" && e.kind==="damage" && d.ours(e.source))
          || (state.metric==="taken" && e.kind==="damage" && d.ours(e.target)) || (state.metric==="healing" && e.kind==="heal") || (state.metric==="deaths" && e.kind==="death")));
    }
    function graph(d, events) {
      const duration=Math.max(d.segment.duration,1),step=Math.max(1,Math.ceil(duration/1200)),count=Math.ceil(duration/step),series={};
      const primary=state.metric==='healing'?'Healing':state.metric==='taken'?'Damage taken':'Damage done';
      for(const e of events) {
        if(e.kind==='death')continue;
        let actor,kind;
        if(e.kind==='heal'){actor=owner(e.source,d.r);kind='Healing';}
        else if(d.ours(e.source)){actor=owner(e.source,d.r);kind='Damage done';}
        else if(d.ours(e.target)){actor=owner(e.target,d.r);kind='Damage taken';}else continue;
        const key=actor+':'+kind;if(state.hidden.has(key))continue;
        const line=series[key] ||= {actor,kind,values:Array(count).fill(0)};
        const i=Math.max(0,Math.min(count-1,Math.floor(e.t/step)));
        line.values[i]+=(e.amount||0)/Math.max(.001,Math.min(step,duration-i*step));
      }
      const kinds=['Damage done','Healing','Damage taken'];
      const lines=Object.entries(series).sort(([,a],[,b])=>label(d.r[a.actor]).localeCompare(label(d.r[b.actor])) || String(a.actor).localeCompare(String(b.actor)) || kinds.indexOf(a.kind)-kinds.indexOf(b.kind)),total=Array(count).fill(0);
      for(const [,line] of lines)if(line.kind===primary)line.values.forEach((v,i)=>total[i]+=v);
      const roll=total.map((_,i)=>{let amount=0,seconds=0;for(let j=i;j>=0 && (i-j)*step<10;j--){const span=Math.min(step,duration-j*step,10-(i-j)*step);amount+=total[j]*span;seconds+=span;}return amount/Math.max(.001,seconds);});
      let maximum=1;for(const v of [...total,...roll])maximum=Math.max(maximum,v);
      if(state.graphMode==='players')for(const [,s] of lines)for(const v of s.values)maximum=Math.max(maximum,v);
      const x=t=>60+880*t/duration,y=v=>180-v*160/maximum;
      const grid=[0,.25,.5,.75,1].map(f=>`<path d="M60 ${180-f*160}H940" stroke="currentColor" opacity=".12"/><text x="52" y="${184-f*160}" text-anchor="end" fill="currentColor" font-size="11">${number(maximum*f)}</text>`).join('');
      const ticks=Array.from({length:7},(_,i)=>`<text x="${60+i*880/6}" y="205" text-anchor="middle" fill="currentColor" font-size="11">${clock(duration*i/6)}</text>`).join('');
      const bars=total.map((v,i)=>`<rect x="${x(i*step)}" y="${y(v)}" width="${Math.max(.5,880*Math.min(step,duration-i*step)/duration-1)}" height="${180-y(v)}" style="fill:var(--chart-bar,#39c2e047)"/>`).join('');
      const average=`<polyline points="${roll.map((v,i)=>`${x(Math.min(duration,(i+.5)*step))},${y(v)}`).join(' ')}" fill="none" style="stroke:var(--chart-line,#e8cf8e)" stroke-width="2"/>`;
      const paths=state.graphMode==='players'?lines.map(([,s])=>`<polyline fill="none" stroke="${color(d.r[s.actor]?.class)}" stroke-width="2" ${s.kind==='Damage taken'?'stroke-dasharray="7 4"':s.kind==='Healing'?'stroke-dasharray="2 3"':''} points="${s.values.map((v,i)=>`${x(Math.min(duration,(i+.5)*step))},${y(v)}`).join(' ')}"/>`).join(''):bars+average;
      // the red line: the bosses' HP, the filtered enemies', or in an opponent's view their own
      const health=(d.segment.health||[]).filter(s=>s.t>=0 && s.t<=duration && (d.foe?s.entity===d.foe:state.enemy?isEnemy(s.entity):bossEntity(d.r[s.entity])));
      const hpOf=d.foe?'their HP':'boss HP';
      let hpMax=1;for(const s of health)hpMax=Math.max(hpMax,s.max||s.current);
      const hp=[...new Set(health.map(s=>s.entity))].map(id=>`<polyline fill="none" stroke="#ef6262" stroke-width="1.5" points="${health.filter(s=>s.entity===id).map(s=>`${x(s.t)},${180-s.current*160/hpMax}`).join(' ')}"><title>${esc(label(d.r[id]))} HP (right scale)</title></polyline>`).join('');
      graphModel={duration,step,count,total,roll,lines,health,primary};
      return `<div class="cr-graph"><div class="row small"><label>Graph style <select data-graph-mode><option value="total" ${state.graphMode!=='players'?'selected':''}>Live style · bars + 10 s average</option><option value="players" ${state.graphMode==='players'?'selected':''}>Player series</option></select></label><span>${esc(primary)} per second · ${step}s buckets${health.length?` · red: ${hpOf}, right scale`:` · ${d.foe?'Their':'Boss'} HP: not recorded`}</span></div>
        <div class="cr-legend small" aria-label="Graph key">${state.graphMode==='players'?'<span>Class-colored lines: player rates · solid: damage done · dashed: damage taken · dotted: healing</span>':`<span><svg width="18" height="12" aria-hidden="true"><rect width="18" height="12" style="fill:var(--chart-bar,#39c2e047)"/></svg> Bars: total ${esc(primary.toLowerCase())} per second</span><span><svg width="24" height="12" aria-hidden="true"><path d="M0 6H24" style="stroke:var(--chart-line,#e8cf8e)" stroke-width="2"/></svg> Gold line: trailing 10-second average</span>`}${health.length?`<span><svg width="24" height="12" aria-hidden="true"><path d="M0 6H24" stroke="#ef6262" stroke-width="2"/></svg> Red line: ${hpOf} (right axis)</span>`:''}</div>
        <svg viewBox="0 0 1000 220" role="group" aria-label="Combat rate chart">${grid}${ticks}${paths}${hp}${health.length?`<text x="948" y="25" fill="#ef6262" font-size="11">${number(hpMax)}</text><text x="948" y="184" fill="#ef6262" font-size="11">0 HP</text>`:''}<path data-graph-cursor d="M60 20V180" stroke="currentColor" stroke-dasharray="3 3" visibility="hidden"/><rect data-graph-hit x="60" y="20" width="880" height="160" fill="transparent" tabindex="0" role="button" aria-label="Inspect graph time; use left and right arrow keys"/></svg>
        <div class="note small" data-graph-detail role="status">Hover or click the graph for rates. In Timeline view, click a time to move the timeline window there.</div><div class="cr-legend">${lines.map(([key,s])=>`<button class="btn small" data-series="${esc(key)}" style="color:${color(d.r[s.actor]?.class)}">${esc(label(d.r[s.actor]))} · ${s.kind}</button>`).join('')}<button class="btn small" data-showall>Show all series</button></div></div>`;
    }
    function latencyHTML(d) {
      const samples=(d.segment.ping || []).filter(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p[0]>=0&&p[0]<=d.segment.duration&&p[1]>=0&&p[1]<=60000);
      if(!samples.length)return '<p class="small muted">Recorder ping: not recorded for this encounter.</p>';
      const values=samples.map(p=>p[1]),avg=values.reduce((a,b)=>a+b,0)/values.length;
      let min=Infinity,max=0;for(const v of values){min=Math.min(min,v);max=Math.max(max,v);}
      const duration=Math.max(.001,d.segment.duration),scale=Math.max(1,max),x=t=>60+880*t/duration,y=v=>130-110*v/scale;
      const plotted=samples.filter((_,i)=>i%Math.max(1,Math.ceil(samples.length/1500))===0 || i===samples.length-1);
      const recorder=d.r[d.segment.ping_recorder];
      return `<section class="cr-graph"><h3>Recorder ping${recorder?' · '+esc(label(recorder)):''}</h3><p>Average ${avg.toFixed(1)} ms · Minimum ${min.toFixed(1)} ms · Maximum ${max.toFixed(1)} ms · ${number(samples.length)} samples</p><p class="small muted">${d.segment.ping_source==='passive_tcp_ack'?'Passive TCP acknowledgement RTT':'Recorded latency; measurement source unavailable'}. These samples describe the recording connection, not every party member or game action latency. Gaps have no samples; the average weights recorded samples equally.</p><svg viewBox="0 0 1000 160" role="img" aria-label="Recorder ping over encounter time"><text x="5" y="25" fill="currentColor" font-size="12">${scale.toFixed(1)} ms</text><text x="10" y="130" fill="currentColor" font-size="12">0 ms</text><path d="M60 20V130H940" fill="none" stroke="currentColor" opacity=".3"/>${plotted.map(p=>`<circle cx="${x(p[0])}" cy="${y(p[1])}" r="2.5" fill="#6bd7ef"><title>${clock(p[0],true)} · ${p[1].toFixed(1)} ms</title></circle>`).join('')}<text x="60" y="150" fill="currentColor" font-size="12">0:00</text><text x="900" y="150" fill="currentColor" font-size="12">${clock(duration)}</text></svg></section>`;
    }
    function bossHPHTML(d) {
      const bosses=(d.segment.entities || []).filter(e=>bossEntity(e) && (!state.enemy || isEnemy(e.id)));
      if(!bosses.length)return '';
      return '<h3>Remaining boss HP · latest recorded sample</h3>'+table(['Boss','Remaining HP','Observed maximum','Remaining %','Sample time'],bosses.map(b=>{
        const hp=(d.segment.health || []).filter(h=>h.entity===b.id && h.t<=d.segment.duration).sort((a,b)=>b.t-a.t)[0];
        return `<tr><td>${esc(b.name || b.id)}</td><td>${hp?number(hp.current):'Not recorded'}</td><td>${hp?.max?number(hp.max):'Not recorded'}</td><td>${hp?.max && hp.current<=hp.max?(100*hp.current/hp.max).toFixed(1)+'%':'Unavailable'}</td><td>${hp?clock(hp.t,true):'—'}</td></tr>`;
      }))+'<p class="small muted">HP is observed, not inferred from damage. A last positive sample does not establish the final outcome.</p>';
    }
    // What the analyzer calls an NPC the game data gives no name (aion2calc/combat/unnamed.py), or an older log's "???".
    const UNNAMED=/^(Unnamed (summon|NPC)|\?\?\?)$/;
    // A boss's add or clone the game data gives no name is the boss's clone, unless the community catalog names its
    // code (0.2.393).
    const addNameOf=e=>{const name=e?npcName(e):"";if(name&&!UNNAMED.test(name)&&!/^#\d+$/.test(name))return name;
      return (e?.mob_code!=null&&window.A2CommunityNames?.[String(e.mob_code)])||"Clone";};
    function encounters(d) {
      // One row per enemy name: a boss's forms and every spawn of an add are one row, its entities counted and
      // filtered together. A player (a PvP opponent) keeps a row of their own.
      const groups=new Map(),of=new Map();
      for(const e of (d.segment.entities || []).filter(e=>e.kind==="enemy")){
        const key=e.is_player?'id:'+e.id:'name:'+npcName(e);
        if(!groups.has(key))groups.set(key,{entity:e,ids:[],codes:new Set(),boss:false,damage:0,struck:0,first:Infinity,last:-Infinity});
        const g=groups.get(key);g.ids.push(e.id);if(e.mob_code!=null)g.codes.add(e.mob_code);g.boss=g.boss || bossEntity(e);of.set(e.id,g);
      }
      for(const x of d.events){
        for(const id of [x.source,x.target]){const g=of.get(id);if(g){g.first=Math.min(g.first,x.t);g.last=Math.max(g.last,x.t);}}
        if(x.kind!=="damage")continue;
        const hit=of.get(x.target),by=of.get(x.source);if(hit)hit.damage+=x.amount || 0;if(by && !hit)by.struck++;
      }
      const unnamed=g=>!g.entity.is_player && UNNAMED.test(npcName(g.entity));
      const all=[...groups.values()].sort((a,b)=>(b.boss-a.boss) || (b.damage-a.damage) || (a.first-b.first));
      // Unnamed summons nobody struck: a boss's own helpers (they strike the party; the party never fights them).
      const folded=all.filter(g=>unnamed(g) && !g.damage),shown=all.filter(g=>!folded.includes(g));
      const row=g=>{
        const e=g.entity,ids=g.ids.join(','),name=e.is_player?actorHTML(e):npcPortrait(e.mob_code)+esc(npcName(e));
        return `<tr><td>${name}${g.ids.length>1?` <span class="muted">×${g.ids.length}</span>`:''} <button class="btn small ${state.enemy===ids?'primary':''}" data-enemy-filter="${esc(ids)}">Filter${e.is_player?" (opponent)":g.boss?" (boss)":""}</button></td><td>${esc([...g.codes].join(', ') || 'Unknown')}</td><td>${number(g.damage)}</td><td>${g.first<=g.last?g.first.toFixed(1)+"–"+g.last.toFixed(1)+"s":"—"}</td></tr>`;
      };
      const head=["Enemy","Creature type","Damage received","Observed lifespan"];
      const struck=list=>list.reduce((n,g)=>n+g.struck,0);
      const named=shown.some(unnamed)?'<p class="small muted"><i>Unnamed summon</i> and <i>Unnamed NPC</i> are entities the game data gives no name, labelled by their kind: mostly what a boss summons for its attacks. Each row counts every one of that name.</p>':'';
      const n=folded.reduce((k,g)=>k+g.ids.length,0),hits=struck(folded),one=n===1;
      const noun=folded.every(g=>npcName(g.entity)==='Unnamed summon')?(one?'unnamed summon':'unnamed summons'):(one?'unnamed entity':'unnamed entities');
      const hidden=folded.length?`<details class="cr-folded"><summary>${number(n)} ${noun} the party never struck</summary><p class="small muted">The game data gives ${one?'it':'these'} no name. ${one?'It':'They'} took no damage${hits?` and struck the party ${number(hits)} time${hits===1?'':'s'}`:''}: part of the boss's attacks rather than enemies to fight.</p>${table(head,folded.map(row))}</details>`:'';
      return `<h3>Enemy encounters</h3>${table(head,shown.map(row))}${named}${hidden}<button class="btn small" data-clear-enemy>All enemies</button>`;
    }
    function timeline(d, events) {
      const duration=Math.max(1,d.segment.duration),span=Math.min(duration,Number(state.timelineWindow)||duration);
      state.timelineStart=Math.max(0,Math.min(Number(state.timelineStart)||0,duration-span));
      const start=state.timelineStart,end=start+span,width=Math.max(900,Math.min(8000,span*32));
      const inWindow=events.filter(e=>e.t>=start && (e.t<end || end===duration && e.t<=end));
      const ids=[...new Set(events.flatMap(e=>[owner(e.source,d.r),owner(e.target,d.r)]).filter(id=>id && d.ours(id)))];
      let omitted=0;
      const lanes=ids.filter(id=>!timelineHidden.has(id)).map(id=>{
        const controls=`<button class="btn small" data-timeline-collapse="${esc(id)}" aria-expanded="${!timelineCollapsed.has(id)}">${timelineCollapsed.has(id)?'Expand':'Collapse'}</button><button class="btn small" data-timeline-hide="${esc(id)}">Hide</button>`;
        if(timelineCollapsed.has(id))return `<div class="cr-lane cr-lane-collapsed" style="grid-template-columns:180px ${width}px"><div class="cr-lane-name" style="color:${color(d.r[id]?.class)}">${actorHTML(d.r[id])}</div><div class="row cr-lane-controls">${controls}<span class="small muted">Timeline collapsed</span></div></div>`;
        const all=inWindow.filter(e=>e.kind==='death'?state.deaths && owner(e.target,d.r)===id && (!state.combine||!d.r[e.target]?.owner):e.kind==='heal'?state.heals && owner(e.source,d.r)===id:state.skills && (state.metric==='taken'?owner(e.target,d.r)===id:owner(e.source,d.r)===id));
        const occupied=[-100,-100,-100];let marks='';
        for(const e of all) {
          const x=Math.max(0,Math.min(width-24,(e.t-start)*width/span));
          const lane=occupied.findIndex(last=>x>=last+25);
          if(e.kind!=='death' && lane<0){omitted++;continue;}
          const y=e.kind==='death'?2:3+lane*27;if(e.kind!=='death')occupied[lane]=x;
          const fill=e.kind==='death'?'#ef6262':e.kind==='heal'?'#58d68d':state.metric==='taken'?'#ed9863':color(d.r[id]?.class);
          const detail=esc(clock(e.t,true)+' · '+label(d.r[e.source])+' → '+label(d.r[e.target])+' · '+(e.skill||e.kind)+' · '+number(e.amount));
          const icon=e.kind==='death'?'':skillSource(e.skill_id);
          marks+=`<g class="cr-marker" data-effect-detail="${detail}" tabindex="0" role="button" aria-label="${detail}"><title>${detail}</title>${e.kind==='death'?`<path d="M${x+11} 0V84" stroke="${fill}" stroke-width="2"/><text x="${x}" y="20" fill="${fill}" font-size="21">✝</text>`:`<rect x="${x}" y="${y}" width="23" height="23" rx="2" fill="${fill}" opacity=".45"/><text x="${x+11}" y="${y+15}" text-anchor="middle" fill="currentColor" font-size="9">${esc(String(e.skill_id||e.kind).slice(-3))}</text>${icon?`<image data-skill-icon href="${esc(icon)}" x="${x+1}" y="${y+1}" width="21" height="21" preserveAspectRatio="xMidYMid meet" pointer-events="none"/>`:''}<path d="M${x} ${y+24}h23" stroke="${fill}" stroke-width="2"/>`}</g>`;
        }
        return `<div class="cr-lane" style="grid-template-columns:180px ${width}px"><div class="cr-lane-name" style="color:${color(d.r[id]?.class)}">${actorHTML(d.r[id])}<span class="cr-lane-controls">${controls}</span></div><svg class="cr-track" style="width:${width}px;height:84px" viewBox="0 0 ${width} 84" role="img" aria-label="${esc(label(d.r[id]))} recorded effects">${marks||'<text x="12" y="25" fill="currentColor" font-size="12">No effects in this window</text>'}</svg></div>`;
      }).join('');
      const tick=span<=30?1:span<=120?5:Math.ceil(span/120),major=tick*5;
      let ticks='';for(let t=Math.ceil(start/tick)*tick;t<=end;t+=tick){const x=(t-start)*width/span,long=Math.abs(t/major-Math.round(t/major))<.001;ticks+=`<path d="M${x} ${long?17:24}V32" stroke="currentColor" opacity=".6"/>${long?`<text x="${Math.max(22,Math.min(width-22,x))}" y="13" text-anchor="middle" fill="currentColor" font-size="11">${clock(t)}</text>`:''}`;}
      return `<h3>Recorded effect timeline</h3><details class="note"><summary>Player timeline visibility · ${ids.filter(id=>!timelineHidden.has(id)).length} / ${ids.length} shown</summary><p class="small muted">Display only; graphs, tables and recorded totals are unchanged. Preferences reset when changing encounters.</p><div class="row">${ids.map(id=>`<label><input type="checkbox" data-timeline-visible="${esc(id)}" ${timelineHidden.has(id)?'':'checked'}> ${esc(label(d.r[id]))}</label>`).join('')}<button class="btn small" data-timeline-show-all>Show all</button><button class="btn small" data-timeline-expand-all>Expand all</button></div></details><div class="row small"><label>Window <select data-timeline-window>${[15,30,60,120,0].map(v=>`<option value="${v}" ${v===Number(state.timelineWindow)?'selected':''}>${v?v+' seconds':'Full encounter'}</option>`).join('')}</select></label><button class="btn small" data-time-prev ${start<=0?'disabled':''}>Earlier</button><button class="btn small" data-time-next ${end>=duration?'disabled':''}>Later</button><label>Start <input type="number" data-time-start min="0" max="${Math.max(0,duration-span)}" step=".5" value="${start.toFixed(1)}"></label><span>${clock(start)}–${clock(end)}</span></div><input class="cr-time-scrub" data-time-scrub aria-label="Timeline window start" type="range" min="0" max="${Math.max(0,duration-span)}" step=".5" value="${start}">
        <p class="small muted">Icons are recorded hits/heals, not cast starts or durations. Three stacks separate nearby effects. Green: healing; red: deaths; orange: damage taken. ${omitted?number(omitted)+' crowded markers omitted in this window; zoom in or use Events for every effect.':''} Unavailable skill images keep an ID tile.</p>
        <div class="cr-timeline"><div class="cr-lane cr-ruler" style="grid-template-columns:180px ${width}px"><div class="cr-lane-name">Encounter time</div><svg class="cr-track cr-time-axis" style="width:${width}px;height:34px" viewBox="0 0 ${width} 34">${ticks}</svg></div>${lanes||'No timeline effects recorded for these filters.'}</div><div class="note" data-effect-panel role="status">${esc(timelineDetail||'Hover, focus or click a skill icon to inspect its effect.')}</div><div class="cr-effect-tooltip" data-effect-tooltip role="tooltip" hidden></div>`;
    }
    function classificationHTML(d) {
      const c=d.segment.classification;if(!c)return '';
      const labels={catalog_match:'Catalog match',map_match:'Map match',ambiguous:'Partial match',conflict:'Conflicting evidence',unavailable:'Not identified'};
      return `<details class="note"><summary>Automatic encounter context · ${esc(labels[c.status]||c.status)}${c.basis==='npc_only'?' · NPC-only suggestion':''}</summary><p>${esc(c.note)}</p><p>Recorded map: ${esc(c.recorded_map_id||'not recorded')} · Recorded instance: ${esc(c.recorded_instance_id||'not recorded')} · Catalog instance candidate: ${esc(c.catalog_instance_id||'not identified')} · Basis: ${esc((c.basis||'none').replaceAll('_',' '))}.</p>${[...(c.conflicts||[]),...(c.ambiguities||[])].map(v=>`<p>${esc(v)}</p>`).join('')}${(c.npcs||[]).length?table(['Recorded NPC ID','Catalog instance','Category','Tier'],c.npcs.map(r=>`<tr><td>${esc(r.npc_id)}</td><td>${esc(r.instance_id)}</td><td>${esc(r.category||'Unavailable')}</td><td>${esc(r.tier||'Unavailable')}</td></tr>`)):''}${c.omitted_npcs?`<p>${number(c.omitted_npcs)} additional NPC rows omitted.</p>`:''}</details>`;
    }

    function catalogHTML(d) {
      const c=doc.encounter_insights?.segments?.find(s=>s.segment===state.segment)?.catalog;
      if(!c)return '';
      return `<details class="note"><summary>Mapping coverage · ${c.unmapped.length}${c.omitted?'+':''} unresolved catalog IDs · ${number(c.npc_entities_without_type)} missing NPC types</summary><p>${esc(c.note)}</p><p>Catalog ${esc(c.catalog_revision)} · Map ${esc(c.map_id || 'not recorded')} · Instance ${esc(c.instance_id || 'not recorded')} · ${number(c.npc_entities_without_type)} enemy references have no NPC type. ${c.omitted?`${number(c.omitted)} additional IDs omitted.`:''}</p>${c.catalog_source?.revision?`<p class="small muted">Mapping source: ${esc(c.catalog_source.repository)} · commit ${esc(c.catalog_source.revision.slice(0,12))} · checked ${esc(c.catalog_source.checked_at || 'not recorded')}. English table hashes ${c.catalog_source.english_tables_match_source===true?'match the source snapshot':'not confirmed against the source snapshot'}. Community catalog; game-version association ${esc(c.catalog_source.game_build || 'not established')}.</p>`:''}${table(['Kind','Recorded ID','Entity references','Recorded effects'],c.unmapped.map(r=>`<tr><td>${esc(r.kind)}</td><td>${esc(r.code)}</td><td>${number(r.entity_count)}</td><td>${number(r.effects)}</td></tr>`))}${c.unidentified_entities?.length?`<h4>Enemy references without an NPC type</h4><p class="small muted">These actor references apply only to this recorded session. They are not NPC catalog IDs; a supported spawn/identity record is needed to identify them. ${c.unidentified_omitted?number(c.unidentified_omitted)+' additional references omitted.':''}</p>${table(['Session actor reference','Recorded effects'],c.unidentified_entities.map(r=>`<tr><td>${esc(r.entity)}</td><td>${r.effects==null?'Unavailable':number(r.effects)}</td></tr>`))}`:''}<button class="btn small" data-export-mappings>Export mapping report</button><span data-mapping-status role="status"></span></details>`;
    }
    function insightsHTML(d) {
      const analysis=doc.encounter_insights, s=analysis?.segments?.find(s=>s.segment===state.segment);
      if(!s)return '<p class="note">Encounter insights are unavailable in this older view. Reopen the local file with the updated app, or update the sharing server.</p>';
      const selected=id=>!state.actor || owner(id,d.r)===state.actor;
      const pet=id=>!state.pets && !!d.r[id]?.owner;
      const ability=r=>esc(r.skill || r.name || r.skill_id || 'Unknown ability');
      const omitted=Object.entries(s.omitted || {}).filter(([,n])=>n).map(([key,n])=>`${n} ${key} rows`).join(', ');
      return `<details open class="note"><summary>Encounter insights · observed evidence</summary><p>${esc(analysis.note)} Player and pet filters apply to effect rows; enemy/metric/graph filters do not change these encounter-wide summaries. Pets retain their own source labels, even with owner grouping enabled. HP milestones describe all marked bosses.</p>
        ${omitted || s.omitted_opening?`<p>Session detail limits omitted: ${esc(omitted)}${s.omitted_opening?` · ${s.omitted_opening} opening effects`:''}. Filters apply after limits; use Events for retained underlying effects.</p>`:''}
        <h4>Evidence coverage</h4><p class="small muted">Counts describe this retained encounter. Not recorded does not prove an effect never happened. Missing attribution can limit player-specific summaries.</p>
        ${s.capabilities?table(['Evidence','Status','Records','Basis'],s.capabilities.map(r=>`<tr><td>${esc(r.feature)}</td><td>${r.records===null?'Unavailable':r.records>0?'Recorded':'Not recorded'}</td><td>${r.records===null?'—':number(r.records)}</td><td>${esc(r.basis)}</td></tr>`)):'<p>Update the sharing server or reopen the file with the updated app for evidence coverage and pressure summaries.</p>'}
        ${s.pressure?`<h4>Peak recorded pressure windows</h4><p class="small muted">${esc(s.pressure.note)}</p><p class="small muted">${number(s.pressure.death_boundary_effect_references)} actor/metric effect references excluded at death timestamps; ${number(s.pressure.outside_duration_effects)} effects outside encounter duration excluded. ${number(s.pressure.omitted_windows)} window rows and ${number(s.pressure.omitted_incoming)} incoming-ability rows omitted before filters.</p>
        ${table(['Actor','Metric','Window','Start → end','Observed span','Recorded amount','Effects','Recorded healing received'],s.pressure.windows.filter(r=>selected(r.actor)&&!pet(r.actor)).map(r=>`<tr><td>${actorHTML(d.r[r.actor])}</td><td>${esc({damage_done:'Damage done',healing_done:'Healing done',damage_taken:'Damage taken'}[r.metric] || r.metric)}</td><td>${number(r.window_s)}s</td><td>${r.start_s.toFixed(3)} → ${r.end_s.toFixed(3)}s</td><td>${r.observed_span_s.toFixed(3)}s</td><td>${number(r.amount)}</td><td>${number(r.effects)}</td><td>${r.recorded_healing==null?'—':number(r.recorded_healing)+' · '+number(r.healing_effects)+' effects'}</td></tr>`))}
        <h4>Incoming abilities</h4><p class="small muted">Recorded damage by source, recipient and ability across this encounter. Largest hit is one recorded damage effect. Totals retain effects at death timestamps; peak windows exclude those ambiguous boundaries. No killing blow or avoidability is inferred.</p>
        ${table(['Source','Recipient','Ability','Recorded amount','Effects','Largest hit','First → last'],s.pressure.incoming.filter(r=>selected(r.target)&&!pet(r.target)&&!pet(r.source)).map(r=>`<tr><td>${actorHTML(d.r[r.source])}</td><td>${actorHTML(d.r[r.target])}</td><td>${ability(r)}</td><td>${number(r.amount)}</td><td>${number(r.effects)}</td><td>${number(r.largest_hit)}</td><td>${r.first.toFixed(3)} → ${r.last.toFixed(3)}s</td></tr>`))}`:''}
        <h4>Boss HP milestones</h4><p class="small muted">First recorded sample at or below each threshold. A capture starting late can show several thresholds at the same time. No interpolation, named phase or exact crossing time is inferred; raw HP without an observed maximum cannot establish percentages.</p>
        ${table(['Boss','Threshold','First observed sample','Observed HP'],s.milestones.map(r=>`<tr><td>${esc(label(d.r[r.entity]))}</td><td>≤ ${r.threshold_pct}%</td><td>${r.t.toFixed(3)}s</td><td>${number(r.current)} / ${number(r.max)} (${r.observed_pct.toFixed(1)}%)</td></tr>`))}
        <h4>Healing relationships</h4><p class="small muted">${s.healing_without_source} healing effects lack a source; ${s.healing_without_target} lack a recipient. These are excluded from pairs, not assigned to a player. Recorded amounts include overheal; effective healing on players is below.</p>
        ${table(['Healer','Recipient','Recorded amount','Effects'],s.healing.filter(r=>(selected(r.source)||selected(r.target))&&!pet(r.source)&&!pet(r.target)).map(r=>`<tr><td>${actorHTML(d.r[r.source])}</td><td>${actorHTML(d.r[r.target])}</td><td>${number(r.amount)}</td><td>${r.effects}</td></tr>`))}
        ${s.healing_effect?(()=>{const h=s.healing_effect,c=h.check,over=r=>`${number(r.overheal)}${r.overheal_pct==null?'':` <span class="small muted">${r.overheal_pct.toFixed(1)}%</span>`}`;return `<h4>Effective healing and overheal</h4><p class="small muted">An instant heal on a player restores at most the HP they are missing: that part is effective healing, the rest overheal. Both come from the party HP feed (the target's last HP reading before the heal, and their maximum HP); a heal with no earlier reading or no known maximum is counted under <i>No reading</i>. Heals over time and shields are listed apart and not measured (shields by their records from 0.2.399, else from the skill descriptions; potions heal over time). A log recorded with 0.2.399 or later holds each tick and each absorb, credited to the caster. An older one holds the whole heal over time or shield when it was cast and then, at each tick or absorb, what was left of it: since 0.2.404 its heals over time are read as what each tick took, and its shields still read high.${d.segment.heals_over_time?.records?` Here ${number(d.segment.heals_over_time.records)} heal-over-time records were rebuilt, ${number(d.segment.heals_over_time.amount)} as recorded, ${number(d.segment.heals_over_time.rebuilt)} as the ticks took.`:''} Check, per read that healed a player: the HP after it matched the HP before plus its effective healing ${number(c.exact)} times in full and ${number(c.capped)} times topped up to maximum HP; ${number(c.other)} reads had other changes in between (damage, ticks) and ${number(c.unchecked)} could not be checked.</p>
        ${table(['Healer','Recorded','Effective','Overheal','Over time','Shields','No reading'],h.healers.filter(r=>selected(r.source)&&!pet(r.source)).map(r=>`<tr><td>${actorHTML(d.r[r.source])}</td><td>${number(r.amount)}</td><td>${number(r.effective)}</td><td>${over(r)}</td><td>${number(r.over_time)}</td><td>${number(r.shield)}</td><td>${number(r.unknown)}</td></tr>`))}
        ${table(['Healer','Recipient','Recorded','Effective','Overheal','Over time','Shields'],h.pairs.filter(r=>(selected(r.source)||selected(r.target))&&!pet(r.source)).map(r=>`<tr><td>${actorHTML(d.r[r.source])}</td><td>${actorHTML(d.r[r.target])}</td><td>${number(r.amount)}</td><td>${number(r.effective)}</td><td>${over(r)}</td><td>${number(r.over_time)}</td><td>${number(r.shield)}</td></tr>`))}${h.omitted_pairs?`<p class="small muted">${number(h.omitted_pairs)} smaller pairs are not listed.</p>`:''}`;})():''}
        <h4>Imported buff windows</h4><p class="small muted">Overlapping windows for the same buff/recipient are merged and clipped to the encounter. Uptime uses total encounter duration. Overlap uses recipient outgoing damage at or after the window start and before its end. It excludes pets and does not measure damage caused by the buff. Buff caster and live buff coverage are unavailable. ${s.invalid_buff_windows} empty/reversed/outside windows excluded.</p>
        ${table(['Recipient','Buff','Observed duration','Encounter uptime','Merged windows','Overlapping damage','Damage effects','Recipient encounter damage'],s.buffs.filter(r=>selected(r.player)&&!pet(r.player)).map(r=>`<tr><td>${actorHTML(d.r[r.player])}</td><td>${ability(r)}</td><td>${r.seconds.toFixed(2)}s</td><td>${r.uptime_pct===null?'Unavailable':r.uptime_pct.toFixed(1)+'%'}</td><td>${r.windows}</td><td>${r.overlap_damage==null?'Unavailable':number(r.overlap_damage)}</td><td>${r.overlap_effects==null?'Unavailable':number(r.overlap_effects)}</td><td>${r.recipient_damage_total==null?'Unavailable':number(r.recipient_damage_total)}</td></tr>`))}
        <h4>Observed ability effects</h4><p class="small muted">Counts describe effects, not casts. First/last timestamps are observed effect times, not cooldown usage or action uptime.</p>
        ${table(['Source','Ability','Kind','Effects','Recorded amount','First → last'],s.skills.filter(r=>selected(r.source)&&!pet(r.source)).map(r=>`<tr><td>${actorHTML(d.r[r.source])}</td><td>${ability(r)}</td><td>${esc(r.kind)}</td><td>${r.effects}</td><td>${number(r.amount)}</td><td>${r.first.toFixed(3)} → ${r.last.toFixed(3)}s</td></tr>`))}
        <h4>Opening effect sequence</h4><p class="small muted">First 20 retained effects per player or pet, capped at 100 per encounter. This is an observed sequence, not a recommended rotation. Equal timestamps do not prove order.</p>
        ${table(['Time','Source','Target','Ability','Kind','Amount'],s.opening.filter(r=>selected(r.source)&&!pet(r.source)).map(r=>`<tr><td>${r.t.toFixed(3)}s</td><td>${actorHTML(d.r[r.source])}</td><td>${actorHTML(d.r[r.target])}</td><td>${ability(r)}</td><td>${esc(r.kind)}</td><td>${number(r.amount)}</td></tr>`))}
      </details>`;
    }
    // Casts, buff and debuff windows, crowd control and the break gauge: the game's own records,
    // kept by the live meter since 0.2.306 and summarised in encounter_insights.actions. Pets act on
    // their own, so the rotation lists players only.
    const signedClock=t=>(t<0?'−':'')+clock(Math.abs(t),true);
    const cooldownText=ms=>ms==null?'—':(ms/1000).toFixed(ms<10000?1:0)+'s';
    const pct=v=>v==null?'—':v.toFixed(1)+'%';
    const skillCell=r=>{const icon=skillSource(r.skill_id);return `${icon?`<img class="cr-skill-icon" src="${esc(icon)}" alt="" width="18" height="18" loading="lazy" onerror="this.remove()"> `:''}${esc(r.skill || r.skill_id || 'Unknown skill')}`;};
    const endedText={expired:'Ran its duration',removed:'Removed early'};
    // A family zeroes the rank/spec digits; class system actions (dodge, weapon equip: "xx00") stay whole.
    const family=id=>Math.floor(id/10000)%100===0?id:Math.floor(id/10000)*10000;
    // One press can send several records of a skill: the cast, which carries the skill's cooldown,
    // then follow-up parts without one. Keep the cooldown-bearing records when the skill has a
    // cooldown, else its aimed records; a skill with neither is a proc or passive effect.
    function presses(casts) {
      const groups=new Map();
      for(const c of casts){const key=c.source+'|'+family(c.skill_id);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(c);}
      const out=[];
      for(const rows of groups.values()) {
        rows.sort((a,b)=>a.t-b.t);
        const timed=rows.filter(c=>c.cooldown_ms),aimed=rows.filter(c=>c.target);
        const kind=timed.length||aimed.length?'skill':'proc',pick=timed.length?timed:aimed.length?aimed:rows;
        pick.forEach((c,i)=>{if(i===0||c.t-pick[i-1].t>0.25)out.push({...c,kind});});
      }
      return out.sort((a,b)=>a.t-b.t);
    }
    // An opponent's casts summarised as the analyzer summarises the party's (actions.rotation, which reads the party's
    // only): each skill's presses, the cooldown the game sent, how many fit from the first press to the end, the gaps
    // and the cast time. The live meter records a PvP opponent's casts since 0.2.398, with no cast time (the game sends
    // cast ends for the recording player alone); an older log holds none.
    function rotationOf(segment, id) {
      const duration=Math.max(.001,segment.duration),median=v=>{v=v.slice().sort((a,b)=>a-b);return v.length?v[v.length>>1]:null;},groups=new Map();
      for(const c of presses((segment.casts || []).filter(c=>c.source===id))){const key=family(c.skill_id);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(c);}
      const skills=[],dodges=[];let casts=0,procs=0;
      for(const rows of groups.values()){
        const times=rows.map(c=>c.t),gaps=times.slice(1).map((t,i)=>t-times[i]),cooldown=median(rows.filter(c=>c.cooldown_ms).map(c=>c.cooldown_ms));
        const possible=cooldown>=1000?Math.floor(Math.max(0,duration-Math.max(0,times[0])-.5)/(cooldown/1000))+1:null,skill=rows[0].skill || String(rows[0].skill_id);
        if(rows[0].kind==='skill')casts+=rows.length;else procs+=rows.length;
        if(skill==='Dodge')dodges.push({source:id,count:rows.length});
        skills.push({source:id,skill_id:rows[0].skill_id,skill,kind:rows[0].kind,casts:rows.length,first:times[0],last:times[times.length-1],
          average_gap:gaps.length?gaps.reduce((a,b)=>a+b,0)/gaps.length:null,cooldown_ms:cooldown,possible,usage_pct:possible?Math.min(100,100*rows.length/possible):null,
          cast_ms:median(rows.filter(c=>c.cast_ms!=null).map(c=>c.cast_ms))});
      }
      return {totals:skills.length?[{source:id,casts,procs,per_minute:60*casts/duration}]:[],skills:skills.sort((a,b)=>b.casts-a.casts),chains:[],dodges};
    }
    // An opponent's effect windows merged per recipient and effect, as the analyzer merges the party's (actions.effects):
    // from each application to its removal, or to its stated duration when no removal was recorded; overlaps count once.
    function effectGroups(list, duration) {
      duration=Math.max(.001,duration);const groups=new Map();
      for(const x of list){const key=x.target+'|'+family(x.skill_id);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(x);}
      return [...groups.values()].map(rows=>{
        let seconds=0,start=0,end=null;
        for(const [a,b] of rows.map(x=>[Math.max(0,x.t),Math.min(duration,x.end)]).filter(([a,b])=>b>a).sort((m,n)=>m[0]-n[0])){if(end!==null && a<=end)end=Math.max(end,b);else{if(end!==null)seconds+=end-start;start=a;end=b;}}
        if(end!==null)seconds+=end-start;
        const by=new Map();for(const x of rows)by.set(x.source || '',(by.get(x.source || '') || 0)+1);
        return {target:rows[0].target,skill_id:rows[0].skill_id,skill:rows[0].skill || String(rows[0].skill_id),applications:rows.length,seconds,uptime_pct:100*seconds/duration,
          sources:[...by].sort((m,n)=>n[1]-m[1]).slice(0,5).map(([source,applications])=>({source:source || null,applications}))};
      }).sort((a,b)=>b.seconds-a.seconds);
    }
    // the casts behind a player's or an opponent's Skills, Cast timeline and Rotation
    const rotationFor=d=>d.foe?rotationOf(d.segment,d.foe):actionsOf().rotation;
    const NO_FOE_CASTS='Their casts are not recorded in this log: the live meter records an opponent\'s casts since 0.2.398, once the game has named them. <i>Abilities</i> lists each skill they hit with, and the Timeline view each hit.';
    function castTimeline(d, rotation) {
      const players=d.foe?new Set([d.foe]):new Set((doc.players || []).map(p=>p.id));
      const shown=presses((d.segment.casts || []).filter(c=>players.has(c.source) && (!state.actor || c.source===state.actor))).filter(c=>!state.hideProcs || c.kind==='skill');
      const ids=[...new Set(rotation.totals.map(r=>r.source))].filter(id=>!state.actor || id===state.actor);
      if(!ids.length)return '';
      const start=Math.min(0,...shown.map(c=>c.t)),end=Math.max(d.segment.duration,...shown.map(c=>c.t)),span=Math.max(1,end-start);
      const width=Math.round(Math.max(900,Math.min(24000,span*36)));   // ~36 px a second: room for 2 presses a second per row
      const x=t=>(t-start)*(width-20)/span;
      const lanes=ids.map(id=>{
        const occupied=[-100,-100,-100];let marks='',omitted=0;
        for(const c of shown.filter(c=>c.source===id)) {
          const left=x(c.t),lane=occupied.findIndex(last=>left>=last+17);
          if(lane<0){omitted++;continue;}
          occupied[lane]=left;
          const y=4+lane*19,fill=c.kind==='proc'?'#8a93a6':color(d.r[id]?.class),icon=skillSource(c.skill_id);
          const detail=esc([signedClock(c.t),c.skill || c.skill_id,c.target?'→ '+label(d.r[c.target]):'',c.cooldown_ms?'cooldown '+cooldownText(c.cooldown_ms):'',c.cast_ms!=null?'cast '+c.cast_ms+' ms':'',c.kind==='proc'?'proc or passive':''].filter(Boolean).join(' · '));
          marks+=`<g class="cr-marker" tabindex="0" aria-label="${detail}"><title>${detail}</title><rect x="${left}" y="${y}" width="16" height="16" rx="2" fill="${fill}" opacity=".45"/>${icon?`<image href="${esc(icon)}" x="${left+1}" y="${y+1}" width="14" height="14" pointer-events="none"/>`:''}${c.cast_ms!=null?`<path d="M${left} ${y+17}h${Math.max(2,c.cast_ms/1000*(width-20)/span)}" stroke="${fill}" stroke-width="2"/>`:''}</g>`;
        }
        return `<div class="cr-lane" style="grid-template-columns:180px ${width}px"><div class="cr-lane-name" style="color:${color(d.r[id]?.class)}">${actorHTML(d.r[id])}${omitted?`<span class="small muted"> ${omitted} not drawn (overlap)</span>`:''}</div><svg class="cr-track" style="width:${width}px;height:64px" viewBox="0 0 ${width} 64" role="img" aria-label="${esc(label(d.r[id]))} casts">${marks||'<text x="12" y="25" fill="currentColor" font-size="12">No casts recorded</text>'}</svg></div>`;
      }).join('');
      const tick=span<=120?5:span<=600?10:30;
      let ticks='';for(let t=Math.ceil(start/tick)*tick;t<=end;t+=tick){const px=x(t);ticks+=`<path d="M${px} 18V30" stroke="currentColor" opacity=".6"/><text x="${Math.max(18,Math.min(width-18,px))}" y="13" text-anchor="middle" fill="currentColor" font-size="11">${signedClock(t).replace(/\.\d+$/,'')}</text>`;}
      return `<h4>Cast timeline</h4><p class="small muted">Each skill press across the fight; hover a cast for its time, target and cooldown. The line under a cast is how long it locked the caster, recorded for the player who made the recording only. Casts before the pull show at negative times.</p><label class="small"><input type="checkbox" data-control="hideProcs" ${state.hideProcs?'checked':''}> Hide procs and passive effects</label><div class="cr-timeline"><div class="cr-lane cr-time-axis" style="grid-template-columns:180px ${width}px"><div></div><svg class="cr-track cr-time-axis" style="width:${width}px;height:32px" viewBox="0 0 ${width} 32" aria-hidden="true">${ticks}</svg></div>${lanes}</div>`;
    }
    function gaugeChart(d, boss) {
      const rows=(d.segment.gauge || []).filter(g=>g.entity===boss.entity).sort((a,b)=>a.t-b.t);
      if(rows.length<2)return '';
      const duration=Math.max(1,d.segment.duration),W=1000,H=110,px=t=>Math.max(0,Math.min(W,t*W/duration)),py=g=>H-4-(H-8)*Math.max(0,Math.min(1,g.current/(g.max||1)));
      const points=rows.map(g=>`${px(g.t).toFixed(1)},${py(g).toFixed(1)}`).join(' ');
      const shade=boss.breaks.map(b=>`<rect x="${px(b.t).toFixed(1)}" y="0" width="${Math.max(2,px(b.end)-px(b.t)).toFixed(1)}" height="${H}" fill="#f0c36a" opacity=".22"><title>Broken ${signedClock(b.t)} → ${signedClock(b.end)} (${b.seconds.toFixed(1)}s)</title></rect>`).join('');
      return `<svg class="cr-gauge" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Break gauge over the fight">${shade}<polyline points="${points}" fill="none" stroke="#e3b35a" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>`;
    }
    // The actions the analyzer read from this encounter's records (encounter_insights, analyzer 0.2.306 and later).
    const actionsOf=()=>doc.encounter_insights?.segments?.find(s=>s.segment===state.segment)?.actions;
    // Why an encounter's casts cannot be shown, or '' when they can.
    function castsMissing(d) {
      if((doc.meta?.reconstruction?.omitted_actions || []).length)return '<p class="small muted">This combined review leaves out the casts: across these parts they exceed what one review can hold. Open a single part to see them.</p>';
      if(d.foe)return (d.segment.casts || []).some(c=>c.source===d.foe)?'':`<p class="small muted">${NO_FOE_CASTS}</p>`;
      const s=actionsOf();
      if(!s || !(d.segment.casts || []).length)return `<p class="small muted">Skill casts are not recorded for this encounter. The live meter records them since 0.2.306${s?'':'; reopen the file with the updated app, or update the sharing server, to see them'}.</p>`;
      return '';
    }
    function skillsHTML(d) {
      const missing=castsMissing(d);if(missing)return missing;
      const r=rotationFor(d),mine=id=>!state.actor || id===state.actor;
      return `<p class="small muted">Casts are the game's own cast records. Cooldown usage compares the casts made with how many fit between the first cast and the end of the fight at the cooldown the game sent (cooldown reduction included). It does not judge priorities or account for mechanics that stop you casting.</p><label class="small"><input type="checkbox" data-control="hideProcs" ${state.hideProcs?'checked':''}> Hide procs and passive effects</label>
          ${table(['Player','Skill','Casts','Average gap','Cooldown','Cooldown usage','Cast time','First → last'],r.skills.filter(k=>mine(k.source) && (!state.hideProcs || k.kind==='skill')).map(k=>`<tr><td>${actorHTML(d.r[k.source])}</td><td>${skillCell(k)}${k.kind==='proc'?' <span class="small muted">proc</span>':''}</td><td>${number(k.casts)}</td><td>${k.average_gap==null?'—':k.average_gap.toFixed(1)+'s'}</td><td>${cooldownText(k.cooldown_ms)}</td><td>${k.possible?`${number(k.casts)} of ${number(k.possible)} · ${pct(k.usage_pct)}`:'—'}</td><td>${k.cast_ms==null?'—':number(k.cast_ms)+' ms'}</td><td>${signedClock(k.first)} → ${signedClock(k.last)}</td></tr>`))}`;
    }
    function castsHTML(d) {
      return castsMissing(d) || castTimeline(d,rotationFor(d)) || '<p class="small muted">No skill casts by the selected player in this encounter.</p>';
    }
    function actionsHTML(d) {
      const s=doc.encounter_insights?.segments?.find(s=>s.segment===state.segment)?.actions,seg=d.segment;
      const recorded=(seg.casts || []).length+(seg.effects || []).length+(seg.gauge || []).length+(seg.resources || []).length+(seg.npc_casts || []).length;
      if((doc.meta?.reconstruction?.omitted_actions || []).length)return '<p class="small muted">This combined review leaves out the casts, buffs and break gauge: across these parts they exceed what one review can hold. Open a single part to see them.</p>';
      if(!s || !recorded)return `<p class="small muted">Casts, buffs and debuffs, crowd control and the break gauge are not recorded for this encounter. The live meter records them since 0.2.306${s?'':'; reopen the file with the updated app, or update the sharing server, to see them'}.</p>`;
      const tabs=[["rotation","Rotation"],["effects","Buffs & debuffs"],["cc","Crowd control"],["stagger","Break gauge"],["boss","Boss casts"],["contribution","Buff contribution"],["","Hide"]];
      const mine=id=>!state.actor || id===state.actor;
      const omitted=Object.entries(s.omitted_actions || {}).filter(([,n])=>n).map(([key,n])=>`${number(n)} ${key.replaceAll('_',' ')} rows`).join(', ');
      let body='';
      if(state.actions==='rotation') {
        const r=rotationFor(d),dodges=new Map(r.dodges.map(x=>[x.source,x.count]));
        body=d.foe && !r.totals.length?`<p class="small muted">${NO_FOE_CASTS}</p>`:`<p class="small muted">Casts are the game's own cast records.</p>
          ${table(['Player','Skill casts','Casts per minute','Procs and passives','Dodges'],r.totals.filter(t=>mine(t.source)).map(t=>`<tr><td>${actorHTML(d.r[t.source])}</td><td>${number(t.casts)}</td><td>${t.per_minute.toFixed(1)}</td><td>${number(t.procs)}</td><td>${number(dodges.get(t.source)||0)}</td></tr>`))}
          ${(s.mp || []).some(m=>mine(m.entity))?`<h4>MP</h4><p class="small muted">The recording player's MP: the game sends no one else's. Spent is the sum of every drop (mostly skill costs); restored is regeneration and MP-restoring skills. Below 20% is the time under a fifth of the maximum.</p>${table(['Player','Start → end','Lowest','Maximum','Spent','Spent per minute','Restored','Below 20%'],s.mp.filter(m=>mine(m.entity)).map(m=>`<tr><td>${actorHTML(d.r[m.entity])}</td><td>${number(m.start)} → ${number(m.end)}</td><td>${number(m.lowest)}</td><td>${number(m.max)}${m.max_from_record?'':' <span class="small muted">highest reading</span>'}</td><td>${number(m.spent)}</td><td>${m.spent_per_minute==null?'—':number(m.spent_per_minute)}</td><td>${number(m.restored)}</td><td>${m.seconds_low.toFixed(1)}s <span class="small muted">${pct(m.low_pct)}</span></td></tr>`))}`:''}
          <p class="small muted">Each skill's casts and the cast timeline are under <i>Abilities and skills</i> above.</p>
          ${r.chains.length?`<h4>Chain skills</h4><p class="small muted">How often the chain skill followed while its window was open (recorded for the player who made the recording).</p>${table(['Player','Chain skill','Windows opened','Followed','Follow rate'],r.chains.filter(c=>mine(c.player)).map(c=>`<tr><td>${actorHTML(d.r[c.player])}</td><td>${skillCell({skill:c.next,skill_id:c.next_id})}</td><td>${number(c.opened)}</td><td>${number(c.used)}</td><td>${pct(c.used_pct)}</td></tr>`))}`:''}`;
      } else if(state.actions==='effects') {
        const sources=x=>x.sources.map(v=>v.source?`${actorHTML(d.r[v.source])} ×${v.applications}`:`Not recorded ×${v.applications}`).join(' ');
        const rows=list=>list.filter(x=>mine(x.target) || x.sources.some(v=>mine(v.source))).map(x=>`<tr><td>${actorHTML(d.r[x.target])}${x.boss?' <span class="small muted">boss</span>':''}</td><td>${skillCell(x)}</td><td>${pct(x.uptime_pct)}</td><td>${x.seconds.toFixed(1)}s</td><td>${number(x.applications)}</td><td>${sources(x)}</td></tr>`);
        const windows=`<p class="small muted">Windows run from each effect's application to its removal, or to its stated duration when no removal was recorded. Overlapping applications on the same target count once. Uptime is over the whole encounter.</p>`;
        if(d.foe){
          // an opponent's, from the fight's effect records: on them by themselves or their side, on them by the party, and by them
          const fx=seg.effects || [],onThem=x=>d.ours(x.target),byParty=x=>!!x.source && d.party(x.source),groups=list=>effectGroups(list,seg.duration);
          const imported=(seg.buffs || []).filter(b=>b.player===d.foe);
          body=!fx.length && !imported.length?'<p class="small muted">Buffs and debuffs are not recorded for this encounter.</p>':`${windows}
            <h4>Buffs on them</h4>${table(['Recipient','Buff','Uptime','Time','Applications','Given by'],rows(groups(fx.filter(x=>onThem(x) && !byParty(x)))))}
            <h4>Your party's effects on them</h4>${table(['Recipient','Effect','Uptime','Time','Applications','Applied by'],rows(groups(fx.filter(x=>onThem(x) && byParty(x)))))}
            <h4>Their effects on others</h4>${table(['Recipient','Effect','Uptime','Time','Applications','Source'],rows(groups(fx.filter(x=>!!x.source && d.ours(x.source) && !onThem(x)))))}
            ${imported.length?`<h4>Imported buff windows</h4>${table(['Buff','Start → end'],imported.map(b=>`<tr><td>${skillCell({skill:b.name,skill_id:b.skill_id})}</td><td>${signedClock(b.start)} → ${signedClock(b.end)}</td></tr>`))}`:''}`;
        } else body=`${windows}
          <h4>Buffs on the party</h4>${table(['Recipient','Buff','Uptime','Time','Applications','Given by'],rows(s.buffs))}
          <h4>Debuffs on enemies</h4>${table(['Enemy','Debuff','Uptime','Time','Applications','Applied by'],rows(s.debuffs))}
          <h4>Enemy effects on the party</h4>${table(['Recipient','Effect','Uptime','Time','Applications','Source'],rows(s.incoming))}`;
      } else if(state.actions==='cc') {
        const ccRow=(c,...who)=>`<tr><td>${signedClock(c.t)}</td>${who.map(id=>`<td>${actorHTML(d.r[id])}</td>`).join('')}<td>${skillCell(c)}</td><td>${esc(c.state)}${c.hard?'':' <span class="small muted">soft</span>'}</td><td>${c.seconds.toFixed(2)}s${c.refreshes?` <span class="small muted">re-applied ${number(c.refreshes)}×</span>`:''}</td><td>${esc(endedText[c.ended] || (c.end>=d.segment.duration-0.01?'Active at the end':'No removal recorded'))}</td></tr>`;
        // Crowd control landed on the party from outside it (an analyzer that lists it, encounter_insights version 6):
        // a PvP opponent's, whose skills the class descriptions name. An NPC's skills have none.
        const received=s.crowd_control_received,pvp=modeOf(seg)==='pvp';
        const older='<p class="small muted">Not in this log\'s analysis, which an older app or sharing server made.</p>';
        if(d.foe){
          const theirs=id=>!!id && d.ours(id);
          body=!(seg.effects || []).length?'<p class="small muted">Crowd control is not recorded for this encounter.</p>':`<p class="small muted">Crowd control between them and your party. The state comes from the skill's description; how long it held comes from the effect's own records. Removed early means the game ended the effect before its duration.</p>
            <h4>Their crowd control on your party</h4>${received?table(['Time','Player','Skill','State','Held','Ended'],received.filter(c=>theirs(c.source)).map(c=>ccRow(c,c.target))):older}
            <h4>Your party's crowd control on them</h4>${table(['Time','Player','Skill','State','Held','Ended'],s.crowd_control.filter(c=>theirs(c.target)).map(c=>ccRow(c,c.source)))}`;
        } else body=`<p class="small muted">Crowd control your party landed on enemies. The state comes from the skill's description; how long it held comes from the effect's own records. Removed early means the game ended the effect before its duration (an immunity, a break or a phase change, not told apart).</p>
          ${table(['Player','State','Landed (with re-applications)','Total held','Hard crowd control','Removed early'],s.crowd_control_by_source.filter(c=>mine(c.source)).map(c=>`<tr><td>${actorHTML(d.r[c.source])}</td><td>${esc(c.state)}</td><td>${number(c.landed)}</td><td>${c.seconds.toFixed(1)}s</td><td>${number(c.hard)}</td><td>${number(c.broken_early)}</td></tr>`))}
          <h4>Each application</h4>${table(['Time','Player','Target','Skill','State','Held','Ended'],s.crowd_control.filter(c=>mine(c.source)).map(c=>ccRow(c,c.source,c.target)))}
          ${!received?(pvp?`<h4>Crowd control on your party</h4>${older}`:''):pvp || received.length?`<h4>Crowd control on your party</h4><p class="small muted">What players outside your party landed on it, such as a PvP opponent. The state comes from the skill's description; an NPC's skills have none, so a boss's crowd control is not listed.</p>
            ${table(['Player','State','Taken (with re-applications)','Total held','Hard crowd control','Removed early'],(s.crowd_control_received_by_target || []).filter(c=>mine(c.target)).map(c=>`<tr><td>${actorHTML(d.r[c.target])}</td><td>${esc(c.state)}</td><td>${number(c.landed)}</td><td>${c.seconds.toFixed(1)}s</td><td>${number(c.hard)}</td><td>${number(c.broken_early)}</td></tr>`))}
            <h4>Each application on your party</h4>${table(['Time','Player','Source','Skill','State','Held','Ended'],received.filter(c=>mine(c.target)).map(c=>ccRow(c,c.target,c.source)))}`:''}`;
      } else if(state.actions==='contribution') {
        // An estimate built from the recorded effect windows (encounter_insights.contribution); it is
        // never used for rankings or parses.
        const c=doc.encounter_insights?.segments?.find(x=>x.segment===state.segment)?.contribution;
        const per=v=>number(v/Math.max(.001,d.dpsDuration));
        const who=id=>id?(d.r[id]?actorHTML(d.r[id]):'Not in the roster'):'Not recorded';
        const basis={profile:'Official profile',effect:'Effect record (inferred)',typical:'Typical top player (assumed)',fixed:'Same at every level'};
        const kind={aura:'Damage Boost aura',block:'Damage Boost on block',tolerance:'Enemy Damage Tolerance cut'};
        const signed=v=>(v>0?'+':'')+v.toFixed(1)+'%';
        body=(doc.encounter_insights?.version || 0)<4?'<p class="small muted">The buff contribution needs analyzer 0.2.307 or later: reopen the file with the updated app, or update the sharing server.</p>':
          !c?'<p class="small muted">No credited buff was recorded in this encounter, or it is PvP (PvP boosts and tolerances differ), so there is nothing to estimate.</p>':
          `<p class="small muted"><b>An estimate, not a record. It is not used for rankings or parses until it has been checked against real data.</b> <i>From others' buffs</i> is the part of a player's hits that came from other players' damage buffs and debuffs; <i>Added to others</i> is what their own buffs added to other players' hits. Buff-adjusted DPS takes out what others gave; rDPS also credits what the player gave. A buff's size comes from its caster's skill level (the official profile, else the effect record, else the typical top player's). A +X% boost's share of a hit assumes the player's other damage boosts are the typical build's and a 30% boss Damage Tolerance (10% otherwise). Defense cuts and Combat Speed buffs are not credited, and pet hits are not adjusted. Per-second values use the damage table's active clock.</p>
          ${table(['Player','DPS',"From others' buffs",'Buff-adjusted DPS','Added to others','rDPS'],c.players.filter(p=>mine(p.player)).map(p=>`<tr><td>${who(p.player)}</td><td>${per(p.damage)}</td><td>−${per(p.received)} <span class="small muted">${pct(p.received_pct)}</span></td><td>${per(p.adjusted_damage)}</td><td>+${per(p.given)}</td><td>${per(p.contribution_damage)}</td></tr>`))}
          ${c.unlisted_source_damage?`<p class="small muted">${number(c.unlisted_source_damage)} of the damage added came from casters who are not in the roster.</p>`:''}
          <h4>Who added what</h4>${table(['Given by','Buff','To','Damage added','Per second'],c.given.filter(g=>mine(g.source) || mine(g.recipient)).map(g=>`<tr><td>${who(g.source)}</td><td>${skillCell(g)}</td><td>${who(g.recipient)}</td><td>${number(g.damage)}</td><td>${per(g.damage)}</td></tr>`))}
          <h4>Credited buffs</h4>${table(['Caster','Buff','Kind','PvE value','Level','Level from','Windows'],c.buffs.map(b=>`<tr><td>${who(b.source)}</td><td>${skillCell(b)}</td><td>${esc(kind[b.group] || b.group)}</td><td>${b.value_pct.toFixed(1)}%</td><td>${b.level ?? '—'}</td><td>${esc(basis[b.basis] || b.basis)}</td><td>${number(b.windows)}</td></tr>`))}
          ${c.checks.length?`<h4>Check against this fight's hits</h4><p class="small muted">The same player's plain hits with one skill on one target (no critical, double, perfect or periodic damage, outside breaks) with only that buff group up, against none up. One fight rarely has enough hits without the buff to settle it; <code>python -m aion2calc calibrate --buffs</code> pools many fights.</p>${table(['Buffs','Measured gain','Estimated gain','Hits with / without','Skill-target pairs'],c.checks.map(x=>`<tr><td>${esc(kind[x.group] || x.group)}</td><td>${signed(x.measured_pct)}</td><td>${signed(x.estimated_pct)}</td><td>${number(x.hits_on)} / ${number(x.hits_off)}</td><td>${number(x.pairs)}</td></tr>`))}`:''}`;
      } else if(state.actions==='boss') {
        const b=s.boss_casts || {skills:[],timeline:[]};
        // an add that never struck the party and was never struck is not in the fight's roster: its entity names it
        const caster=id=>d.r[id] || (seg.entities || []).find(e=>e?.id===id);
        const casterHTML=k=>k.add?`${esc(addNameOf(caster(k.source)))} <span class="small muted">boss's add${k.casters>1?`, ${number(k.casters)} of them`:''}</span>`:actorHTML(caster(k.source));
        body=`<p class="small muted">The skills bosses cast, from the game's own cast records (recorded since 0.2.307 for catalog bosses, and since 0.2.394 for their adds and clones). Most boss skills have no name in the bundled tables and show their ID. <i>Aimed at</i> is the player a cast targeted; area skills often name none.</p>`+
          (b.skills.length?`${table(['Caster','Skill','Casts','First → last','Aimed at'],b.skills.map(k=>`<tr><td>${casterHTML(k)}</td><td>${skillCell(k)}</td><td>${number(k.casts)}</td><td>${signedClock(k.first)} → ${signedClock(k.last)}</td><td>${k.targets.map(x=>`${actorHTML(d.r[x.target])} ×${x.casts}`).join(' ') || '—'}</td></tr>`))}
          <h4>Casts in order</h4><p class="small muted">Quick repeats of one skill at one target (a channelled skill sends a cast every few hundredths of a second) are one row.</p>${table(['Time','Caster','Skill','Casts','Aimed at'],b.timeline.filter(c=>!state.actor || c.target===state.actor).map(c=>`<tr><td>${signedClock(c.t)}${c.end!=null?` → ${signedClock(c.end)}`:''}</td><td>${actorHTML(caster(c.source))}</td><td>${skillCell(c)}</td><td>${c.casts>1?'×'+number(c.casts):''}</td><td>${c.target?actorHTML(d.r[c.target]):'—'}</td></tr>`))}${b.omitted_timeline?`<p class="small muted">${number(b.omitted_timeline)} later rows are not listed.</p>`:''}${b.add_casts?`<p class="small muted">Not listed here: ${number(b.add_casts)} cast${b.add_casts===1?'':'s'} by the bosses' adds and clones, counted in the skills above and listed on the movement replay.</p>`:''}`:'<p>No boss casts were recorded in this encounter.</p>');
      } else if(state.actions==='stagger') {
        body=`<p class="small muted">The break gauge is the game's own reading. A drop belongs to the hits on that enemy in the same read; when several hits share one, it is split by each skill's listed Stagger Gauge Damage (from the skill descriptions), else by what that skill drained alone. A break runs from the gauge emptying to it refilling.</p>`+
          (s.stagger.length?s.stagger.map(b=>`<h4>${esc(label(d.r[b.entity]))}${b.boss?'':' <span class="small muted">elite</span>'}</h4><p class="small">Gauge ${number(b.max)} · ${number(b.readings)} readings · ${number(b.drained)} drained${b.unattributed?` (${number(b.unattributed)} with no matching hit)`:''} · ${b.breaks.length} break${b.breaks.length===1?'':'s'}${b.breaks.length?': '+b.breaks.map(x=>`${signedClock(x.t)} for ${x.seconds.toFixed(1)}s`).join(', '):''}</p>${gaugeChart(d,b)}
            ${table(['Player','Gauge drained','Share','Damage during breaks'],b.players.filter(p=>mine(p.player)).map(p=>`<tr><td>${actorHTML(d.r[p.player])}</td><td>${number(p.amount)}</td><td>${pct(p.share_pct)}</td><td>${number(p.break_damage)}</td></tr>`))}`).join(''):'<p>No break-gauge readings were recorded in this encounter (only bosses and elites carry one).</p>');
      }
      return `<div class="cr-actions"><h3>Casts, buffs and break gauge</h3><div class="cr-tabs">${tabs.map(([v,l])=>`<button class="btn small ${state.actions===v?'primary':''}" data-actions="${v}">${l}</button>`).join('')}</div>${state.actions?body:''}${state.actions&&omitted?`<p class="small muted">Row limits omitted ${esc(omitted)}.</p>`:''}</div>`;
    }
    // An opponent's own death recaps, built as the analyzer builds the party's (recaps.py, which covers the party only):
    // the damage and heals on them in the 10 seconds before each death marker, back to no earlier than their previous
    // death, and their HP readings then.
    function recapsOf(d, victim) {
      const effects=d.events.filter(e=>(e.kind==='damage' || e.kind==='heal') && e.target===victim),health=(d.segment.health || []).filter(s=>s.entity===victim).sort((a,b)=>a.t-b.t);
      const deaths=[...new Set(d.events.filter(e=>e.kind==='death' && e.target===victim).map(e=>e.t))].sort((a,b)=>a-b);
      let previous=null;
      return deaths.map((t,i)=>{
        const start=Math.max(0,t-10,previous ?? 0),after=previous!=null && previous>=start;
        const rows=effects.filter(e=>(after?e.t>previous:e.t>=start) && e.t<=t),samples=health.filter(s=>s.t>=start && s.t<=t),sum=kind=>rows.reduce((n,e)=>n+(e.kind===kind?e.amount || 0:0),0);
        previous=t;
        return {key:'o'+i,player:victim,t,window_seconds:t-start,short_window:t-start<10,incoming_damage:sum('damage'),received_healing:sum('heal'),
          last_incoming_hit:rows.filter(e=>e.kind==='damage').pop() || null,last_hp:samples[samples.length-1] || null,
          events:rows.slice(-200),omitted_events:Math.max(0,rows.length-200),health:samples.slice(-200),omitted_health:Math.max(0,samples.length-200)};
      });
    }
    function recapsHTML(d) {
      const analysis=doc.death_analysis,foe=d.foe;
      if(!analysis && !foe)return '<p class="note">Death recaps are unavailable in this older view. Reopen the local file with the updated app, or update the sharing server.</p>';
      const party=(analysis?.recaps || []).map((r,i)=>({...r,key:String(i)})).filter(r=>r.segment===state.segment);
      // an opponent's view: their own deaths, and the party's deaths they struck in (in the recap's window, or as the
      // arena round's winner its death marker names)
      const struck=r=>r.events.some(e=>e.kind==='damage' && e.source && d.ours(e.source)) || d.events.some(e=>e.kind==='death' && e.target===r.player && e.t===r.t && e.source && d.ours(e.source));
      const shown=foe?[...recapsOf(d,foe),...party.filter(struck)].sort((a,b)=>a.t-b.t):party.filter(r=>!state.actor || r.player===state.actor);
      const selected=shown.find(r=>r.key===String(state.recap)) || shown[0];
      const hp=x=>x?number(x.current)+(x.max?' / '+number(x.max):' (maximum unavailable)'):'Unavailable';
      const last=x=>x?`${actorHTML(d.r[x.source])} · ${esc(x.skill || x.skill_id || 'Unknown ability')} · ${number(x.amount)} at ${x.t.toFixed(3)}s`:'Unavailable';
      const intro=foe?`Their deaths, and your party's deaths they struck in during the window before (an arena round's death marker names its winner). ${analysis?esc(analysis.note):'Up to 10 seconds of recorded history before each death marker. Your party\'s recaps are unavailable in this older view.'}`
        :`${esc(analysis.note)} Recaps include all recorded incoming sources for the selected player; enemy/metric/pet filters do not remove their context. ${analysis.omitted_recaps?`${analysis.omitted_recaps} recaps omitted by the 200-recap session limit.`:''}`;
      const none=foe?"<p>No death markers were recorded for them, or for your party's deaths they struck in; this does not prove survival.</p>"
        :analysis.omitted_recaps?'<p>No recap was retained for this selection; the session limit may have omitted it. Use Events to inspect recorded markers.</p>':'<p>No explicit player death markers were recorded for this selection; this does not prove survival.</p>';
      return `<h3>Player death recaps</h3><p class="small muted">${intro}</p>${table(['Player','Death marker','Window','Recorded incoming damage','Recorded received healing','Latest recorded HP','Last observed incoming hit'],shown.map(r=>`<tr><td>${actorHTML(d.r[r.player])}<br><button class="btn small" data-recap="${r.key}">Open recap</button></td><td>${r.t.toFixed(3)}s</td><td>${r.window_seconds.toFixed(1)}s${r.short_window?' (short / split boundary)':''}</td><td>${number(r.incoming_damage)}</td><td>${number(r.received_healing)}</td><td>${hp(r.last_hp)}${r.last_hp?` at ${r.last_hp.t.toFixed(3)}s`:''}</td><td>${last(r.last_incoming_hit)}</td></tr>`))}${selected?`<h4>${esc(label(d.r[selected.player]))} · death marker at ${selected.t.toFixed(3)}s</h4><p class="small muted">Negative times are seconds before this marker. Equal timestamps do not establish ordering. Showing the last 200 effects and 200 HP samples; ${selected.omitted_events} effects and ${selected.omitted_health} HP samples omitted. Window totals include omitted effects.</p>${table(['Relative time','Effect','Source','Ability','Recorded amount'],selected.events.map(e=>`<tr><td>${(e.t-selected.t).toFixed(3)}s</td><td>${esc(e.kind)}</td><td>${actorHTML(d.r[e.source])}</td><td>${esc(e.skill || e.skill_id || 'Unknown')}</td><td>${number(e.amount)}</td></tr>`))}${table(['Relative time','Observed HP'],selected.health.map(s=>`<tr><td>${(s.t-selected.t).toFixed(3)}s</td><td>${hp(s)}</td></tr>`))}`:none}`;
    }
    function ranksHTML(d) {
      if(!options.rankings)return "";
      if(!ranks)return '<div class="small muted">Loading comparisons with public logs…</div>';
      if(ranks.error)return `<div class="small muted">${esc(ranks.error)}</div>`;
      // A null scope was never keyed; distinguish "no verified official profile" (so this
      // character's home server/region is unknown and can't be matched) from a plain
      // missing comparison. A resolved profile with too few peers instead returns an
      // object carrying reasons (e.g. "Insufficient samples"), handled below — that is the
      // "no eligible cohort" case, as opposed to the "no matched profile" case here.
      const unrankedWhy=(ranks.quality && ranks.quality.eligible===false)?(ranks.quality.messages || []).join(' '):'';
      const values=(x,scope,entry,context)=>{
        if(!x){
          if(context==='run'){
            // A timed run one scope cannot place says which scope and why, not "Not a timed run".
            if(ranks.run_detail?.speed_eligible){
              if(scope==='server')
                return 'Unavailable — no verified home world for the party or the recording player, so the run has no Server cohort. Region and World still rank it.';
              if(scope==='region')
                return 'Unavailable — the run’s region is unknown, so only World ranks it.';
              return 'Unavailable — no comparable public runs yet.';
            }
            const why=(ranks.run_detail?.speed_reasons || []).join(' ');
            return `Not a timed run — run speed is ranked only for a complete, cleanly captured instance clear (entry to final boss). ${why}`.trim();
          }
          if(context==='at_upload' && !(entry && entry.uploaded_at) && !(ranks.players || []).some(p=>p.uploaded_at))
            return 'Not uploaded yet — at-upload standings exist only for recordings shared with the log server.';
          if(unrankedWhy)
            return `Unranked — ${unrankedWhy}`;
          if((scope==='server'||scope==='region') && entry && 'character_server' in entry && !entry.character_server)
            return `Unavailable — no verified official profile for this character, so its home ${scope} can’t be matched. World still compares globally.`;
          if((scope==='server'||scope==='region') && entry && !('character_server' in entry))
            return `Unavailable — this player’s home ${scope} is unknown (no server or class on the recording), so only World can compare.`;
          if(scope==='world')
            return 'Unavailable — no comparable public cohort yet. World matching groups logs by the encounter’s boss, game version, difficulty and party size; either this recording lacks that metadata or too few public logs share it so far.';
          return 'Unavailable — no eligible matched comparison yet. Check capture quality and encounter metadata above.';
        }
        return `<span title="${esc((x.reasons || []).join(' '))}">${x.rank===null?'Rank unavailable':`#${x.rank} / ${x.count}`}${x.provisional?' (provisional)':''}<br>${x.percentile===null || x.percentile===undefined?'Percentile unavailable':x.percentile.toFixed(1)+' percentile'}${x.public_samples!==undefined?` · ${x.public_samples} public samples · ${x.identities} distinct identities`:''}${x.basis==='recording_player'?`<br>On the recording player’s world (${esc(x.world)}): the party spans several worlds.`:''}${x.reasons?.length?'<br>'+esc(x.reasons.join(' ')):''}</span>`;
      };
      const scopes=(x,context)=>['server','region','world'].map(s=>`${s[0].toUpperCase()+s.slice(1)}: ${values(x?.[s],s,x,context)}`).join('<br>');
      const unranked=unrankedWhy?`<p class="note">This encounter is <b>unranked</b>: ${esc(unrankedWhy)} Fix what you can on the next recording (start the meter before entering the instance, keep the party roster, let the boss be seen at full health) — the standings below stay unavailable until a recording of this fight is eligible.</p>`:'';
      const noPlayers=!(ranks.players || []).length && !unrankedWhy?`<p class="note">No player standings: ${esc(ranks.note || 'the encounter metadata (boss, game version, difficulty, encounter type) is incomplete.')}</p>`:'';
      return `<h3>Matched public comparisons</h3><p class="small muted">${esc(ranks.note || '')} ${esc(ranks.cohort_note || '')}</p>${unranked}${noPlayers}${table(['Player · party size','Current standings (same game version)','At upload (reconstructed)'],(ranks.players || []).map(p=>`<tr><td>${esc(p.name)} · ${p.party_size || 'Unknown'} players${p.uploaded_at?`<br>Uploaded ${esc(whenAt(p.uploaded_at*1000))}`:''}</td><td>${scopes(p,'current')}</td><td>${scopes(p.at_upload,'at_upload')}</td></tr>`))}<h4>Run speed · lower elapsed time wins</h4>${table(['Current standings (same game version)','At upload (reconstructed)'],[`<tr><td>${scopes(ranks.run,'run')}</td><td>${scopes(ranks.run_at_upload,'run')}</td></tr>`])}`;
    }
    const seconds=x=>x===null || x===undefined?'Unavailable':`${Math.floor(x/60)}:${(x%60).toFixed(1).padStart(4,'0')}`;
    // An arena match from the game's own records (0.2.361): the recording player's result, score and rating, the
    // fighters of its roster and each round's winner and loser. A round's loser died; their death marker names the winner.
    function arenaHTML(d) {
      const a=d.segment.arena;
      if(!a || !Array.isArray(a.fighters) || !a.fighters.length)return '';
      const factions={elyos:'Elyos',asmodian:'Asmodian'};
      const who=i=>{const f=a.fighters[i];if(!f)return 'Unknown';const e=f.ref?d.r[f.ref]:null;return e?actorHTML(e):`<span style="color:${color(f.class)}">${esc(f.name || 'Unknown')}</span>`;};
      const rounds=Array.isArray(a.rounds)?a.rounds:[];
      const won=i=>rounds.filter(r=>r.winner===i).length;
      const me=a.fighters.find(f=>f.self),rate=x=>String(Math.round(x));
      const result=a.result?`${a.result==='win'?'Win':'Loss'}${Number.isInteger(a.rounds_won)&&Number.isInteger(a.rounds_lost)?` ${a.rounds_won}–${a.rounds_lost}`:''}`:'Result not in this encounter';
      const rating=Number.isFinite(a.rating)?(Number.isFinite(me?.rating)?` · Rating ${rate(me.rating)} → ${rate(a.rating)} (${a.rating>=me.rating?'+':'−'}${rate(Math.abs(a.rating-me.rating))})`:` · Rating ${rate(a.rating)}`):'';
      return `<section class="note cr-match" data-arena-match><h3>Arena match · ${esc(result)}${rating}</h3>
        ${table(['Fighter','Class','Server','Faction','Rating before','Rounds won here'],a.fighters.map((f,i)=>`<tr><td>${who(i)}${f.self?' <span class="muted">(recording player)</span>':''}</td><td>${esc(f.class || '')}</td><td>${esc(worldFor(f.server))}</td><td>${esc(factions[f.faction] || '')}</td><td>${Number.isFinite(f.rating)?rate(f.rating):'—'}</td><td>${won(i)}</td></tr>`))}
        ${table(['Round','Ended at','Winner','Loser'],rounds.map(r=>`<tr><td>${Number.isInteger(r.round)?r.round:''}</td><td>${clock(r.t,true)}</td><td>${who(r.winner)}</td><td>${who(r.loser)}</td></tr>`))}
        <p class="small muted">From the game's own arena records: the roster as the match opened, each round's result and the match result. A round's loser died; their death marker names the winner.</p></section>`;
    }
    // A PvP opponent chosen under Player: whom they struck and who struck them, and what the recording holds of them.
    // The summary, graph, timeline, events and tabs below read the fight from their side as well.
    // An older log's heals over time, rebuilt into what each tick took when it was read (0.2.404; the segment's
    // ``heals_over_time``): said so, with what the records held and what they now read.
    const rebuiltHTML=h=>h?.records?`<p class="small muted" data-heals-over-time>Heals over time rebuilt: ${number(h.records)} heal record${h.records===1?'':'s'}${h.skills&&Object.keys(h.skills).length?` (${Object.entries(h.skills).sort((a,b)=>b[1]-a[1]).map(([skill,n])=>`${esc(skill)} ×${number(n)}`).join(', ')})`:''}, ${number(h.amount)} as recorded, now ${number(h.rebuilt)}. A meter before 0.2.399 recorded a heal over time whole when it was cast and then, at each tick, what was left of it; each record now heals what the ticks since the one before took.</p>`:'';
    // The heals of a PvP fight left out as nobody's (``data``'s ``unattributed``), said so rather than credited.
    const unattributedHTML=u=>u?`<p class="small muted" data-unattributed>Left out of everyone's healing: ${number(u.count)} heal record${u.count===1?'':'s'} between the two sides, ${number(u.amount)} as recorded (${[...u.skills].sort((a,b)=>b[1]-a[1]).map(([skill,n])=>`${esc(skill)} ×${number(n)}`).join(', ')}). They are shields' absorbs, which a meter before 0.2.399 recorded as heals by the attacker, of what was left of the shield. The log does not name the shields' casters, so they count for no one.</p>`:'';
    function opponentHTML(d) {
      const foe=d.foe,e=d.r[foe] || {id:foe},seg=d.segment,cap=c=>String(c).charAt(0).toUpperCase()+String(c).slice(1),dealt=new Map(),taken=new Map();
      for(const x of d.events){if(x.kind!=='damage')continue;
        const [into,who]=d.ours(x.source) && !d.ours(x.target)?[dealt,x.target]:d.ours(x.target) && !d.ours(x.source)?[taken,x.source]:[];if(!into)continue;
        const key=owner(who,d.r) || '',g=into.get(key) || {id:key,amount:0,hits:0,max:0};g.amount+=x.amount || 0;g.hits++;g.max=Math.max(g.max,x.amount || 0);into.set(key,g);}
      const lines=(groups,per)=>{const all=[...groups.values()].sort((a,b)=>b.amount-a.amount),total=all.reduce((n,g)=>n+g.amount,0);
        return all.map(g=>`<tr><td>${actorHTML(d.r[g.id])}</td><td>${number(g.amount)}</td><td>${total?(100*g.amount/total).toFixed(1):0}%</td><td>${number(g.hits)}</td><td>${number(g.max)}</td><td>${number(g.amount/per)}</td></tr>`);};
      const count=(list,test)=>(list || []).reduce((n,x)=>n+(test(x)?1:0),0),deaths=count(d.events,x=>x.kind==='death' && x.target===foe);
      // each kind of record: how many the recording holds of them, else how it reads as not recorded
      const kinds=[[count(d.events,x=>x.kind==='damage' && d.ours(x.source)),'hit of theirs','hits of theirs','their hits'],
        [count(d.events,x=>x.kind==='damage' && d.ours(x.target) && !d.ours(x.source)),'hit on them','hits on them','hits on them'],
        [count(d.events,x=>x.kind==='heal' && d.ours(x.source)),'heal','heals','their healing'],
        [count(seg.casts,c=>c.source===foe),'cast','casts','their casts (recorded by the live meter since 0.2.398)'],
        [count(seg.effects,x=>d.ours(x.target) || !!x.source && d.ours(x.source)),'buff or debuff record','buff and debuff records','buffs and debuffs on or from them'],
        [count(seg.health,s=>s.entity===foe),'HP reading','HP readings','their HP'],[count(seg.movement,m=>m.entity===foe),'position','positions','their positions']];
      const held=[...kinds.filter(k=>k[0]).map(k=>`${number(k[0])} ${k[0]===1?k[1]:k[2]}`),...(deaths?[`${number(deaths)} death marker${deaths===1?'':'s'}`]:[])];
      const missing=kinds.filter(k=>!k[0]).map(k=>k[3]),left=unattributedHTML(d.unattributed);
      return `<section class="note" data-opponent><h3>Opponent · ${actorHTML(e)}${e.class?` · ${esc(cap(e.class))}`:''}</h3>
        <p class="small muted">The review below reads the fight from their side: the summary, graph, timeline and events, their abilities, their deaths, and the buffs, debuffs and crowd control on and from them. Only what the recording holds of them is shown.</p>
        <p>Recorded: ${held.join(', ') || 'nothing of theirs'}.${missing.length?` Not recorded: ${missing.join(', ')}.`:''}</p>
        <h4>Damage done by target</h4>${table(['Target','Damage','Share','Hits','Largest hit','DPS'],lines(dealt,d.dpsDuration))}
        <h4>Damage taken by source</h4>${table(['Source','Damage','Share','Hits','Largest hit','Per second'],lines(taken,Math.max(1,seg.duration)))}${left}</section>`;
    }
    function runsHTML(d) {
      const analysis=doc.run_analysis, all=analysis?.runs || (ranks?.run_detail?[ranks.run_detail]:[]);
      if(!all.length)return '<p class="small muted">Run timing and progression are unavailable in this older recording.</p>';
      const shown=all.filter(r=>!state.run || r.id===state.run), current=all.find(r=>r.id===(d.segment.run_id || 'legacy'));
      // Drop minibosses a stale server classification may have counted as bosses.
      const progression=(current?.progression || []).filter(p=>!bossKeyIsMiniboss(p.boss_key));
      const battempts=(current?.attempts || []).filter(a=>!bossKeyIsMiniboss(a.boss_key));
      if(String(d.segment.encounter_type || doc.meta?.encounter_type || '').startsWith('pvp_'))return `<details class="note"><summary>PvP recorded timing</summary><p class="small muted">These intervals contain observed combat effects.${d.segment.arena?' The arena match above holds the rounds and the result, from the game\'s own records.':' They are not verified rounds or complete matches. Match score, round boundaries and player death coverage remain unverified.'}</p>${table(['Run','Recorded span','Recorded combat','Gaps / downtime'],shown.map(r=>`<tr><td>${esc(r.id)}</td><td>${seconds(r.recorded_span_seconds)}</td><td>${seconds(r.combat_seconds)}</td><td>${seconds(r.downtime_seconds)}</td></tr>`))}</details>`;
      return `<details class="note"><summary>Run timing and boss progression</summary><p class="small muted">${esc(analysis?.note || '')}</p>${table(['Run','Recorded span','Entry → finish','Recorded combat','Gaps / downtime','Speed status'],shown.map(r=>`<tr><td>${esc(r.id)}</td><td>${seconds(r.recorded_span_seconds)}</td><td>${seconds(r.elapsed_seconds)}</td><td>${seconds(r.combat_seconds)}</td><td>${seconds(r.downtime_seconds)}</td><td>${r.speed_eligible?'Eligible':esc((r.speed_reasons || []).join(' '))}${r.stitched?.parts?.length?` <span class="muted small">(stitched across recording parts ${esc(String(r.stitched.parts[0]))}–${esc(String(r.stitched.parts[r.stitched.parts.length-1]))})</span>`:''}</td></tr>`))}
      ${current && progression.length?`<h4>Run ${esc(current.id)} · boss attempts</h4>${table(['Boss','Recorded attempts','Kills','Observed wipes','Unknown','Attempts to first recorded clear','Best observed wipe HP','Wipe → next pull'],progression.map(p=>`<tr><td>${esc(p.boss)}</td><td>${p.attempts}</td><td>${p.kills}</td><td>${p.wipes}</td><td>${p.unknown}</td><td>${p.attempts_to_first_clear??'Unavailable'}</td><td>${p.best_wipe_hp_pct===null?'Unavailable':p.best_wipe_hp_pct.toFixed(1)+'%'}</td><td>${(p.wipe_recovery_seconds || []).map(seconds).join(', ') || 'Unavailable'}</td></tr>`))}${table(['Attempt','Boss','Outcome','Recorded span','Lowest observed HP','Encounters'],battempts.map(a=>`<tr><td>${a.attempt}</td><td>${esc(a.boss)}</td><td>${esc(a.outcome)}</td><td>${seconds(a.recorded_seconds)}</td><td>${a.best_remaining_hp_pct===null?'Unavailable':a.best_remaining_hp_pct.toFixed(1)+'%'}</td><td>${a.segments.map(i=>`<button class="btn small" data-attempt-segment="${i}">${esc(doc.segments[i]?.label || i+1)}</button>`).join(' ')}</td></tr>`))}`:''}</details>`;
    }
    function combinedHTML() {
      const m=doc.meta?.reconstruction;if(!m)return '';
      const summary=doc.recording_summary?.[state.mode || 'all'];
      return `<section class="note"><h3>Combined recording review · unranked</h3><p>${esc(m.note)}</p>
        <div class="row">${sourceView?'<button class="btn small" data-source-back>Back to source part</button>':''}<button class="btn small" data-combined-export>Export combined review</button><span data-combined-status role="status"></span></div>
        <p class="small">${m.sources.map((r,i)=>`<button class="btn small" data-source-part="${i}">Part ${esc(r.part)}</button>`).join(' ')} · ${m.sources.length} source parts. Each encounter below retains its source boundaries.</p>
        ${doc.recording_runs?`<h3>Run timing across selected parts</h3>${table(['Run','Encounters','Recorded span','Entry → finish','Evidence'],doc.recording_runs.runs.filter(r=>!state.mode || r.mode===state.mode).map((r,i)=>`<tr><td>${i+1}</td><td>${r.encounters}</td><td>${r.recorded_span==null?'Unavailable':seconds(r.recorded_span)}</td><td>${r.entry_to_finish==null?'Unavailable':seconds(r.entry_to_finish)}</td><td>${esc(r.status)}</td></tr>`))}<p class="small muted">${esc(doc.recording_runs.note)} ${doc.recording_runs.legacy_encounters || 0} source encounters have no run provenance and keep their original boundaries.</p>`:''}
        ${summary?`<p class="small">${summary.encounters} encounters · ${seconds(summary.active_seconds)} active outgoing seconds · ${seconds(summary.recorded_seconds)} recorded combat span. DPS uses the shared active clock; HPS and damage taken/s use recorded spans.</p>${table(['Player','Damage','DPS','Healing','HPS','Damage taken','Taken/s'],summary.players.map(p=>`<tr><td>${esc(label(p))}</td><td>${number(p.damage)}</td><td>${number(p.dps)}</td><td>${number(p.healing)}</td><td>${number(p.hps)}</td><td>${number(p.taken)}</td><td>${number(p.dtps)}</td></tr>`))}`:''}</section>`;
    }
    function bindCombined() {
      const back=root.querySelector('[data-source-back]');if(back)back.onclick=()=>{rankRequest++;profileRequest++;doc=sourceView.doc;options=sourceView.options;state=sourceView.state;sourceView=null;ranks=null;previews.clear();render();requestRanks();};
      const exp=root.querySelector('[data-combined-export]');if(exp)exp.onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(doc)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='combined-recording.a2log.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);root.querySelector('[data-combined-status]').textContent='Combined review download started. Upload the original parts to share them.';};
      root.querySelectorAll('[data-source-part]').forEach(button=>{button.disabled=!options.openArchivePart;button.onclick=()=>{const row=doc.meta.reconstruction.sources[Number(button.dataset.sourcePart)];if(row && options.openArchivePart)options.openArchivePart(row,state.mode);};});
    }
    function archiveHTML() {
      const archive=doc.meta?.archive;if(!archive)return '';
      const note=`<p class="small muted">Archive ${esc(archive.id)} · Part ${esc(archive.part)}. Each part has separate totals and quality. Entry evidence may be in an earlier part; a storage boundary keeps this part incomplete.</p>`;
      if(!options.archiveParts || !options.openArchivePart || options.live)return `<div class="note">${note}</div>`;
      const rows=archivePage?.rows || [];
      const listing=archivePage?table(['Part','Recording','Recorded span','Encounters','Retained records / continuity','Saved state',''],rows.map((row,index)=>{
        const key=row.file || row.id,current=key===options.archiveCurrent,part=row.archive?.part ?? row.part;
        const c=row.archive?.continuity, evidence=row.continuity_status;
        const range=c?`${number(c.first_sequence)}–${number(c.last_sequence)} · ${number(c.retained_records)} records`:'Range not recorded';
        const saved=row.unfinished?'Recording checkpoint':(row.archive?.closed ?? row.closed)?'Storage boundary saved':'Saved part';
        return `<tr><td>${esc(part)}</td><td>${esc(row.title || key)}</td><td>${seconds(row.duration)}</td><td>${esc(row.segments)}</td><td title="${esc(evidence?.note || 'Submitted metadata only')}">${esc(range)}<br>${esc(evidence?.label || 'Continuity metadata not recorded')}</td><td>${esc(saved)}</td><td>${current?'Current part':`<button class="btn small" data-archive-open="${index}">Open part</button>`}</td></tr>`;
      }))+'<p class="small muted">'+esc(archivePage.note || 'Parts saved on this computer. Matching recording IDs do not establish complete or continuous capture.')+'</p>':'';
      // The other parts were found when this one opened (``autoCombine``): the whole recording is one button away,
      // and the fight in view stays until it is pressed (0.2.367).
      const offer=archiveOffer&&options.reconstructArchive?`<p class="note" data-archive-offer>This is part ${esc(archive.part)} of a recording in ${archiveOffer} parts. <button class="btn small" data-combine-all ${archiveBusy?'disabled':''}>${archiveBusy?'Combining the parts…':`Review all ${archiveOffer} parts together`}</button>${archiveError?` <span class="small muted" role="status">${esc(archiveError)}</span>`:''}</p>`:'';
      return offer+`<details class="note" data-archive-parts ${archiveOpen?'open':''}><summary>Other parts of this recording</summary>${note}<p class="small muted">Part numbers can have gaps or duplicates. Ranges count retained decoded effects before view filtering, not packets. Counter continuity cannot rule out lost packets or recording downtime. The list keeps source reports separate. Combined review checks submitted links but cannot restore missing events or verify matching archive IDs.</p>${listing}${options.reconstructArchive?`<div class="row"><label>First part <input type="number" min="1" step="1" data-combine-first value="${archiveFirst}" style="width:98px"></label><label>Last part <input type="number" min="2" step="1" data-combine-last value="${archiveLast}" style="width:98px"></label><button class="btn small" data-combine-parts ${archiveBusy?'disabled':''}>Review connected parts</button></div><p class="small muted">Choose 2–32 stopped parts, up to 64 MiB. Gaps, overlaps, duplicate parts and conflicting links block combining. Original encounters stay separate; combined review is unranked.</p>`:''}<p role="status">${archiveBusy?'Loading / checking recording parts…':esc(archiveError || (archivePage?`${rows.length} results on this page · ${archivePage.file_count} available parts`:''))}</p><div class="row"><button class="btn small" data-archive-load ${archiveBusy?'disabled':''}>${archivePage?'Refresh parts':'Find recording parts'}</button>${archivePage?`<button class="btn small" data-archive-prev ${archiveBusy || archiveOffset===0?'disabled':''}>Previous</button><button class="btn small" data-archive-next ${archiveBusy || !archivePage.has_more?'disabled':''}>Next</button>`:''}</div></details>`;
    }
    function bindArchive() {
      const details=root.querySelector('[data-archive-parts]');if(!details)return;
      const combineParts=async()=>{
        if(!Number.isSafeInteger(archiveFirst)||!Number.isSafeInteger(archiveLast)||archiveFirst<1||archiveLast-archiveFirst<1||archiveLast-archiveFirst>=32){archiveError='Choose 2–32 consecutive part numbers.';render();return;}
        const request=++archiveRequest;archiveBusy=true;archiveError='';render();
        try{
          const next=await options.reconstructArchive(archiveFirst,archiveLast);
          if(disposed || request!==archiveRequest)return;
          if(!next?.meta?.reconstruction || !next.recording_summary || !Array.isArray(next.segments))throw Error('The server did not return a combined recording review. Update the server if this feature is unavailable.');
          applyCombined(next,archiveFirst,archiveLast);
        }catch(e){if(!disposed && request===archiveRequest)archiveError=e.message;}
        finally{if(!disposed && request===archiveRequest){archiveBusy=false;if(root.isConnected)render();}}
      };
      const combine=root.querySelector('[data-combine-parts]');if(combine)combine.onclick=()=>{archiveFirst=Number(root.querySelector('[data-combine-first]').value);archiveLast=Number(root.querySelector('[data-combine-last]').value);combineParts();};
      const all=root.querySelector('[data-combine-all]');if(all)all.onclick=()=>combineParts();
      details.ontoggle=()=>{archiveOpen=details.open;};
      const load=async offset=>{
        const request=++archiveRequest;archiveBusy=true;archiveError='';archiveOpen=true;render();
        try {
          const result=await options.archiveParts(offset,25,doc.meta.archive.id);
          if(disposed || request!==archiveRequest)return;
          if(!result || !Array.isArray(result.rows))throw Error('The server did not return a recording-part list.');
          archivePage=result;archiveOffset=offset;
        }catch(e){if(!disposed && request===archiveRequest)archiveError=e.message;}
        finally{if(!disposed && request===archiveRequest){archiveBusy=false;if(root.isConnected)render();}}
      };
      const button=root.querySelector('[data-archive-load]');if(button)button.onclick=()=>load(archiveOffset);
      const previous=root.querySelector('[data-archive-prev]');if(previous)previous.onclick=()=>load(Math.max(0,archiveOffset-25));
      const next=root.querySelector('[data-archive-next]');if(next)next.onclick=()=>load(archiveOffset+25);
      root.querySelectorAll('[data-archive-open]').forEach(button=>button.onclick=()=>{const row=archivePage?.rows[Number(button.dataset.archiveOpen)];if(row)options.openArchivePart(row,state.mode);});
    }
    function render() {
      if(replayFrame)cancelAnimationFrame(replayFrame);replayFrame=null;
      if(fight.segment!==state.segment && !fight.loading){if(fight.own)doc=fight.own;fight=ownFight();}
      if(state.character && refs()[state.character]){root.innerHTML='<div data-profile>'+profileHTML()+'</div>';bindProfile();return;}
      if(!doc.segments.some(matchesMode)){root.innerHTML=combinedHTML()+archiveHTML()+'<p class="note">No encounters recorded for this combat mode.</p><button class="btn small" data-show-all>Show all recorded encounters</button>';bindArchive();bindCombined();root.querySelector('[data-show-all]').onclick=()=>{state.mode='';state.run='';render();requestRanks();};return;}
      if(!doc.segments[state.segment] || !matchesMode(doc.segments[state.segment])){state.segment=doc.segments.findIndex(matchesMode);state.run='';state.actor='';state.enemy='';ranks=null;}
      // ``v`` is the fight as the review shows it: the party's (``d``), or a PvP opponent's side once one is chosen under Player
      const d=data(),foes=opponentsOf(d),foe=foes.some(e=>e.id===state.actor)?state.actor:'',v=foe?data(foe):d;
      const events=visibleEvents(v),duration=Math.max(1,d.segment.duration),metric=state.metric==="summary"?"damage":state.metric;
      const quality=ranks?.quality || d.segment.quality;
      const driver=quality?.driver_monitoring;
      const driverHTML=driver?`<p>Capture driver: ${driver.sampled?`${driver.partial?'partial coverage · ':''}${number(driver.pcap_received)} received · ${number(driver.pcap_dropped)} capture-buffer drops · ${number(driver.pcap_if_dropped)} interface/driver drops`:'unavailable / not recorded'}. ${esc(driver.note)}</p>`:'';
      const processing=quality?.capture_processing, processingCount=k=>processing?.[k]==null?'not recorded':number(processing[k]);
      const processingHTML=processing?`<p>Capture processing: ${processingCount('decoder_errors')} decoder failures · ${processingCount('recovered_frame_skips')} recovered frame-skips (skipped and continued; a few do not affect ranking) · ${processingCount('shutdown_discarded_payloads')} payloads discarded at shutdown · ${processingCount('shutdown_drained_payloads')} payloads decoded during shutdown. Legacy combined error/discard count: ${processingCount('capture_errors')} (overlaps these counters; do not add them). Successfully drained payloads are retained data, not capture loss.</p>`:'';
      // Log server 0.2.96: a run that rolled over between archive parts is rebuilt under the
      // continuation part (``stitched``; ``merged`` when the rollover cut this boss attempt in two),
      // the cut half points at the whole fight (``continued_in``), and other party members' uploads
      // of the same fight are listed (``shared_uploads``). Other parts / uploads open through the
      // host page's own navigation hook, the same one the recording-parts list uses.
      const partsLabel=p=>Array.isArray(p)&&p.length?`${p[0]}–${p[p.length-1]}`:'';
      const openOther=(log,label)=>options.openArchivePart&&log?`<button class="btn small" data-open-shared="${esc(log)}">${esc(label)}</button>`:esc(label);
      const stitchedHTML=()=>{
        const s=ranks?.stitched,c=ranks?.continued_in;let out='';
        if(s)out+=`<p>${s.merged?`This fight was cut by a storage rollover: its first ${seconds(Math.max(0,s.merged.duration-d.segment.duration))} are in the previous recording part${s.merged.previous?.log?' '+openOther(s.merged.previous.log,'Open previous part'):''}. Rankings use the whole fight — ${seconds(s.merged.duration)}, ${number(s.merged.damage)} damage.`:`Part of a run stitched across recording parts ${esc(partsLabel(s.parts))}: the instance entry was observed in the first part, so this part's fights can rank.`} ${esc(s.note || '')}</p>`;
        if(c)out+=`<p>This fight was cut by a storage rollover and continues in the next part of the recording${c.part?` (part ${esc(String(c.part))})`:''}, where the whole fight is indexed and ranked.${c.log?' '+openOther(c.log,'Open the whole fight'):''}</p>`;
        // A boss fight the meter of 0.2.353 or earlier cut in two inside one recording: the log
        // server and the review join it (aion2calc/combat/rejoin.py). The pieces keep their own
        // encounters, marked ``continued_in`` the whole fight's index.
        const whole=d.segment.continued_in,pieces=doc.segments.map((s,i)=>s.continued_in===state.segment?i:-1).filter(i=>i>=0);
        // A boss fight's stray pieces (rejoin, meter 0.2.354 and earlier): the boss's opening blow, joined to the fight,
        // and what its dead struck once it was won.
        if(Number.isInteger(whole)&&doc.segments[whole]&&d.segment.fragment==='after_kill')out+=`<p>What the fight's dead struck after it was won (no party damage): kept with the fight, not an encounter of its own. <button class="btn small" data-attempt-segment="${whole}">Open the fight</button></p>`;
        else if(Number.isInteger(whole)&&doc.segments[whole]&&d.segment.fragment==='opening_blow')out+=`<p>The boss's opening blow, struck just before the party's first hit: it belongs to the fight, where it is ranked. <button class="btn small" data-attempt-segment="${whole}">Open the fight</button></p>`;
        else if(Number.isInteger(whole)&&doc.segments[whole])out+=`<p>The meter cut this boss fight in two. This is one piece of it; the whole fight is its own encounter, where it is ranked. <button class="btn small" data-attempt-segment="${whole}">Open the whole fight</button></p>`;
        const cut=pieces.filter(i=>!doc.segments[i].fragment);
        if(cut.length)out+=`<p>The meter cut this boss fight in two; this encounter is the whole fight, joined from its pieces, which are still listed on their own (unranked). ${cut.map(i=>`<button class="btn small" data-attempt-segment="${i}">Open a piece</button>`).join(' ')}</p>`;
        return out;
      };
      // In view, not in the collapsed capture-quality notes: the server linked this fight to the other uploads of it.
      const sharedHTML=()=>{
        const list=ranks?.shared_uploads;
        const combine=!options.combined || fight.own?'':fight.loading&&fight.segment===state.segment?' <button class="btn small" disabled>Combining the recordings…</button>':` <button class="btn small" data-view-combined>Combine all ${list?.length+1} recordings of this fight</button>`;
        if(Array.isArray(list) && list.length)return `<p class="note">Also recorded by: ${list.map(u=>openOther(u.log,`${u.uploader || 'Anonymous'} · ${whenAt((u.created_at || 0)*1000)}`)).join(' ')} — ${list.length===1?"another party member's upload":"other party members' uploads"} of the same fight.${options.movement?` The movement replay below merges ${list.length===1?'its':'their'} movement with this recording's.`:''} The fight counts once per character on the leaderboard.${combine}</p>`;
        return ranks?.duplicate?'<p class="small muted">Another public upload of this encounter was detected. Matching player samples count once.</p>':'';
      };
      // The combined fight in view: where each recording's records came from, and the way back.
      const recordKinds={hits:'hits',events:'events',casts:'casts',effects:'buffs and debuffs',chains:'chain windows',npc_casts:'boss casts',health:'HP readings',resources:'MP readings',gauge:'break-gauge readings'};
      const fightHTML=()=>{
        if(fight.error&&fight.segment===state.segment)return `<p class="note" role="status">The recordings could not be combined: ${esc(fight.error)}</p>`;
        const c=doc.meta?.combined;
        if(!fight.own || !c || !Array.isArray(c.sources))return '';
        const added=a=>Object.entries(a || {}).filter(([,n])=>n).map(([k,n])=>`${number(n)} ${esc(recordKinds[k] || k.replaceAll('_',' '))}`).join(', ') || 'Nothing it did not already hold';
        return `<section class="note" data-combined-fight><h3>Combined fight · ${c.sources.length} recordings</h3><p class="small">${esc(c.note || '')}</p>${table(['Recording','Uploaded by','Clock','Added'],c.sources.map((x,i)=>`<tr><td>${i?openOther(x.log,x.title || x.log):'This recording'}</td><td>${esc(x.uploader || 'Anonymous')}</td><td>${!i?'—':x.offset==null?'Not matched':`${x.offset>=0?'+':''}${Number(x.offset).toFixed(2)} s · ${number(x.shared_hits)} shared hits`}</td><td>${!i?'—':x.skipped?'Left out: '+esc(x.skipped):added(x.added)}</td></tr>`))}<div class="row"><button class="btn small" data-own-recording>Back to this recording only</button></div></section>`;
      };
      const qualityHTML=`<details class="note"><summary>Capture quality · ${quality?.eligible?'Eligible for community rankings':'Unranked / completeness unverified'}</summary>${quality?`<ul>${(quality.messages || []).map(m=>`<li>${esc(m)}</li>`).join('')}</ul><p>${esc(quality.note)}</p>${driverHTML}${processingHTML}`:'<p>This older log does not contain a capture-quality assessment. It remains available for review.</p>'}${stitchedHTML()}</details>`;
      const runs=[...new Set(doc.segments.filter(matchesMode).map(s=>s.run_id || "legacy"))];
      const runMenu=runs.some(id=>id!=="legacy")?`<label>Run <select data-control="run"><option value="">All runs</option>${runs.map(id=>`<option value="${esc(id)}" ${state.run===id?'selected':''}>Run ${esc(id)}</option>`).join('')}</select></label><span class="small muted">Run ${esc(d.segment.run_id || "legacy")} · ${d.segment.run_complete?'Finished':'Unfinished / completion unverified'} · ${esc(d.segment.run_end_reason || '')}</span>`:"";
      const rows=v.rows.filter(p=>!state.actor || p.id===state.actor).sort((a,b)=>b[metric]-a[metric]);
      // Each player's parse: their DPS against every ranked run of their class on this boss /
      // category / game version / difficulty, by every character, from the server's rankings for
      // this encounter. Log server 0.2.127 shrinks a small bracket's parses toward 50, so gold marks
      // the bracket's best run by its rank (parse_rank; a plain 100 from an older server stays gold).
      // WCL-style colours; "·" until the rankings arrive or when the encounter is unranked / has no
      // comparable public parses.
      const parseTier=(p,rank)=>(rank===1||p>=100)?'gold':p>=99?'pink':p>=95?'orange':p>=75?'purple':p>=50?'blue':p>=25?'green':'grey';
      const parseOf=id=>(ranks?.players||[]).find(x=>x.id===id);
      const parseHTML=p=>{
        const entry=parseOf(p.id);
        if(!options.rankings)return '';
        if(!ranks)return '<span class="parse-badge q-none" title="Loading the community parse…">·</span>';
        if(!entry || entry.parse===null || entry.parse===undefined)return `<span class="parse-badge q-none" title="${esc(ranks.error || (ranks.players?.length?'No comparable public parses for this class on this encounter yet':ranks.note || 'Unranked encounter'))}">·</span>`;
        const runs=entry.parse_runs??entry.parse_characters??0, few=runs<5, rank=entry.parse_rank;
        return `<span class="parse-badge q-${parseTier(entry.parse,rank)}${few?' provisional':''}" title="Parse ${entry.parse}${rank?` · rank ${rank} of`:' among'} ${runs} ranked ${esc(p.class||'')} run${runs===1?'':'s'} on this encounter${few?' (provisional: fewer than 5 runs; small brackets read toward the middle)':''}">${Math.round(entry.parse)}</span>`;
      };
      const parseColumn=!!options.rankings && !foe;
      // an opponent's amount whose records the log does not hold reads not recorded, never zero
      const held=(p,count,text,none='Not recorded')=>foe && !p[count]?none:text;
      const summary=`<p class="small muted">${foe?`An opponent's figures are the recording's records of them: their hits and heals, the hits on them and their death markers. DPS uses their own active damage time (${v.dpsDuration.toFixed(0)}s): one-second buckets with damage of theirs; empty buckets are excluded. Graph rates use elapsed encounter time.`:`DPS uses shared active damage time (${d.dpsDuration.toFixed(0)}s): one-second buckets with outgoing player damage. Empty buckets are excluded; DPS holds while idle and resumes on the same totals. Deaths do not reset players. Graph rates use elapsed encounter time.`}${parseColumn?' Parse: percentile among every ranked run of the same class on this encounter, by every character (100 = above them all); dimmed when fewer than 5 runs compare.':''}</p>`+table(["Player / server",...(parseColumn?["Parse"]:[]),"Class","Damage done","DPS","Damage taken","Healing","HPS","Deaths"],rows.map(p=>`<tr><td style="color:${color(p.class)}">${actorHTML(p)}</td>${parseColumn?`<td class="r">${parseHTML(p)}</td>`:''}<td>${esc(p.class || "Unknown")}</td><td>${held(p,'hits',number(p.damage))}</td><td>${held(p,'hits',number(p.damage/v.dpsDuration),'—')}</td><td>${held(p,'struck',number(p.taken))}</td><td>${held(p,'heals',number(p.healing))}</td><td>${held(p,'heals',number(p.healing/duration),'—')}</td><td>${p.deaths?`${p.deaths}${p.revives?` <span class="muted">(revived ${p.revives})</span>`:''}`:'No markers'}</td></tr>`));
      const skills=new Map();for(const e of events) {if(e.kind==="death" || e.kind==="revive" || (state.metric==="summary" && (e.kind!=="damage" || !v.ours(e.source))))continue;const actor=owner(state.metric==="taken"?e.target:e.source,d.r);const key=actor+":"+e.kind+":"+(e.skill_id || e.skill);const row=skills.get(key) || {actor,kind:e.kind,skill:e.skill || e.skill_id || "Unknown",amount:0,hits:0,min:Infinity,max:0};row.amount+=e.amount || 0;row.hits++;row.min=Math.min(row.min,e.amount || 0);row.max=Math.max(row.max,e.amount || 0);skills.set(key,row);}
      const skillRows=[...skills.values()].sort((a,b)=>b.amount-a.amount),skillTotal=skillRows.reduce((total,s)=>total+s.amount,0);
      const breakdown=table(["Player / server","Ability","Effects","Amount","Share","Per second","Average","Minimum","Maximum"],skillRows.map(s=>`<tr><td style="color:${color(d.r[s.actor]?.class)}">${actorHTML(d.r[s.actor])}</td><td>${esc(s.skill)}${s.kind==="heal"?" (heal)":""}</td><td>${s.hits}</td><td>${number(s.amount)}</td><td>${skillTotal?(100*s.amount/skillTotal).toFixed(1):0}%</td><td>${number(s.amount/(s.kind==='damage' && state.metric!=='taken'?v.dpsDuration:duration))}</td><td>${number(s.amount/s.hits)}</td><td>${number(s.min)}</td><td>${number(s.max)}</td></tr>`));
      // One row per player and ability at the page's own text size (an SVG scaled to the page's width drew it larger
      // the wider the window).
      const skillChart=skillRows.length?`<p class="small muted">${state.metric==="healing"?"Healing":state.metric==="taken"?"Damage taken":"Damage done"} by player and ability, the top 20 rows; <i>Abilities</i> lists every one. Select a player to see only theirs.</p><div class="cr-bars" role="list" aria-label="Amount by player and ability">${skillRows.slice(0,20).map(s=>{const name=label(d.r[s.actor])+" · "+s.skill;return `<div class="cr-bar" role="listitem" title="${esc(name+" · "+number(s.amount))}"><span class="cr-bar-name">${esc(name)}</span><span class="cr-bar-track"><span style="width:${(100*s.amount/Math.max(1,skillRows[0].amount)).toFixed(2)}%;background:${color(d.r[s.actor]?.class)}"></span></span><span class="cr-bar-value">${number(s.amount)}</span></div>`;}).join('')}</div>`:'<p class="small muted">No abilities were recorded for this view.</p>';
      const byAbility=body=>state.metric==="deaths"?'<p class="small muted">Choose Summary, Damage Done, Damage Taken or Healing above to see each ability.</p>':body;
      const detailTabs=[["contribution","Ability contribution"],["abilities","Abilities"],["skills","Skills"],["casts","Cast timeline"],["","Hide"]];
      const detailBody={contribution:()=>byAbility(skillChart),abilities:()=>byAbility(breakdown),skills:()=>skillsHTML(v),casts:()=>castsHTML(v)}[state.detail];
      const detailsHTML=`<div class="cr-actions cr-details"><h3>Abilities and skills</h3><div class="cr-tabs">${detailTabs.map(([v,l])=>`<button class="btn small ${state.detail===v?'primary':''}" data-detail="${v}">${l}</button>`).join('')}</div>${detailBody?detailBody():''}</div>`;
      // The events' filters (0.2.409), a spreadsheet's column filters: tick the events, casters, recipients and
      // abilities to keep (each value with its count among the rows the other filters keep), a time and an amount
      // range, sorted by time or by amount, with the kept rows' count, total, average, smallest and largest. Kept per
      // encounter while the page is open.
      if(!state.ef || state.ef.seg!==state.segment)state.ef={seg:state.segment,sel:{},t0:"",t1:"",a0:"",a1:"",sort:"time"};
      const ef=state.ef,efNum=x=>x===""||x==null||!Number.isFinite(+x)?null:+x;
      const efKeys={kind:e=>String(e.kind),source:e=>String(e.source??""),target:e=>String(e.target??""),skill:e=>String(e.skill || e.skill_id || "—")};
      const efNames={kind:"Event",source:"Caster / attacker",target:"Recipient / target",skill:"Ability"};
      const efLabel={kind:v=>v,source:v=>v?label(d.r[v]):"Unknown / not recorded",target:v=>v?label(d.r[v]):"Unknown / not recorded",skill:v=>v};
      const efPass=(e,skip)=>{
        for(const k in efKeys)if(k!==skip && ef.sel[k] && !ef.sel[k].includes(efKeys[k](e)))return false;
        const t0=efNum(ef.t0),t1=efNum(ef.t1),a0=efNum(ef.a0),a1=efNum(ef.a1);
        if((t0!==null && e.t<t0) || (t1!==null && e.t>t1))return false;
        if((a0!==null || a1!==null) && e.kind==="death")return false;
        return !((a0!==null && (e.amount||0)<a0) || (a1!==null && (e.amount||0)>a1));
      };
      let shown=events.filter(e=>efPass(e));
      if(ef.sort==="amount")shown=shown.slice().sort((x,y)=>(y.amount||0)-(x.amount||0) || x.t-y.t);
      efOptions={};
      const efColumn=k=>{
        const counts=new Map();for(const e of events)if(efPass(e,k)){const v=efKeys[k](e);counts.set(v,(counts.get(v)||0)+1);}
        for(const v of ef.sel[k]||[])if(!counts.has(v))counts.set(v,0);
        const opts=[...counts].map(([v,n])=>({v,n,name:String(efLabel[k](v))})).sort((x,y)=>y.n-x.n || x.name.localeCompare(y.name));
        efOptions[k]=opts;const sel=ef.sel[k];
        return `<details class="cr-ef" data-ef-col="${k}" ${state.efOpen===k?"open":""}><summary class="btn small ${sel?"primary":""}">${efNames[k]}${sel?` · ${sel.length} of ${opts.length}`:""}</summary><div class="cr-ef-pop"><input type="search" data-ef-search placeholder="Find…" aria-label="Find a value of ${efNames[k]}" value="${esc(state.efSearch?.[k] || "")}"><div class="row"><button class="btn small" type="button" data-ef-all>All</button><button class="btn small" type="button" data-ef-none>None</button><button class="btn small" type="button" data-ef-found title="Keep only the values the search finds">Only the found</button></div><div class="cr-ef-list">${opts.map((o,i)=>`<label data-ef-name="${esc(o.name.toLowerCase())}"><input type="checkbox" data-ef-val="${i}" ${!sel || sel.includes(o.v)?"checked":""}> <span>${esc(o.name)}</span> <span class="muted">${number(o.n)}</span></label>`).join("") || '<p class="small muted">No values.</p>'}</div></div></details>`;
      };
      const kept=shown.filter(e=>e.kind!=="death"),keptTotal=kept.reduce((total,e)=>total+(e.amount||0),0);
      const filtered=Object.values(ef.sel).some(Boolean) || [ef.t0,ef.t1,ef.a0,ef.a1].some(x=>efNum(x)!==null);
      const efSummary=!shown.length?`<p class="small" role="status">No event matches these filters.</p>`:`<p class="small" role="status" data-ef-summary><b>${number(shown.length)}</b>${filtered?` of ${number(events.length)}`:""} events · total <b>${number(keptTotal)}</b>${kept.length?` · average ${number(keptTotal/kept.length)} · smallest ${number(Math.min(...kept.map(e=>e.amount||0)))} · largest ${number(Math.max(...kept.map(e=>e.amount||0)))}`:""} · ${Math.min(...shown.map(e=>e.t)).toFixed(3)}s to ${Math.max(...shown.map(e=>e.t)).toFixed(3)}s</p>`;
      const efHTML=`<div class="cr-ef-bar" data-ef><span class="small">Filter:</span>${Object.keys(efKeys).map(efColumn).join("")}<label class="small">Time <input type="number" step="any" min="0" data-ef-range="t0" value="${esc(ef.t0)}" placeholder="from" aria-label="Time from (seconds)"> to <input type="number" step="any" min="0" data-ef-range="t1" value="${esc(ef.t1)}" placeholder="to" aria-label="Time to (seconds)"> s</label><label class="small">Amount <input type="number" step="any" min="0" data-ef-range="a0" value="${esc(ef.a0)}" placeholder="min" aria-label="Smallest amount"> to <input type="number" step="any" min="0" data-ef-range="a1" value="${esc(ef.a1)}" placeholder="max" aria-label="Largest amount"></label><label class="small">Sort <select data-ef-sort><option value="time" ${ef.sort==="time"?"selected":""}>by time</option><option value="amount" ${ef.sort==="amount"?"selected":""}>by amount, largest first</option></select></label>${filtered || ef.sort!=="time"?'<button class="btn small" type="button" data-ef-clear>Clear filters</button>':""}</div>${efSummary}`;
      const pageCount=Math.max(1,Math.ceil(shown.length/100));state.page=Math.min(state.page,pageCount-1);
      const eventTable=efHTML+table(["Time","Event","Caster / attacker","Recipient / target","Ability","Amount"],shown.slice(state.page*100,(state.page+1)*100).map(e=>`<tr><td>${e.t.toFixed(3)}s</td><td>${esc(e.kind)}</td><td>${actorHTML(d.r[e.source])}</td><td>${actorHTML(d.r[e.target])}</td><td>${esc(e.skill || e.skill_id || "—")}</td><td>${e.kind==="death"?"—":number(e.amount)}</td></tr>`));
      root.innerHTML=`<section class="win cr-review"><div class="wh"><h2>${esc(doc.meta?.title || "Combat log")}</h2><span>${duration.toFixed(1)}s</span></div><div class="wb">
        <div class="row"><label>Combat mode <select data-control="mode"><option value="" ${!state.mode?'selected':''}>All recorded modes</option><option value="pve" ${state.mode==='pve'?'selected':''}>PvE</option><option value="pvp" ${state.mode==='pvp'?'selected':''}>PvP</option></select></label>${runMenu}${options.live?`<label><input type="checkbox" data-control="followLatest" ${state.followLatest?'checked':''}> Follow latest encounter</label>`:''}<label>Encounter <select data-control="segment">${doc.segments.map((s,i)=>(!matchesMode(s) || (state.run && (s.run_id || "legacy")!==state.run))?"":`<option value="${i}" ${i===state.segment?"selected":""}>${esc(s.label || s.boss || "Combat "+(i+1))}${Number.isInteger(s.continued_in)?(PIECE_LABELS[s.fragment] || ' (piece of a cut fight)'):''}</option>`).join("")}</select></label><label>Player <select data-control="actor"><option value="">All players</option>${d.rows.map(p=>`<option value="${esc(p.id)}" ${p.id===state.actor?"selected":""}>${esc(label(p))}</option>`).join("")}${foes.length?`<optgroup label="Opponents">${foes.map(e=>`<option value="${esc(e.id)}" ${e.id===state.actor?"selected":""}>${esc(label(e))}</option>`).join("")}</optgroup>`:""}</select></label><button class="btn small" data-color-settings>Class colors</button>${window.A2AssetHealth?'<button class="btn small" data-retry-images>Retry images</button><button class="btn small" data-export-images>Export image failures</button>':''}<label><input type="checkbox" data-control="insights" ${state.insights?"checked":""}> Encounter insights</label></div>
        ${(d.segment.encounter_type||doc.meta?.encounter_type||'').startsWith('pvp_')?(d.segment.arena?arenaHTML(d):'<p class="note">PvP recording · matched by mode, arena/encounter, ruleset and game version. Opponents are outside the recorded Self/Party roster. Only observed combat effects are shown; match results, objectives and kill credit are not inferred.</p>'):''}
        ${foe?opponentHTML(v):(foes.length?'<p class="small muted">Choose an opponent under <i>Player</i> to see the fight from their side.</p>':'')+unattributedHTML(v.unattributed)}
        ${rebuiltHTML(d.segment.heals_over_time)}
        <p class="small muted">${doc.meta?.installed_build?`Installed game version: ${esc(doc.meta.installed_build)} (${esc(doc.meta.installed_build_source)}). `:""}${d.segment.game_patch||doc.meta?.game_patch?`Version source: ${esc(buildLabel(d.segment.game_patch_source||doc.meta?.game_patch_source||"source not recorded"))}. `:""}${d.segment.zone?`Zone: ${esc(d.segment.zone)} · ${esc(d.segment.zone_source || "source not recorded")}. `:""}${d.segment.difficulty?`Difficulty: ${esc(d.segment.difficulty)} · ${esc(d.segment.difficulty_source || "source not recorded")}. `:""}${d.segment.encounter_type_source?`Encounter type source: ${esc(d.segment.encounter_type_source)}. `:""}${doc.meta?.region_source?`Region source: ${esc(doc.meta.region_source)}.`:""}</p>
        ${combinedHTML()}${archiveHTML()}${sharedHTML()}${fightHTML()}${qualityHTML}${classificationHTML(d)}${catalogHTML(d)}${state.mode?'<p class="small muted">Showing only encounters recorded as '+state.mode.toUpperCase()+'. Whole-run timing is hidden in this filtered view.</p>':runsHTML(d)}<div class="cr-tabs">${["summary","damage","taken","healing","deaths"].map((v,i)=>`<button class="btn small ${state.metric===v?"primary":""}" data-metric="${v}">${["Summary","Damage Done","Damage Taken","Healing","Death recaps"][i]}</button>`).join("")}<span class="cr-spacer"></span>${["table","timeline","events"].map(v=>`<button class="btn small ${state.view===v?"primary":""}" data-view="${v}">${v[0].toUpperCase()+v.slice(1)}</button>`).join("")}</div>
        <div class="cr-options">${[["graph","Graph"],["timeline","Timeline"],["skills","Skills"],["deaths","Deaths"],["heals","Healing"],["pets","Pets"],["combine","Combine pets with owner"]].map(([key,label])=>`<label><input type="checkbox" data-control="${key}" ${state[key]?"checked":""}> ${label}</label>`).join("")}</div>
        <div class="row"><span>Character builds:</span>${Object.values(d.r).filter(character).map(actorHTML).join(" ")}</div><div data-profile>${profileHTML()}</div><div data-colors hidden></div>${state.graph && state.metric!=="deaths"?graph(v,events):""}${latencyHTML(d)}${bossHPHTML(d)}${encounters(d)}${state.metric==="deaths"?recapsHTML(v):""}${state.insights?insightsHTML(d):""}
        ${state.view==="table" ? summary : state.view==="events" ? eventTable+`<div class="row"><button class="btn small" data-prev>Previous</button> ${state.page+1} / ${pageCount} · ${shown.length} events <button class="btn small" data-next>Next</button></div>` : ""}
        ${state.timeline && state.view==="timeline" ? timeline(v,events):""}
        ${detailsHTML}
        ${actionsHTML(v)}
        <p class="small muted">${d.events.some(e=>e.kind==="heal"&&!e.target)?"Some healing recipients are not carried by their packet variant. ":""}${!d.events.some(e=>e.kind==="death")?"No death markers recorded; zero counts do not establish a deathless run. ":""}${!(d.segment.positions || []).length&&!(d.segment.movement || []).length?"Movement replay is unavailable: no positions were recorded (recordings made before 0.2.350 have none).":""}</p>
        ${reportHTML()}${metadataHTML(d)}${ranksHTML(d)}${options.rankings?'<button class="btn small" data-rank-refresh>Refresh rankings</button>':""}${options.publish?'<details><summary>Publish this log</summary><div class="row"><select data-upload-vis aria-label="Upload visibility"><option>public</option><option>unlisted</option><option>private</option></select><button class="btn small" data-upload>Upload saved session</button><span data-upload-result></span></div></details>':""}<div data-replay></div>
        <div class="row"><input data-compare placeholder="Another log's link or ID" aria-label="Link or ID of the log to compare"><button class="btn small" data-compare-go ${options.compare?"":"disabled"}>Compare log</button><span data-compare-result></span><input type="file" data-compare-file accept=".json" aria-label="Compare a local a2log file"></div>
        <div data-comparison>${comparisonHTML(d)}</div>
      </div></section>`;
      bindArchive();bindCombined();
      root.querySelectorAll("[data-control]").forEach(e=>e.onchange=()=>{
        const key=e.dataset.control;
        if(key==='combine' && e.checked && state.actor)state.actor=refs()[state.actor]?.owner || state.actor;
        state[key]=e.type==='checkbox'?e.checked:key==='segment'?+e.value:e.value;state.page=0;
        if(key==='run' || key==='segment')state.followLatest=false;
        const changedEncounter=['mode','run','segment','followLatest'].includes(key);
        if(key==='mode'){state.run='';state.segment=Math.max(0,doc.segments.findIndex(matchesMode));}
        if(key==='run'){const index=doc.segments.findIndex(s=>matchesMode(s) && (!state.run || (s.run_id || 'legacy')===state.run));state.segment=Math.max(0,index);}
        if(changedEncounter){timelineHidden.clear();timelineCollapsed.clear();state.enemy='';state.actor='';ranks=null;state.timelineStart=0;timelineDetail='';}
        selectLatest();render();if(changedEncounter)requestRanks();
      });
      const mapping=root.querySelector('[data-export-mappings]');if(mapping)mapping.onclick=()=>{const c=doc.encounter_insights.segments.find(s=>s.segment===state.segment).catalog;const url=URL.createObjectURL(new Blob([JSON.stringify(c,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='aion2-mapping-report.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);root.querySelector('[data-mapping-status]').textContent='Mapping report download started.';};
      root.querySelectorAll("[data-recap]").forEach(e=>e.onclick=()=>{state.recap=e.dataset.recap;render();});
      root.querySelectorAll("[data-metric]").forEach(e=>e.onclick=()=>{state.metric=e.dataset.metric;state.page=0;render();});
      root.querySelectorAll("[data-actions]").forEach(e=>e.onclick=()=>{state.actions=e.dataset.actions;render();});
      root.querySelectorAll("[data-detail]").forEach(e=>e.onclick=()=>{state.detail=e.dataset.detail;render();});
      root.querySelectorAll("[data-view]").forEach(e=>e.onclick=()=>{state.view=e.dataset.view;if(state.view==="timeline")state.timeline=true;render();});
      root.querySelectorAll('[data-timeline-collapse]').forEach(b=>b.onclick=()=>{const id=b.dataset.timelineCollapse;timelineCollapsed.has(id)?timelineCollapsed.delete(id):timelineCollapsed.add(id);render();});
      root.querySelectorAll('[data-timeline-hide]').forEach(b=>b.onclick=()=>{timelineHidden.add(b.dataset.timelineHide);render();});
      root.querySelectorAll('[data-timeline-visible]').forEach(b=>b.onchange=()=>{b.checked?timelineHidden.delete(b.dataset.timelineVisible):timelineHidden.add(b.dataset.timelineVisible);render();});
      const showTimelines=root.querySelector('[data-timeline-show-all]');if(showTimelines)showTimelines.onclick=()=>{timelineHidden.clear();render();};
      const expandTimelines=root.querySelector('[data-timeline-expand-all]');if(expandTimelines)expandTimelines.onclick=()=>{timelineCollapsed.clear();render();};
      root.querySelectorAll('[data-attempt-segment]').forEach(e=>e.onclick=()=>{timelineHidden.clear();timelineCollapsed.clear();state.segment=+e.dataset.attemptSegment;state.timelineStart=0;timelineDetail="";state.enemy='';state.actor='';ranks=null;requestRanks();render();});
      const viewFight=root.querySelector("[data-view-combined]");if(viewFight)viewFight.onclick=()=>viewCombined(state.segment);
      const ownRecording=root.querySelector("[data-own-recording]");if(ownRecording)ownRecording.onclick=()=>{if(fight.own)doc=fight.own;fight=ownFight();render();};
      root.querySelectorAll("[data-enemy-filter]").forEach(e=>e.onclick=()=>{state.enemy=e.dataset.enemyFilter;render();});
      root.querySelector("[data-clear-enemy]").onclick=()=>{state.enemy="";render();};
      root.querySelectorAll("[data-series]").forEach(e=>e.onclick=()=>{state.hidden.add(e.dataset.series);render();});
      if(root.querySelector("[data-showall]"))root.querySelector("[data-showall]").onclick=()=>{state.hidden.clear();render();};
      root.querySelectorAll("[data-ef-col]").forEach(box=>{
        const k=box.dataset.efCol,search=box.querySelector("[data-ef-search]"),vals=()=>[...box.querySelectorAll("[data-ef-val]")];
        box.addEventListener("toggle",()=>{if(box.open){state.efOpen=k;root.querySelectorAll("[data-ef-col]").forEach(o=>{if(o!==box)o.open=false;});}else if(state.efOpen===k)state.efOpen="";});
        const find=()=>{const q=search.value.trim().toLowerCase();(state.efSearch||(state.efSearch={}))[k]=search.value;box.querySelectorAll("[data-ef-name]").forEach(l=>{l.hidden=!!q && !l.dataset.efName.includes(q);});};
        search.oninput=find;find();
        const keep=list=>{const all=efOptions[k].map(o=>o.v);state.ef.sel[k]=list.length===all.length?undefined:list;state.page=0;render();};
        vals().forEach(c=>c.onchange=()=>keep(vals().filter(x=>x.checked).map(x=>efOptions[k][+x.dataset.efVal].v)));
        box.querySelector("[data-ef-all]").onclick=()=>keep(efOptions[k].map(o=>o.v));
        box.querySelector("[data-ef-none]").onclick=()=>keep([]);
        box.querySelector("[data-ef-found]").onclick=()=>keep(vals().filter(x=>!x.closest("label").hidden).map(x=>efOptions[k][+x.dataset.efVal].v));
        if(state.efOpen===k && document.activeElement===document.body)search.focus({preventScroll:true});
      });
      root.querySelectorAll("[data-ef-range]").forEach(i=>i.onchange=()=>{state.ef[i.dataset.efRange]=i.value;state.page=0;render();});
      const efSort=root.querySelector("[data-ef-sort]");if(efSort)efSort.onchange=()=>{state.ef.sort=efSort.value;state.page=0;render();};
      const efClear=root.querySelector("[data-ef-clear]");if(efClear)efClear.onclick=()=>{state.ef=null;state.efSearch={};state.efOpen="";state.page=0;render();};
      if(root.querySelector("[data-prev]"))root.querySelector("[data-prev]").onclick=()=>{state.page=Math.max(0,state.page-1);render();};
      if(root.querySelector("[data-next]"))root.querySelector("[data-next]").onclick=()=>{state.page++;render();};
      bindImageExport();
      const retryImages=root.querySelector('[data-retry-images]');if(retryImages)retryImages.onclick=()=>{A2AssetHealth.retry();render();};
      root.querySelector("[data-color-settings]").onclick=()=>{const box=root.querySelector("[data-colors]");box.hidden=!box.hidden;settings(box);};
      root.querySelector("[data-compare-go]").onclick=async()=>{const text=root.querySelector("[data-compare]").value,id=logIdOf(text),msg=root.querySelector("[data-compare-result]");if(!id){msg.textContent="Paste another log's link, or its ID (6 to 16 letters and digits).";return;}msg.textContent="Loading…";try{addComparison(await options.compare(id),segmentOf(text));render();}catch(e){msg.textContent=e.message;}};
      root.querySelector("[data-compare-file]").onchange=async e=>{try{const imported=JSON.parse(await e.target.files[0].text());if(imported.format!=="a2log" || !Array.isArray(imported.segments))throw Error("Choose an a2log JSON file");addComparison(imported);render();}catch(e){root.querySelector("[data-compare-result]").textContent=e.message;}};
      root.querySelectorAll('[data-compare-segment]').forEach(e=>e.onchange=()=>{comparisons[+e.dataset.compareSegment].segment=+e.value;render();});
      root.querySelectorAll('[data-compare-player]').forEach(e=>e.onchange=()=>{comparisons[+e.dataset.index].players[e.dataset.comparePlayer]=e.value;render();});
      root.querySelectorAll('[data-compare-remove]').forEach(e=>e.onclick=()=>{comparisons.splice(+e.dataset.compareRemove,1);render();});
      const save=root.querySelector('[data-meta-save]');if(save)save.onclick=async()=>{
        save.disabled=true;
        try{
          const next=JSON.parse(JSON.stringify(doc)),current=doc.segments[state.segment];
          const runScope=root.querySelector('[data-meta-scope]').value==='run';
          const targets=runScope?next.segments.filter(s=>current.run_id && s.run_id===current.run_id):[next.segments[state.segment]];
          if(!targets.length)throw Error('This encounter has no recorded run ID. Choose this encounter only.');
          root.querySelectorAll('[data-meta]').forEach(e=>{
            const key=e.dataset.meta,value=e.value.trim(),previous=current[key]??doc.meta?.[key]??(key==='encounter_type'?'unknown':'');
            if(value===String(previous))return;
            if(key==='region'){next.meta ||= {};next.meta.region=value;next.meta.region_source='Manual post-capture override';return;}
            // A boss name belongs to its encounter, even when correcting a whole run.
            for(const segment of key==='boss'?[next.segments[state.segment]]:targets){
              segment[key]=value;
              if(['game_patch','zone','difficulty','encounter_type'].includes(key))segment[key+'_source']='Manual post-capture override';
              if(key==='game_patch')segment.game_patch_basis='manual';
            }
          });
          doc=await options.saveMetadata(next);ranks=null;requestRanks();render();
          root.querySelector('[data-meta-result]').textContent='Metadata saved to the local log. Uploaded copies are unchanged.';
        }catch(e){root.querySelector('[data-meta-result]').textContent=e.message;save.disabled=false;}
      };
      if(root.querySelector('[data-rank-refresh]'))root.querySelector('[data-rank-refresh]').onclick=requestRanks;
      root.querySelectorAll('[data-open-shared]').forEach(button=>button.onclick=()=>{if(options.openArchivePart)options.openArchivePart({id:button.dataset.openShared},state.mode);});
      if(root.querySelector('[data-upload]'))root.querySelector('[data-upload]').onclick=async()=>{const button=root.querySelector('[data-upload]');button.disabled=true;try{const r=await options.publish(root.querySelector('[data-upload-vis]').value);root.querySelector('[data-upload-result]').innerHTML=`<a href="${esc(r.url)}" target="_blank" rel="noopener">Open shared log</a>${r.ownership_warning?`<p>${esc(r.ownership_warning)}</p>`:''}`;document.dispatchEvent(new Event('a2log-uploaded'));}catch(e){root.querySelector('[data-upload-result]').textContent=e.message;}finally{button.disabled=false;}};
      root.querySelectorAll('[data-character]').forEach(e=>e.onclick=()=>{state.character=e.dataset.character;render();root.querySelector('[data-profile]').scrollIntoView({block:'nearest'});});
      bindProfile();
      const report=root.querySelector('[data-report-send]');if(report){
        const reason=root.querySelector('[data-report-reason]'),details=root.querySelector('[data-report-details]');reason.value=reportReason;details.value=reportDetails;root.querySelector('[data-report-status]').textContent=reportStatus;report.disabled=reportBusy;
        reason.onchange=()=>{reportReason=reason.value;};details.oninput=()=>{reportDetails=details.value;};
        report.onclick=async()=>{if(reportBusy)return;reportBusy=true;report.disabled=true;try{const result=await options.report({reason:reportReason,details:reportDetails});reportStatus=result.message+' Receipt: '+result.id;reportDetails='';}catch(e){reportStatus=e.message;}finally{reportBusy=false;if(root.isConnected)render();}};
      }
      root.querySelectorAll('[data-effect-detail]').forEach(marker=>{
        const show=e=>{timelineDetail=marker.dataset.effectDetail;const panel=root.querySelector('[data-effect-panel]');if(panel)panel.textContent=timelineDetail;const tip=root.querySelector('[data-effect-tooltip]');if(tip){tip.textContent=timelineDetail;tip.hidden=false;const bounds=marker.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(innerWidth-370,(e?.clientX||bounds.left)+12))+'px';tip.style.top=Math.max(8,Math.min(innerHeight-100,(e?.clientY||bounds.top)+22))+'px';}};
        marker.onpointerenter=show;marker.onpointermove=show;marker.onfocus=show;marker.onclick=show;
        marker.onpointerleave=()=>{const tip=root.querySelector('[data-effect-tooltip]');if(tip)tip.hidden=true;};marker.onblur=marker.onpointerleave;
        marker.onkeydown=e=>{if(e.key==='Enter' || e.key===' '){e.preventDefault();show();}};
      });
      root.querySelectorAll('[data-skill-icon]').forEach(image=>{image.onerror=()=>image.remove();});
      const graphMode=root.querySelector('[data-graph-mode]');if(graphMode)graphMode.onchange=()=>{state.graphMode=graphMode.value;render();};
      const hit=root.querySelector('[data-graph-hit]');
      if(hit && graphModel){
        let inspected=0;
        const inspect=t=>{const m=graphModel;inspected=Math.max(0,Math.min(m.duration,t));const i=Math.min(m.count-1,Math.floor(inspected/m.step));
          const rates=new Map();for(const [,series] of m.lines){const row=rates.get(series.actor)||{};row[series.kind]=series.values[i];rates.set(series.actor,row);}
          const rate=x=>x==null?'—':number(x)+'/s';
          const rows=[...rates].map(([actor,row])=>`<tr><td style="color:${color(d.r[actor]?.class)}">${esc(label(d.r[actor]))}</td><td>${rate(row['Damage done'])}</td><td>${rate(row.Healing)}</td><td>${rate(row['Damage taken'])}</td></tr>`);
          let html=`<p><b>${clock(inspected,true)}</b> · Total ${esc(m.primary.toLowerCase())}: ${rate(m.total[i])} · 10 s average: ${rate(m.roll[i])}</p>`+table(['Player','Damage done','Healing','Damage taken'],rows);
          const hpRows=[];for(const id of new Set(m.health.map(s=>s.entity))){const sample=m.health.filter(s=>s.entity===id && s.t<=inspected).sort((a,b)=>b.t-a.t)[0];if(sample)hpRows.push(`<tr><td>${esc(label(d.r[id]))}</td><td>${number(sample.current)}</td><td>${sample.max?number(sample.max):'Unavailable'}</td><td>${clock(sample.t,true)}</td></tr>`);}
          if(hpRows.length)html+=table([foe?'Opponent':'Boss','Remaining HP','Observed maximum','Sample time'],hpRows);
          root.querySelector('[data-graph-detail]').innerHTML=html;const cursor=root.querySelector('[data-graph-cursor]');cursor.setAttribute('d','M'+(60+880*inspected/m.duration)+' 20V180');cursor.setAttribute('visibility','visible');};
        const time=e=>{const box=hit.getBoundingClientRect();return (e.clientX-box.left)/Math.max(1,box.width)*graphModel.duration;};
        hit.onpointermove=e=>inspect(time(e));hit.onfocus=()=>inspect(inspected);
        hit.onclick=e=>{inspect(time(e));if(state.view==='timeline'){state.timelineStart=Math.max(0,inspected-(Number(state.timelineWindow)||graphModel.duration)/2);render();}};
        hit.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();inspect(inspected+(e.key==='ArrowLeft'?-1:1)*graphModel.step);}};
      }
      const windowControl=root.querySelector('[data-timeline-window]');if(windowControl)windowControl.onchange=()=>{state.timelineWindow=Number(windowControl.value);render();};
      for(const selector of ['[data-time-start]','[data-time-scrub]']){const input=root.querySelector(selector);if(input)input.onchange=()=>{state.timelineStart=Number(input.value);render();};}
      for(const [selector,direction] of [['[data-time-prev]',-1],['[data-time-next]',1]]){const button=root.querySelector(selector);if(button)button.onclick=()=>{state.timelineStart+=(Number(state.timelineWindow)||d.segment.duration)*direction;render();};}
      replay(d);
    }
    function addComparison(other,segment=0) {
      if(other.format!=="a2log" || !Array.isArray(other.players) || !Array.isArray(other.segments))throw Error("Choose an a2log document");
      comparisons.push({doc:other,segment:Math.min(segment,other.segments.length-1),players:{}});
    }
    const context=(document,segment)=>[segment.boss || segment.label || "Unknown",...['encounter_type','game_patch','difficulty'].map(k=>segment[k] || document.meta?.[k] || "Unknown")];
    function comparisonHTML(d) {
      return comparisons.map((c,index)=>{
        c.segment=Math.min(c.segment,c.doc.segments.length-1);
        const other=c.doc.segments[c.segment];if(!other)return "";
        const sums=new Map();for(const h of other.hits || [])sums.set(h.player,(sums.get(h.player)||0)+h.damage);
        const mismatch=JSON.stringify(context(doc,d.segment))!==JSON.stringify(context(c.doc,other));
        return `<h3>Comparison ${index+1} — ${esc(c.doc.meta?.title || "Other run")}</h3><div class="row"><label>Comparison encounter <select data-compare-segment="${index}">${c.doc.segments.map((s,i)=>`<option value="${i}" ${i===c.segment?'selected':''}>${esc(buildLabel(context(c.doc,s).join(' · ')))}</option>`).join('')}</select></label><button class="btn small" data-compare-remove="${index}">Remove</button></div><p class="small muted">Current: ${esc(buildLabel(context(doc,d.segment).join(' · ')))}. ${mismatch?'Encounter metadata differs. ':''}Recorded DPS is not adjusted for gear or missing packets. Select each player explicitly; multiple players of one class are never paired automatically.</p>${table(['Current player','Class','Current DPS','Comparison player','Comparison DPS','Difference'],d.rows.map(p=>{
          const candidates=(c.doc.players || []).filter(o=>o.class && o.class===p.class);const selected=candidates.find(o=>o.id===c.players[p.id]);
          const theirs=selected?(sums.get(selected.id)||0)/Math.max(.001,other.duration):null;const own=p.damage/Math.max(.001,d.segment.duration);
          return `<tr><td>${actorHTML(p)}</td><td>${esc(p.class)}</td><td>${number(own)}</td><td><select data-compare-player="${esc(p.id)}" data-index="${index}" aria-label="Same-class player to compare with"><option value="">Select same-class player</option>${candidates.map(o=>`<option value="${esc(o.id)}" ${o.id===selected?.id?'selected':''}>${esc(label(o))}</option>`).join('')}</select></td><td>${theirs===null?'Unavailable':number(theirs)}</td><td>${theirs?((own/theirs-1)*100).toFixed(1)+'%':'—'}</td></tr>`;
        }))}`;
      }).join('');
    }
    function reportHTML() {
      if(!options.report)return '';
      return `<details data-report-form ${reportDetails||reportStatus||reportBusy?'open':''}><summary>Report this shared log</summary><p class="small muted">Reports go privately to the server operator for human review. A report is not a verified finding. Do not include credentials or unnecessary personal information.</p><label>Reason <select data-report-reason><option value="privacy">Privacy concern</option><option value="harassment">Harassment</option><option value="suspected_tampering">Suspected data tampering</option><option value="wrong_metadata">Incorrect encounter metadata</option><option value="other">Other</option></select></label><label>Details (10–1,000 characters)<textarea data-report-details minlength="10" maxlength="1000" rows="3"></textarea></label><button class="btn small" data-report-send>Send report</button><p data-report-status role="status"></p></details>`;
    }
    function metadataHTML(d) {
      if(!options.saveMetadata || options.live || doc.meta?.capture_active)return `<p class="small muted">${esc(buildLabel(context(doc,d.segment).join(' · ')))}</p>`;
      return `<details><summary>Encounter metadata for comparisons</summary><p class="small muted">Correct completed recordings here. Choose this encounter or its recorded run for changed game version, category, difficulty and zone fields. Unchanged fields are preserved. Boss name applies only to this encounter; region applies to the session. Saving changes the local log; an uploaded copy is unchanged.</p><div class="row"><label>Apply changed fields to <select data-meta-scope><option value="encounter">This encounter</option>${d.segment.run_id?'<option value="run">All encounters in this run</option>':''}</select></label><label>Encounter type <select data-meta="encounter_type">${Object.entries(window.A2Community?.types || {unknown:'Unknown'}).map(([v,l])=>`<option value="${v}" ${v===(d.segment.encounter_type||doc.meta?.encounter_type||'unknown')?'selected':''}>${esc(l)}</option>`).join('')}</select></label>${['game_patch','difficulty','region','boss','zone'].map(k=>`<label>${esc(k==='game_patch'?'game version':k.replaceAll('_',' '))} <input data-meta="${k}" value="${esc(d.segment[k]||doc.meta?.[k]||'')}" maxlength="200"></label>`).join('')}<button class="btn small" data-meta-save>Save metadata</button><span data-meta-result></span></div></details>`;
    }
    // Recorded movement (0.2.350): world positions (``movement``: the entities' own movement records, where an
    // entity applied an effect or a cast aimed at it, a party member's status) drawn to the fight's own extent,
    // north up; older logs' arena-normalized ``positions`` play as before. The recording player's own movement is
    // not in the traffic, so their path runs between the points their effects and the casts at them give.
    function replay(d) {
      // the fight's movement merged with other public recordings of it, once asked for: each row from another
      // recording carries ``via``, its place in ``sources``
      const merged=mergedFor().get(state.segment),fromOthers=Array.isArray(merged?.movement)?merged:null;
      const world=fromOthers?.movement || d.segment.movement || [],flat=d.segment.positions || [],box=root.querySelector("[data-replay]");if(!box)return;
      const sourceName=i=>{const src=fromOthers?.sources?.[i];return src?`${src.uploader || "Anonymous"}'s recording`:"another recording";};
      const sourcesHTML=fromOthers?(()=>{const others=(fromOthers.sources || []).slice(1);if(!others.length)return `<p class="small muted">No other public recording of this fight was found.</p>`;
        return `<p class="small muted">Merged with ${others.filter(o=>!o.skipped).length} of ${others.length} other recordings of this fight: ${others.map((o,i)=>`${esc(sourceName(i+1))} (${o.skipped?esc(o.skipped):`clock ${o.offset>=0?"+":""}${Number(o.offset).toFixed(2)} s from ${number(o.shared_hits)} shared hits, ${number(o.positions)} positions`})`).join("; ")}. ${esc(fromOthers.note || "")}</p>`;})():"";
      const mergeHTML=options.movement&&!fromOthers?`<button class="btn small" data-merge ${merged?.loading?"disabled":""}>${merged?.loading?"Looking for other recordings…":"Add other recordings of this fight"}</button>${merged?.error?` <span class="small muted" role="status">${esc(merged.error)}</span>`:""}`:"";
      const bindMerge=()=>{const button=box.querySelector("[data-merge]");if(button)button.onclick=()=>mergeOthers(state.segment);};
      if(!world.length&&!flat.length){
        // A recording made before 0.2.350 holds no movement of its own, but a newer recording of the same fight can.
        if(options.movement){box.innerHTML=`<h3>Recorded movement replay</h3><p class="small muted">This recording holds no movement (recordings made before 0.2.350 have none).${fromOthers?"":" Another public recording of this fight may hold it."}</p>${sourcesHTML}${mergeHTML}`;bindMerge();}
        return;
      }
      const tokens={};let at=p=>[100*p.x,100*p.y,false],note="",rooms=null,scale=null;
      if(world.length){
        ({at,rooms,scale}=frameMovement(world,id=>d.r[id]?.is_boss,!!d.segment.boss));
        for(const p of world)(tokens[p.entity] ||= []).push(p);
        const own=tokens[d.segment.ping_recorder] || [],stamps=own.filter(p=>p.src==="applied"||p.src==="targeted").length;
        const borrowed=own.filter(p=>p.via).length;
        note=`${world.length} recorded positions of ${Object.keys(tokens).length} players and enemies.`+(own.length?(borrowed?` The recording player's own movement comes from ${borrowed} positions in the other recordings of this fight; ${stamps} more are where they applied an effect or a cast aimed at them.`:` The game does not send the recording player's own movement: ${stamps} of their ${own.length} positions are where they applied an effect or a cast aimed at them, and the path is drawn between them. A party member's upload of the same fight records their movement.`):"");
      }else for(const p of flat)(tokens[p.entity] ||= []).push(p);
      for(const frames of Object.values(tokens))frames.sort((a,b)=>a.t-b.t);
      // the fight's actors, and a player of the log who only moved in it (no hit or event of theirs in this fight)
      const r={...d.r};for(const p of doc.players || [])if(tokens[p.id]&&!r[p.id])r[p.id]=p;
      for(const e of d.segment.entities || [])if(e&&tokens[e.id]&&!r[e.id])r[e.id]=e;          // an add that only moved (no hit of or on it yet)
      // Which side each token fights on (0.2.393). The recording side is the log's players and the summons they own;
      // the enemy side the bosses, their adds and clones, the other side's players and the summons those own. A summon
      // follows its owner. One the recording did not link to an owner is placed by what it did: the class of its skills
      // (a party Spiritmaster's spirits strike with Spiritmaster skills), striking the enemy side or healing the party.
      // Struck party members do not count against it: the recordings hold a summon's own strikes with its owner as
      // the target. Nothing to tell leaves it a summon of neither side, never an enemy for want of an owner.
      const friendly=new Set((doc.players || []).map(p=>p.id)),evs=d.segment.events || [];
      const others=Object.values(r).filter(e=>e&&!friendly.has(e.id)&&(e.is_player||e.kind==="player"));
      const allyClasses=new Set((doc.players || []).map(p=>String(p.class || "").toLowerCase()).filter(Boolean));
      const foeClasses=new Set(others.map(e=>String(e.class || "").toLowerCase()).filter(Boolean));
      for(const ev of evs)if(others.some(o=>o.id===ev.source)){const c=skillClass(ev.skill_id);if(c)foeClasses.add(c);}
      const unlinked={};
      for(const e of Object.values(r)){if(!e||e.kind!=="pet"||e.owner)continue;let ally=0,foe=0;const struck=new Set(),seen={};
        for(const ev of evs){if(ev.source!==e.id)continue;const c=skillClass(ev.skill_id),t=r[ev.target];if(c)seen[c]=(seen[c]||0)+1;
          if(c&&allyClasses.has(c)&&!foeClasses.has(c))ally++;else if(c&&foeClasses.has(c)&&!allyClasses.has(c))foe++;
          if(ev.kind==="damage"){if(t&&!friendly.has(t.id)&&(t.is_boss||t.kind==="enemy"||t.is_player))ally++;else if(friendly.has(ev.target))struck.add(ev.target);}
          if(ev.kind==="heal"&&friendly.has(ev.target))ally++;}
        if(struck.size>1)foe+=struck.size;             // a summon striking several party members is the other side's
        const cls=Object.entries(seen).sort((a,b)=>b[1]-a[1])[0]?.[0];if(cls&&!e.class)r[e.id]={...e,class:cls};
        unlinked[e.id]=!others.length&&foe===0?"ally":ally>foe?"ally":foe>ally?"enemy":"neutral";}
      const sideOf=(id,depth=0)=>{const e=r[id];if(friendly.has(id))return "ally";if(!e)return "neutral";if(e.is_boss)return "enemy";
        if(e.owner&&depth<8)return r[e.owner]?sideOf(e.owner,depth+1):"neutral";if(e.is_player||e.kind==="player")return "enemy";
        return e.kind==="pet"?unlinked[id]||"neutral":"enemy";};
      const shade=id=>{const e=r[id],k=kindOf(id);return k==="boss"||k==="add"?"#ef6262":e&&(k==="player"||k==="pet")?color(e.class):"#9a9a9a";};
      // The key below the replay: each kind of token this fight holds, drawn as the replay draws it, then its players
      // by name in their class colours (only the classes when there are more than 12 of them). Unticking an entry
      // hides it on the replay, and in a Raid Planner plan made from it.
      // A summon of the recording side (or of neither) is a pet in its owner's class colour; one of the enemy side is
      // drawn and listed with the enemies (0.2.393: an ally summoner's spirits were listed as enemies that appeared).
      // An NPC of the boss's side, no one's summon, that struck the party in a boss fight is the boss's add or clone,
      // drawn in the boss's colour (0.2.393): the Ferocious Horn Den's clones strike under the plain Attack. Since 0.2.394
      // the meter also records the casts and positions of a boss's adds and clones (NPCs spawned near the boss, striking
      // the party or casting at it while the boss is fought) and of no other NPC, so a caster in a boss fight's npc_casts that is not
      // a boss, a player or a summon is one too.
      const bossFight=Object.values(r).some(e=>e?.is_boss);
      const struckParty=new Set(bossFight?evs.filter(ev=>ev.kind==="damage"&&friendly.has(ev.target)).map(ev=>ev.source):[]);
      if(bossFight)for(const c of d.segment.npc_casts || [])if(!r[c.source]?.is_boss&&!r[c.source]?.owner&&r[c.source]?.kind!=="pet")struckParty.add(c.source);
      const kindOf=id=>{const e=r[id];return e?.is_boss?"boss":character(e)?"player":(e?.kind==="pet"||e?.owner)&&sideOf(id)!=="enemy"?"pet"
        :!e?.owner&&e?.kind!=="pet"&&struckParty.has(id)?"add":"enemy";};
      const shown=id=>{const k=kindOf(id);return k==="player"?!replayHidden.has("id:"+id)&&!replayHidden.has("class:"+r[id].class):!replayHidden.has(k);};
      // Why everyone moved (0.2.363): the bosses' casts, each drawn for a few seconds from its time as a ring on the
      // caster, a marker where it was aimed (the game sends the aim as the target's place, the caster's own for an
      // effect around itself, or elsewhere for one placed on the ground) and a wedge for the way the caster faced;
      // and the enemies and pets that first appear during the fight, ringed where they appeared. Both are listed
      // under the slider as they happen, and the slider carries a tick at each.
      const CAST_SHOW=2.5,SPAWN_SHOW=3,NEAR=60;
      const casts=world.length?(d.segment.npc_casts || []).filter(c=>tokens[c.source]&&Number.isFinite(c.t)).sort((a,b)=>a.t-b.t):[];
      // The measured area of a boss skill (0.2.365): by the skill's own id, or per boss for a generic one such as
      // the plain Attack; its life on the replay is the longer of 1.5 s and the measured delay to its first hit plus one.
      const aoeOf=c=>{if(!aoeShapes||!scale)return null;return aoeShapes[String(c.skill_id)]||aoeShapes[`${r[c.source]?.name||""}|${c.skill_id}`]||null;};
      const metres=u=>`${(u/100).toFixed(u<1000?1:0)} m`;
      const oldText=a=>a.shape==="circle_aim"?`circle of ${metres(a.radius)} around the aim`:a.shape==="circle_caster"?`circle of ${metres(a.radius)} around the caster`:a.shape==="cone"?`${2*a.angle}° cone ${metres(a.radius)} long`:a.shape==="line"?`line ${metres(a.length)} long, ${metres(2*a.half_width)} wide`:a.shape==="ring"?`ring from ${metres(a.inner)} to ${metres(a.radius)} around the caster`:String(a.shape);
      // the log server 0.2.172 catalog's dash, trail and wedges (0.2.393), each named with its own fit
      const pathText=p=>`${p.shape==="trail"?"trail":"dash"} ${metres(2*(p.half_width||0))} wide along its path for ${(p.span||0).toFixed(1)} s${p.shape==="trail"?`, each part staying ${(p.duration||0).toFixed(1)} s`:""}`;
      const arcsText=a=>{const n=(a.segments || []).length;return `${n} wedge${n===1?"":"s"} of ${metres(a.radius||0)} around the caster${n>1?", safe between them":""}`;};
      const aoeText=a=>{const {path,arcs}=aoeExtras(a);return path||arcs?[path&&pathText(path),arcs&&arcsText(arcs)].filter(Boolean).join(" and "):oldText(a);};
      const fitText=f=>`(${[f.confidence,f.casts!=null?`${f.casts} casts`:"",Number.isFinite(f.accuracy)?`${Math.round(f.accuracy*100)}% of the positions explained`:""].filter(Boolean).join(", ")})`;
      const measuredText=a=>{const {path,arcs}=aoeExtras(a);
        return path||arcs?[path&&`${pathText(path)} ${fitText({...a,...path})}`,arcs&&`${arcsText(arcs)} ${fitText({...a,...arcs})}`].filter(Boolean).join(" and "):`${oldText(a)} ${fitText(a)}`;};
      const spawns=world.length?Object.entries(tokens).filter(([id,frames])=>frames.length&&frames[0].t>1&&(kindOf(id)==="enemy"||kindOf(id)==="add")&&String(id)!==String(d.segment.ping_recorder)).map(([id,frames])=>({id,t:frames[0].t,frame:frames[0]})).sort((a,b)=>a.t-b.t):[];
      // Deaths and revives (0.2.393): a player who died shows a ✕ where they fell and a greyed token until they are
      // revived, and a revive rings them for a moment; both are listed with the casts and ticked on the slider.
      const LIFE_SHOW=3,HIT_SHOW=2;
      const lives=[];for(const ev of evs){if((ev.kind!=="death"&&ev.kind!=="revive")||!Number.isFinite(ev.t)||!tokens[ev.target]||!character(r[ev.target]))continue;
        if(!lives.some(l=>l.id===ev.target&&l.kind===ev.kind&&Math.abs(l.t-ev.t)<.05))lives.push({kind:ev.kind,t:ev.t,id:ev.target});}
      lives.sort((a,b)=>a.t-b.t);
      const deadSince=(id,t)=>{let dead=null;for(const l of lives){if(l.t>t)break;if(l.id===id)dead=l.kind==="death"?l:null;}return dead;};
      // Where the enemy side's other NPCs struck a player (0.2.393): a boss's clone or add, which the game often sends
      // no position of (the Ferocious Horn Den's leaping clone strikes far from the boss), drawn where the player stood.
      const addHits=world.length?evs.filter(ev=>ev.kind==="damage"&&Number.isFinite(ev.t)&&tokens[ev.target]&&character(r[ev.target])&&r[ev.source]
        &&!r[ev.source].is_boss&&!character(r[ev.source])&&(kindOf(ev.source)==="enemy"||kindOf(ev.source)==="add")).sort((a,b)=>a.t-b.t):[];
      // a hit's skill unless it is the plain Attack, and the player struck with their class ("Clone hit Testally · Cleric")
      const hitSkill=h=>String(h.skill_id)==="1800000"||h.skill==="Attack"||!(h.skill || h.skill_id)?"":String(h.skill || h.skill_id);
      const struckText=id=>nameOf(id)+(r[id]?.class?` · ${r[id].class[0].toUpperCase()+r[id].class.slice(1)}`:"");
      const keyHTML=(()=>{
        const ids=Object.keys(tokens),me=d.segment.ping_recorder,ring=' stroke="#fff" stroke-dasharray="1 1" stroke-width=".75"';
        const of=k=>ids.filter(id=>kindOf(id)===k),swatch=inner=>`<svg viewBox="0 0 10 10" width="16" height="16" aria-hidden="true">${inner}</svg>`;
        const dot=(fill,radius,extra="")=>swatch(`<circle cx="5" cy="5" r="${radius}" fill="${fill}"${extra}/>`);
        const item=(icon,text,key)=>key?`<li><label><input type="checkbox" data-key-toggle="${esc(key)}" ${replayHidden.has(key)?"":"checked"}>${icon}<span>${text}</span></label></li>`:`<li>${icon}<span>${text}</span></li>`;
        const kinds=[of("boss").length&&item(dot("#ef6262",4.5),"Boss","boss"),tokens[me]&&item(dot(shade(me),3,ring),"Recording player"),
          of("pet").length&&item(dot("currentColor",2.1),"Pet or summon, in its owner's class colour","pet"),of("add").length&&item(dot("#ef6262",1.8),"Boss add or clone: an enemy that struck the party, or cast, during the boss fight","add"),of("enemy").length&&item(dot("#9a9a9a",2.1),"Other enemy","enemy"),
          world.length&&(of("boss").length||of("player").length)&&item(swatch('<polyline points="1,8 4,4 6.5,6 9,2" fill="none" stroke="currentColor" stroke-opacity=".6" stroke-width="1.2"/>'),"Movement in the last 6 seconds","trail"),
          item(dot("currentColor",3,' fill-opacity=".35"'),`Faded: last seen over 8 seconds ago, or outside the fight area; gone once unseen for ${GONE} seconds (a minute for players and bosses)`),
          rooms&&item('<svg viewBox="0 0 10 10" width="16" height="16" aria-hidden="true" data-key-room></svg>',"Arena","arena"),
          casts.length&&item(swatch('<circle cx="3.5" cy="5" r="2.4" fill="none" stroke="#f0c050" stroke-width=".9"/><line x1="3.5" y1="5" x2="8" y2="5" stroke="#f0c050" stroke-width=".7" stroke-dasharray="1 .7"/><circle cx="8" cy="5" r="1.3" fill="#f0c050"/>'),"Boss cast: ringed on the caster, a marker where it was aimed, a wedge for its facing","casts"),
          casts.some(c=>aoeOf(c))&&item(swatch('<path d="M2,8 L8,8 A6,6 0 0 0 2,2 Z" fill="#f06060" fill-opacity=".3" stroke="#f06060" stroke-width=".7"/>'),"Measured area of a boss skill: the shape its hits landed in across the public recordings","aoe"),
          casts.some(c=>{const a=aoeOf(c),x=a&&aoeExtras(a);return x&&(x.path||x.arcs);})&&item(swatch('<polyline points="1.6,8.2 4.2,5 8.4,3.2" fill="none" stroke="#f06060" stroke-opacity=".4" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
            +swatch('<path d="M5,5 L9.3,3.4 A4.6,4.6 0 0 0 6.6,0.7 Z M5,5 L0.7,6.6 A4.6,4.6 0 0 0 3.4,9.3 Z" fill="#f06060" fill-opacity=".3" stroke="#f06060" stroke-width=".6"/>'),"Measured area: a dash or trail along the boss's path; wedges with safe gaps between them"),
          spawns.length&&item(swatch('<circle cx="5" cy="5" r="3.6" fill="none" stroke="#9fd36f" stroke-width=".9" stroke-dasharray="1.2 .8"/>'),"Appeared: an enemy first seen here during the fight (an add, or a summon of the other side)","spawns"),
          lives.length&&item(swatch('<path d="M2.6,2.6 L7.4,7.4 M7.4,2.6 L2.6,7.4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>'),"Death: a ✕ where a player fell, their token greyed until revived; a ring when revived","lives"),
          addHits.length&&item(swatch('<circle cx="5" cy="5" r="3.4" fill="none" stroke="#ef6262" stroke-width=".9"/><circle cx="5" cy="5" r="1.4" fill="#ef6262"/>'),"Struck by an add or a boss's clone: where it hit a player (recordings before 0.2.394 hold no position of most adds)","hits")].filter(Boolean);
        const players=of("player").sort((a,b)=>(b===me)-(a===me)||label(r[a]).localeCompare(label(r[b])));
        const classes=[...new Set(players.map(id=>r[id].class).filter(Boolean))].sort(),named=c=>esc(c[0].toUpperCase()+c.slice(1));
        const who=players.length>12?classes.map(c=>item(dot(color(c),3),named(c),"class:"+c)):players.map(id=>item(dot(shade(id),3,id===me?ring:""),`<span translate="no">${esc(label(r[id]))}</span>${r[id].class?` · <span>${named(r[id].class)}</span>`:""}`,"id:"+id));
        return `<div class="cr-key"><strong>Key</strong> <span class="small muted">Untick an entry to hide it on the replay.</span> <button class="btn small" type="button" data-key-showall hidden>Show all</button>`
          +`<ul aria-label="Key">${kinds.join("")}</ul>${who.length?`<ul aria-label="${players.length>12?"Classes":"Players"}">${who.join("")}</ul>`:""}</div>`;
      })();
      const ticked=casts.length||spawns.length||lives.length||addHits.length;
      box.innerHTML=`<h3>Recorded movement replay</h3>${note?`<p class="small muted">${esc(note)}</p>`:""}${sourcesHTML}${mergeHTML}<button class="btn small" data-play>Play</button> <button class="btn small" data-rewind>Rewind</button> <label class="cr-speed">Speed <select data-speed aria-label="Playback speed">${SPEEDS.map(v=>`<option value="${v}" ${v===replaySpeed()?"selected":""}>${v}×</option>`).join("")}</select></label><input data-scrub type="range" min="0" step="0.1" value="0" aria-label="Replay time" ${ticked?'list="cr-ticks"':""}><output data-clock></output>${ticked?`<datalist id="cr-ticks">${[...new Set([...casts.map(c=>c.t),...spawns.map(x=>x.t),...lives.map(l=>l.t),...addHits.map(h=>h.t)].map(t=>t.toFixed(1)))].map(t=>`<option value="${t}"></option>`).join("")}</datalist>`:""}${rooms?`<label class="cr-room-shape">Arena <select data-room-shape>${[["circle","Circle"],["square","Square"]].map(([k,v])=>`<option value="${k}" ${k===roomShape()?"selected":""}>${v}</option>`).join("")}</select></label>`:""}<div class="cr-replay-body${ticked?" has-events":""}"><svg class="cr-arena" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet" aria-label="Recorded positions"><g data-room></g><g data-marks></g><g data-tokens></g></svg>${ticked?`<section class="cr-events" aria-label="Boss casts and events"><h4 class="cr-events-head">Casts and events <span class="small muted">· select one to go to it</span></h4><ol data-events></ol></section>`:""}</div>${keyHTML}<button class="btn small" data-plan>Import into Raid Planner</button><span data-plan-status role="status"></span>`;
      // the arena behind the tokens: the boss room the fight's positions suggest, as the chosen shape
      const drawRoom=()=>{const a=replayHidden.has("arena")?null:rooms?.[roomShape()],keyRoom=box.querySelector("[data-key-room]");if(keyRoom)keyRoom.innerHTML=roomShape()==="circle"?'<circle class="cr-room" cx="5" cy="5" r="4"/>':'<rect class="cr-room" x="1" y="1" width="8" height="8"/>';box.querySelector("[data-room]").innerHTML=!a?"":`${roomShape()==="circle"?`<circle class="cr-room" cx="${a.x.toFixed(2)}" cy="${a.y.toFixed(2)}" r="${a.r.toFixed(2)}">`:`<rect class="cr-room" x="${(a.x-a.r).toFixed(2)}" y="${(a.y-a.r).toFixed(2)}" width="${(2*a.r).toFixed(2)}" height="${(2*a.r).toFixed(2)}">`}<title>Arena: the ground this fight covered, with room to spare</title>${roomShape()==="circle"?"</circle>":"</rect>"}`;};
      drawRoom();
      const shape=box.querySelector("[data-room-shape]");if(shape)shape.onchange=()=>{try{localStorage.setItem(ROOM_KEY,shape.value);}catch(e){/* this view only */}drawRoom();};
      const scrub=box.querySelector("[data-scrub]");scrub.max=d.segment.duration;
      // the last frame at or before t (frames are sorted by time), then a step between it and the next one
      // when they are at most 6 s apart: a longer gap holds the last known place, fading after 8 s
      const before=(frames,t)=>{let lo=0,hi=frames.length;while(lo<hi){const m=(lo+hi)>>1;if(frames[m].t<=t)lo=m+1;else hi=m;}return lo-1;};
      const place=(frames,t)=>{const i=before(frames,t);if(i<0)return null;
        const a=frames[i],b=frames[i+1];const f=b&&b.t-a.t<=6?(t-a.t)/Math.max(.001,b.t-a.t):0;const [ax,ay,ao]=at(a);if(!f)return [ax,ay,t-a.t,a,i,ao];const [bx,by,bo]=at(b);return [ax+(bx-ax)*f,ay+(by-ay)*f,0,a,i,ao||bo];};
      let clock=0;  // the replay's own time: the slider rounds to its 0.1 s step, which would swallow each frame's few ms
      const draw=t=>{clock=t;scrub.value=t;box.querySelector("[data-clock]").textContent=t.toFixed(1)+"s";box.querySelector("[data-tokens]").innerHTML=Object.entries(tokens).map(([id,frames])=>{
        const here=shown(id)&&place(frames,t);if(!here)return "";const [x,y,stale,last,i,out]=here,e=r[id],k=kindOf(id),size=k==="boss"?3:k==="player"?2:k==="add"?1.8:1.4;
        if(stale>(k==="player"||k==="boss"?GONE_LONG:GONE))return "";
        const dead=k==="player"&&!replayHidden.has("lives")?deadSince(id,t):null;
        let first=i;while(first>0&&frames[first-1].t>=t-6)first--;
        const trail=world.length&&!replayHidden.has("trail")&&(e?.is_boss||character(e))?frames.slice(first,i+1).map(at).concat([[x,y]]).map(([a,b])=>`${a.toFixed(2)},${b.toFixed(2)}`).join(" "):"";
        return `${trail?`<polyline points="${trail}" fill="none" stroke="${shade(id)}" stroke-opacity=".35" stroke-width=".6"/>`:""}<circle cx="${x.toFixed(2)}" cy="${y.toFixed(2)}" r="${size}" fill="${shade(id)}" fill-opacity="${dead?.2:stale>8||out?.35:1}"${id===d.segment.ping_recorder?' stroke="#fff" stroke-dasharray="1 1" stroke-width=".5"':""}><title>${esc(k==="add"?addName(id):label(e))}${dead?` · dead since ${dead.t.toFixed(1)}s`:""}${last.src?` · ${esc(last.src)} at ${last.t.toFixed(1)}s`:""}${last.via?` · from ${esc(sourceName(last.via))}`:""}${out?" · outside the fight area":""}</title></circle>`;}).join("");drawMarks(t);};
      // the casts and appearances around t: markers on the arena, and the strip under the slider
      const addName=id=>addNameOf(r[id]);
      const worldAt=(frames,t)=>{const i=before(frames,t);return i<0?null:frames[i];},nameOf=id=>kindOf(id)==="add"?addName(id):r[id]?.name||label(r[id]);
      const f2=v=>v.toFixed(2),rad=deg=>deg*Math.PI/180;
      // A measured area where the cast happened: around its aim or its caster, or along the caster's facing (the cast's
      // own, else the caster's heading, else the way from the caster to a distant aim), in world units scaled to the view.
      const facingOf=(c,bw)=>{if(c.facing!=null)return c.facing;if(bw.heading!=null)return bw.heading;
        const tw=c.target&&tokens[c.target]?worldAt(tokens[c.target],c.t):null,aim=c.pos?{x:c.pos[0],y:c.pos[1]}:tw;
        return aim&&Math.hypot(aim.x-bw.x,aim.y-bw.y)>100?Math.atan2(aim.y-bw.y,aim.x-bw.x)*180/Math.PI:null;};
      // the caster's recorded track from t0 to t1 in view units: its place then, each position between, its place at t1
      const track=(frames,t0,t1)=>{const pts=[],a=place(frames,t0);if(a)pts.push([a[0],a[1]]);
        for(let i=before(frames,t0)+1;i<frames.length&&frames[i].t<t1;i++)if(frames[i].t>t0)pts.push(at(frames[i]).slice(0,2));
        const b=t1>t0&&place(frames,t1);if(b)pts.push([b[0],b[1]]);return pts;};
      // A dash (0.2.393): the caster's track from the cast to ``span`` s after it, 2 × ``half_width`` wide with round
      // ends, drawn from the cast and fading once the caster is through; a trail the same track where the caster
      // passed in the last ``duration`` s, so each part stays that long after it went by.
      const pathSVG=(p,c,t,title)=>{const span=p.span||0,trail=p.shape==="trail",lasts=p.duration||0;if(t>c.t+span+(trail?lasts:.6))return "";
        const from=trail?Math.max(c.t,t-lasts):c.t,to=trail?Math.min(t,c.t+span):c.t+span;if(to<from)return "";
        let pts=track(tokens[c.source],from,to);if(!pts.length)return "";if(pts.length<2)pts=[pts[0],[pts[0][0]+.01,pts[0][1]]];
        const fade=trail||t<=c.t+span?.9:.9*(1-(t-c.t-span)/.6),line=pts.map(([x,y])=>`${f2(x)},${f2(y)}`).join(" ");
        return `<g class="cr-aoe cr-aoe-path cr-aoe-${trail?"trail":"dash"}" style="opacity:${f2(fade)}"><polyline class="cr-aoe-band" style="stroke-width:${f2(Math.max(.4,2*scale(p.half_width||0)))}" points="${line}"/><polyline class="cr-aoe-way" points="${line}"/><title>${esc(title)}</title></g>`;};
      // Wedges with safe gaps (0.2.393): each [a0, a1] degrees off the caster's facing at the cast, counter-clockwise
      // as the cone's, within ``radius`` (beyond ``inner``) of where it stood; the gaps between them stay undrawn.
      const arcsSVG=(a,c,t,title)=>{const t0=a.anchor==="hit"?c.t+(a.delay||0):c.t,bw=worldAt(tokens[c.source],t0)||worldAt(tokens[c.source],t);if(!bw)return "";
        const age=(t-c.t)/aoeLife(a),facing=facingOf(c,bw);if(age>1||facing==null)return "";
        const [bx,by]=at(bw),R=scale(a.radius||0),Ri=scale(a.inner||0),pt=(d,deg)=>`${f2(bx+d*Math.cos(rad(deg)))},${f2(by-d*Math.sin(rad(deg)))}`;
        const wedges=(a.segments || []).map(([a0,a1])=>{const sweep=Math.min(359.9,a1-a0);if(!(sweep>0)||!(R>0))return "";const f0=facing+a0,f1=f0+sweep,big=sweep>180?1:0;
          return `<path class="cr-aoe-arc" d="${Ri>0?`M${pt(Ri,f0)} L${pt(R,f0)} A${f2(R)},${f2(R)} 0 ${big} 0 ${pt(R,f1)} L${pt(Ri,f1)} A${f2(Ri)},${f2(Ri)} 0 ${big} 1 ${pt(Ri,f0)} Z`:`M${f2(bx)},${f2(by)} L${pt(R,f0)} A${f2(R)},${f2(R)} 0 ${big} 0 ${pt(R,f1)} Z`}"/>`;}).join("");
        return wedges?`<g class="cr-aoe cr-aoe-arcs" style="opacity:${f2(.9*(1-age))}">${wedges}<title>${esc(title)}</title></g>`:"";};
      const aoeSVG=(a,c,t,title)=>{const extra=aoeExtras(a);if(extra.path||extra.arcs)return (extra.arcs?arcsSVG(extra.arcs,c,t,title):"")+(extra.path?pathSVG(extra.path,c,t,title):"");
        const t0=a.anchor==="hit"?c.t+(a.delay||0):c.t,bw=worldAt(tokens[c.source],t0)||worldAt(tokens[c.source],t);if(!bw)return "";
        const tw=c.target&&tokens[c.target]?worldAt(tokens[c.target],c.t):null,aim=c.pos?{x:c.pos[0],y:c.pos[1]}:tw||bw,age=(t-c.t)/aoeLife(a);if(age>1)return "";
        const [bx,by]=at(bw),[ax,ay]=at(aim),tip=`<title>${esc(title)}</title>`,style=`opacity:${f2(.9*(1-age))}`,cls=`class="cr-aoe cr-aoe-${a.shape}"`;
        let facing=c.facing!=null?c.facing:bw.heading!=null?bw.heading:null;if(facing==null&&Math.hypot(aim.x-bw.x,aim.y-bw.y)>100)facing=Math.atan2(aim.y-bw.y,aim.x-bw.x)*180/Math.PI;
        if(a.shape==="circle_aim")return `<circle ${cls} style="${style}" cx="${f2(ax)}" cy="${f2(ay)}" r="${f2(scale(a.radius))}">${tip}</circle>`;
        if(a.shape==="circle_caster"||(a.shape==="cone"&&a.angle>=180))return `<circle ${cls} style="${style}" cx="${f2(bx)}" cy="${f2(by)}" r="${f2(scale(a.radius))}">${tip}</circle>`;
        if(a.shape==="ring"){const ro=scale(a.radius),ri=scale(a.inner);return `<circle ${cls} style="${style};stroke-width:${f2(Math.max(.4,ro-ri))}" cx="${f2(bx)}" cy="${f2(by)}" r="${f2((ro+ri)/2)}">${tip}</circle>`;}
        if(facing==null)return "";
        if(a.shape==="cone"){const R=scale(a.radius),a0=rad(facing-a.angle),a1=rad(facing+a.angle);return `<path ${cls} style="${style}" d="M${f2(bx)},${f2(by)} L${f2(bx+R*Math.cos(a0))},${f2(by-R*Math.sin(a0))} A${f2(R)},${f2(R)} 0 ${a.angle>90?1:0} 0 ${f2(bx+R*Math.cos(a1))},${f2(by-R*Math.sin(a1))} Z">${tip}</path>`;}
        if(a.shape==="line"){const L=scale(a.length),W=scale(a.half_width),f=rad(facing),ux=Math.cos(f),uy=-Math.sin(f),px=-uy,py=ux;
          const pts=[[bx+px*W,by+py*W],[bx+ux*L+px*W,by+uy*L+py*W],[bx+ux*L-px*W,by+uy*L-py*W],[bx-px*W,by-py*W]];return `<polygon ${cls} style="${style}" points="${pts.map(([x,y])=>`${f2(x)},${f2(y)}`).join(" ")}">${tip}</polygon>`;}
        return "";};
      // where a cast was aimed, from the caster's and the target's places when it was cast
      const whereOf=c=>{const target=c.target&&r[c.target]?nameOf(c.target):"";if(!c.pos)return target?`at ${target}`:"";
        const cw=worldAt(tokens[c.source],c.t),tw=c.target&&tokens[c.target]?worldAt(tokens[c.target],c.t):null;
        const dc=cw?Math.hypot(c.pos[0]-cw.x,c.pos[1]-cw.y):Infinity,dt=tw?Math.hypot(c.pos[0]-tw.x,c.pos[1]-tw.y):Infinity;
        return dt<=NEAR&&target?`at ${target}`:dc<=NEAR?"around itself":"on the ground"+(target?` near ${target}`:"");};
      // The list beside the arena (0.2.372): every cast and appearance the key shows, with its time, in a box of its
      // own size that scrolls, so the arena never moves as they happen (until 0.2.371 a strip above the arena listed
      // the ones in progress and pushed it down with each). The same casts at the same moment, such as one skill from a
      // boss's clones, are one row with a count. The rows in progress are marked, and the list follows the replay.
      let events=[],eventAt=-1;
      const listEvents=()=>{const list=box.querySelector("[data-events]");if(!list)return;const all=[];
        if(!replayHidden.has("casts"))for(const c of casts)if(shown(c.source)){const area=replayHidden.has("aoe")?null:aoeOf(c);
          all.push({kind:"cast",t:c.t,last:c.t,show:Math.max(CAST_SHOW,area?areaLife(area):0),who:nameOf(c.source),what:String(c.skill || c.skill_id),where:whereOf(c),area:area?aoeText(area):""});}
        if(!replayHidden.has("spawns"))for(const sp of spawns)if(shown(sp.id))all.push({kind:"spawn",t:sp.t,last:sp.t,show:SPAWN_SHOW,who:nameOf(sp.id),what:"",where:"",area:""});
        if(!replayHidden.has("lives"))for(const l of lives)if(shown(l.id))all.push({kind:l.kind,t:l.t,last:l.t,show:LIFE_SHOW,who:nameOf(l.id)+(r[l.id]?.class?` · ${r[l.id].class[0].toUpperCase()+r[l.id].class.slice(1)}`:""),what:"",where:"",area:""});
        if(!replayHidden.has("hits"))for(const h of addHits)if(shown(h.target))all.push({kind:"hit",t:h.t,last:h.t,show:HIT_SHOW,who:nameOf(h.source),what:hitSkill(h),where:struckText(h.target),area:""});
        all.sort((a,b)=>a.t-b.t);events=[];
        for(const e of all){const key=[e.kind,e.who,e.what,e.where,e.area].join("|");let same=null;
          for(let i=events.length-1;i>=0&&e.t-events[i].t<=.5;i--)if(events[i].key===key){same=events[i];break;}
          if(same){same.n++;same.last=e.t;}else events.push({...e,key,n:1});}
        list.innerHTML=events.length?events.map((e,i)=>`<li class="cr-ev cr-ev-${e.kind}" data-ev="${i}"><button type="button" data-seek="${e.t}"><time>${e.t.toFixed(1)}s</time><span class="cr-ev-text"><span translate="no">${esc(e.who)}</span>${e.kind==="cast"?`: <strong translate="no">${esc(e.what)}</strong>`:e.kind==="hit"?` hit <span translate="no">${esc(e.where)}</span>${e.what?` <span class="muted">· <strong translate="no">${esc(e.what)}</strong></span>`:""}`:""}${e.n>1?` <span class="cr-ev-count">×${e.n}</span>`:""}${e.kind==="spawn"?` <span class="muted">appeared</span>`:e.kind==="death"?` <span class="cr-ev-life">died</span>`:e.kind==="revive"?` <span class="cr-ev-life">revived</span>`:""}${e.where&&e.kind!=="hit"?` <span class="muted">${esc(e.where)}</span>`:""}${e.area?` <span class="muted">· ${esc(e.area)}</span>`:""}</span></button></li>`).join("")
          :`<li class="cr-ev-none small muted">The key hides every cast and event.</li>`;
        eventAt=-2;list.scrollTop=0;};
      // each row before, in or after the replay's time; when another row is reached, the list scrolls it into view
      const markEvents=t=>{const list=box.querySelector("[data-events]");if(!list||!events.length)return;let reached=-1;
        events.forEach((e,i)=>{const state=e.t>t?"next":t-e.last<=e.show?"now":"past",row=list.children[i];if(e.t<=t)reached=i;
          if(row.dataset.state!==state){row.dataset.state=state;row.classList.toggle("is-now",state==="now");row.classList.toggle("is-next",state==="next");}});
        if(reached===eventAt)return;eventAt=reached;
        if(reached<0){list.scrollTop=0;return;}
        const row=list.children[reached],top=row.offsetTop,bottom=top+row.offsetHeight;
        if(top<list.scrollTop||bottom>list.scrollTop+list.clientHeight)list.scrollTop=Math.max(0,top-list.clientHeight/3);};
      const drawMarks=t=>{const marks=box.querySelector("[data-marks]");if(!marks)return;const svg=[];
        if(!replayHidden.has("casts"))for(const c of casts){if(c.t>t)break;const area=replayHidden.has("aoe")?null:aoeOf(c);if(t-c.t>Math.max(CAST_SHOW,area?areaLife(area):0)||!shown(c.source))continue;
          const gone=t-c.t>CAST_SHOW,age=Math.min(1,(t-c.t)/CAST_SHOW),here=place(tokens[c.source],t);if(!here)continue;const [x,y]=here,caster=nameOf(c.source),where=whereOf(c);
          const title=`${caster}: ${c.skill || c.skill_id}${where?` ${where}`:""} · ${c.t.toFixed(1)}s`;
          if(area)svg.push(aoeSVG(area,c,t,`${title} · measured ${measuredText(area)}`));
          if(!gone)svg.push(`<circle class="cr-castring" cx="${f2(x)}" cy="${f2(y)}" r="${f2(3.2+3*age)}" stroke-opacity="${f2(1-age)}"><title>${esc(title)}</title></circle>`);
          if(!gone&&c.facing!=null){const L=9,a0=rad(c.facing-30),a1=rad(c.facing+30);svg.push(`<polygon class="cr-face" points="${f2(x)},${f2(y)} ${f2(x+L*Math.cos(a0))},${f2(y-L*Math.sin(a0))} ${f2(x+L*Math.cos(a1))},${f2(y-L*Math.sin(a1))}" fill-opacity="${f2(.25*(1-age))}"/>`);}
          if(!gone&&c.pos){const [ax,ay]=at({x:c.pos[0],y:c.pos[1]});if(Math.hypot(ax-x,ay-y)>1.5)svg.push(`<line class="cr-aimline" x1="${f2(x)}" y1="${f2(y)}" x2="${f2(ax)}" y2="${f2(ay)}" stroke-opacity="${f2(1-age)}"/>`);
            svg.push(`<circle class="cr-aim" cx="${f2(ax)}" cy="${f2(ay)}" r="${f2(2+2.5*age)}" fill-opacity="${f2(.35*(1-age))}" stroke-opacity="${f2(1-age)}"><title>${esc(title)}</title></circle>`);}}
        if(!replayHidden.has("spawns"))for(const sp of spawns){if(sp.t>t)break;if(t-sp.t>SPAWN_SHOW||!shown(sp.id))continue;const age=(t-sp.t)/SPAWN_SHOW,[x,y]=at(sp.frame),name=nameOf(sp.id);
          svg.push(`<circle class="cr-spawn" cx="${f2(x)}" cy="${f2(y)}" r="${f2(2.5+6*age)}" stroke-opacity="${f2(1-age)}"><title>${esc(name)} appeared here at ${sp.t.toFixed(1)}s</title></circle>`);}
        if(!replayHidden.has("lives"))for(const l of lives){if(l.t>t)break;if(!shown(l.id))continue;
          if(l.kind==="death"){if(deadSince(l.id,t)!==l)continue;const at0=place(tokens[l.id],l.t)||place(tokens[l.id],t);if(!at0)continue;
            svg.push(`<text class="cr-death" x="${f2(at0[0])}" y="${f2(at0[1]+2.1)}" text-anchor="middle" font-size="6.2">✕<title>${esc(nameOf(l.id))} died here at ${l.t.toFixed(1)}s</title></text>`);}
          else if(t-l.t<=LIFE_SHOW){const here=place(tokens[l.id],t);if(!here)continue;const age=(t-l.t)/LIFE_SHOW;
            svg.push(`<circle class="cr-revive" cx="${f2(here[0])}" cy="${f2(here[1])}" r="${f2(2.4+4*age)}" stroke-opacity="${f2(1-age)}"><title>${esc(nameOf(l.id))} revived at ${l.t.toFixed(1)}s</title></circle>`);}}
        if(!replayHidden.has("hits"))for(const h of addHits){if(h.t>t)break;if(t-h.t>HIT_SHOW||!shown(h.target))continue;const here=place(tokens[h.target],h.t);if(!here)continue;const age=(t-h.t)/HIT_SHOW;
          svg.push(`<g class="cr-hit"><circle cx="${f2(here[0])}" cy="${f2(here[1])}" r="${f2(2+4*age)}" stroke-opacity="${f2(1-age)}"/><circle cx="${f2(here[0])}" cy="${f2(here[1])}" r="1.1" fill-opacity="${f2(1-age)}"/><title>${esc(nameOf(h.source))} hit ${esc(struckText(h.target))}${hitSkill(h)?` · ${esc(hitSkill(h))}`:""} · ${h.t.toFixed(1)}s</title></g>`);}
        marks.innerHTML=svg.join("");markEvents(t);};
      const pause=()=>{if(replayFrame)cancelAnimationFrame(replayFrame);replayFrame=null;box.querySelector("[data-play]").textContent="Play";};
      box.querySelector("[data-play]").onclick=()=>{if(replayFrame){pause();return;}let last=performance.now();box.querySelector("[data-play]").textContent="Pause";const tick=now=>{const t=Math.min(d.segment.duration,clock+Math.max(0,now-last)/1000*speed);last=now;draw(t);if(t>=d.segment.duration)pause();else replayFrame=requestAnimationFrame(tick);};replayFrame=requestAnimationFrame(tick);};
      // the playback speed (0.2.393): 1× plays the fight in real seconds; the choice is kept on this device
      let speed=replaySpeed();const speedPick=box.querySelector("[data-speed]");if(speedPick)speedPick.onchange=()=>{speed=Number(speedPick.value)||1;try{localStorage.setItem(SPEED_KEY,String(speed));}catch(e){/* this view only */}};
      box.querySelector("[data-rewind]").onclick=()=>{pause();draw(0);};scrub.oninput=()=>{pause();draw(+scrub.value);};bindMerge();
      const eventList=box.querySelector("[data-events]");if(eventList)eventList.onclick=e=>{const row=e.target.closest("[data-seek]");if(row){pause();draw(Math.min(d.segment.duration,+row.dataset.seek));}};listEvents();
      const toggles=[...box.querySelectorAll("[data-key-toggle]")],showAll=box.querySelector("[data-key-showall]");
      const keyChanged=()=>{showAll.hidden=toggles.every(c=>c.checked);drawRoom();listEvents();draw(clock);};
      for(const c of toggles)c.onchange=()=>{if(c.checked)replayHidden.delete(c.dataset.keyToggle);else replayHidden.add(c.dataset.keyToggle);keyChanged();};
      showAll.onclick=()=>{for(const c of toggles){c.checked=true;replayHidden.delete(c.dataset.keyToggle);}keyChanged();};showAll.hidden=toggles.every(c=>c.checked);
      box.querySelector("[data-plan]").onclick=()=>{const plan=planOf(d.segment.boss || d.segment.label,d.segment.duration,tokens,r,at,rooms?.[roomShape()],roomShape(),id=>!shown(id),
        world.length&&!replayHidden.has("casts")&&!replayHidden.has("aoe")?castAreas(d.segment,tokens,r,at,scale,shown):[]);if(options.importPlan){const status=box.querySelector("[data-plan-status]");try{const opened=options.importPlan(plan);if(opened&&opened.catch)opened.catch(e=>{status.textContent=e.message;});}catch(e){status.textContent=e.message;}return;}const blob=new Blob([JSON.stringify(plan)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="recorded-replay.a2plan.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};box.querySelector("[data-plan]").textContent=options.importPlan?"Open in Raid Planner":"Export Raid Planner file";draw(0);aoeRedraw=()=>{if(box.isConnected)draw(clock);};
    }
    // Swap the single-part view for a combined recording review (keeping the source part so
    // "Back to source part" and each part's own ranked data stay one click away).
    function applyCombined(next,first,last){
      // The fight in view stays in view: the combined recording names each part's encounters ``part<N>:<id>``.
      const current=doc.segments?.[state.segment],part=doc.meta?.archive?.part;
      const same=current?next.segments.findIndex(s=>s.id===`part${part}:${current.id}`||s.id===current.id):-1;
      sourceView={doc,options,state};doc=next;archiveFirst=first;archiveLast=last;
      rankRequest++;profileRequest++;ranks=null;previews.clear();comparisons=[];
      options={...options,rankings:undefined,lookupProfile:undefined,publish:undefined,saveMetadata:undefined,report:undefined,movement:undefined,combined:undefined};
      state={...state,segment:same>=0?same:0,run:'',actor:'',enemy:'',character:'',page:0,hidden:new Set()};
    }
    // Viewing one part of a multi-part recording, find its other parts (the server links them by archive id) and
    // offer the complete stitched recording with one button. From 0.2.263 to 0.2.366 the stitched recording replaced
    // the page on its own a few seconds after it opened: the fight the link named gave way to the first encounter of
    // part 1 (another fight, often another character), and the page lost its rankings, profile lookups and the other
    // recordings' movement. The fight in view now stays until the viewer asks (0.2.367). Best-effort: an older
    // server, a gap, too many parts or a private sibling out of view leave the single part exactly as before.
    async function autoCombine(){
      const a=doc.meta?.archive;
      if(disposed||sourceView||options.live||doc.meta?.reconstruction||!a||!options.reconstructArchive||!options.archiveParts)return;
      if(!(a.part>1||a.closed))return;                       // a lone, still-open current part has no earlier siblings
      const request=++archiveRequest;
      try{
        const parts=await options.archiveParts(0,100,a.id);
        if(disposed||request!==archiveRequest||!parts||!Array.isArray(parts.rows))return;
        const nums=parts.rows.map(r=>r.archive?.part??r.part).filter(n=>Number.isSafeInteger(n));
        const first=Math.min(...nums),last=Math.max(...nums);
        if(nums.length<2||last<=first||last-first>=32)return;  // nothing to combine, or too many parts to stitch
        archivePage=parts;archiveOffset=0;archiveFirst=first;archiveLast=last;archiveOffer=new Set(nums).size;
        if(root.isConnected)render();
      }catch(e){/* the parts are unknown — leave the single-part view in place */}
    }
    async function requestRanks() {if(!options.rankings)return;const request=++rankRequest,segment=state.segment;try{const response=await options.rankings(segment,doc);if(request!==rankRequest)return;ranks=response;}catch(e){ranks={error:e.message};}if(root.isConnected)render();
      // another party member's public upload of this fight (``shared_uploads``): its movement joins the replay unasked
      if(Array.isArray(ranks?.shared_uploads)&&ranks.shared_uploads.length&&segment===state.segment)mergeOthers(segment,true);}
    // One fight's movement merged by the log server from the other public recordings of it (log server 0.2.144): asked
    // for by the replay's button, or on its own once the rankings name another upload of the fight. Asked on its own,
    // it is asked once; the button asks again after a failure.
    // The log server's combination of this fight with the other public recordings of it (log server 0.2.149). It shares
    // this recording's merged movement (same log, same encounters), and leaves when another encounter is chosen.
    async function viewCombined(index) {
      if(!options.combined || fight.loading)return;
      fight={...ownFight(),segment:index,loading:true};render();
      try{
        const next=await options.combined(index);
        if(disposed || state.segment!==index)return;
        if(!next?.meta?.combined || !Array.isArray(next.segments) || !next.segments[index])throw Error("The log server sent no combined fight.");
        const moves=mergedFor();fight={...ownFight(),segment:index,own:doc};doc=next;mergedMoves.set(doc,moves);
      }catch(e){if(state.segment===index)fight={...ownFight(),segment:index,error:e.message || String(e)};}
      finally{if(fight.loading)fight=ownFight();}
      if(!disposed && root.isConnected)render();
    }
    async function mergeOthers(index,unasked=false) {
      const moves=mergedFor(),prior=moves.get(index);
      if(!options.movement||(unasked?prior:(prior?.loading||Array.isArray(prior?.movement))))return;
      moves.set(index,{loading:true});render();
      try{const out=await options.movement(index);moves.set(index,Array.isArray(out?.movement)?out:{error:"The log server sent no movement."});}
      catch(e){moves.set(index,{error:e.message || String(e)});}
      if(!disposed&&root.isConnected)render();
    }
    const api={update(next){fight=ownFight();doc=next;state.segment=Math.min(state.segment,doc.segments.length-1);const changed=selectLatest();render();if(changed)requestRanks();},state,dispose(){disposed=true;archiveRequest++;rankRequest++;profileRequest++;if(replayFrame)cancelAnimationFrame(replayFrame);}};
    selectLatest();render();requestRanks();autoCombine();return api;
  }
  window.A2CombatReview={mount,color,chosenColors,settings,palettes:PALETTES,movementFights,movementPlan};
})();
