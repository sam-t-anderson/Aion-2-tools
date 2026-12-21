/* Community schedule forecasts; observed defeats never establish spawn state. */
(function(){
  'use strict';
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const dayNames=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  const build=x=>String(x||'Unknown game version').replace(/version:product:([0-9.]+)/g,(_,v)=>'Product version '+v.split('.').slice(0,4).join('.')).replace(/build:steam:[0-9]{1,12}:([0-9]{1,20})/g,'Legacy build $1 · Steam').replace(/build:purple:A2_[A-Z0-9_]{1,80}_PURPLE:([0-9]{1,20})/g,'Legacy build $1 · PURPLE');
  // The date with the time of day, in the computer's clock: 2026-10-23 15:04:05.
  const whenAt = (x) => { if (x == null || x === "") return "—"; const d = new Date(x); if (!Number.isFinite(d.getTime())) return "—"; const p = (n) => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`; };
  const local=t=>whenAt(t);
  // The same stamp in another time zone (the event's own), for the zone column beside the local one.
  const localIn=(t,zone)=>{try{const v={};for(const part of new Intl.DateTimeFormat('en-GB',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date(t)))v[part.type]=part.value;return `${v.year}-${v.month}-${v.day} ${v.hour}:${v.minute}:${v.second}`;}catch(_){return local(t);}};
  // A server by its world name (2102 -> Zikel) from the bundled list, else the given fallback.
  const worldFor=(id,fallback)=>window.A2Servers?A2Servers.label(id,fallback):fallback;
  // The DST-aware occurrence calc and countdown live in the shared event-schedule
  // engine (also used by the overlay), loaded before this script.
  const {occurrences,countdown}=window.A2EventSchedule;
  function mount(root,io={}){
    let catalog=null,fieldCatalog=null,region='',group='',prepared=[],timer=null,disposed=false,serial=0,bossSerial=0,bossData=null,preparedDay='',killSerial=0,killData=null,killServer='',killFaction='mine',identified=null,identitySerial=0;
    const dur=m=>m==null?'':m>=60?(m%60?Math.floor(m/60)+'h '+(m%60)+'m':Math.floor(m/60)+'h'):m+'m';
    let fieldQuery='';
    try{const pref=JSON.parse(localStorage.getItem('a2-event-region')||'{}');region=pref.region||'';group=pref.group||'';killServer=String(pref.killServer||'');killFaction=['mine','elyos','asmodian','all'].includes(pref.killFaction)?pref.killFaction:'mine';}catch(_){}
    const $=s=>root.querySelector(s);
    function save(){
      try{localStorage.setItem('a2-event-region',JSON.stringify({region,group,killServer,killFaction}));}catch(_){}
      // Mirror the chosen region to the app server so the separate overlay window — which
      // does not share this page's localStorage — can read it from /api/ui. Best-effort:
      // the public static site has no such endpoint, so any failure is swallowed.
      try{fetch('/api/ui',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({event_region:region,event_group:group})}).catch(()=>{});}catch(_){}
    }
    // "Group 2 · 22:30": a Korean matching group with the time the schedule gives it (0.2.555).
    function groupLabel(n){const times=Object.values(catalog.overrides?.kr||{}).find(o=>o.group_times)?.group_times;return times?.[n-1]?`Group ${n} · ${times[n-1]}`:`Group ${n}`;}
    function render(){
      if(disposed||!root.isConnected)return;
      bossSerial++;bossData=null;killSerial++;killData=null;
      root.innerHTML=`<section class="note"><h2>Regional event timers</h2><p>${esc(catalog.note)}</p><div class="row" style="gap:8px"><label>Game region <select data-region><option value="">Choose a region</option>${catalog.regions.map(r=>`<option value="${esc(r.id)}" ${r.id===region?'selected':''}>${esc(r.name)}</option>`).join('')}</select></label><label data-group-label ${region==='kr'?'':'hidden'}>Korean matching group <select data-group><option value="">Unknown — hide group-specific forecasts</option>${[1,2,3].map(n=>`<option value="${n}" ${group===String(n)?'selected':''}>${esc(groupLabel(n))}</option>`).join('')}</select></label></div><p class="small muted">${esc(catalog.source_name)} · source updated ${esc(catalog.source_updated_at)} · checked ${esc(catalog.checked_at)} · review after ${esc(catalog.review_after)}. <a href="https://shugo.gg/timers" target="_blank" rel="noopener noreferrer">Schedule source ↗</a> · <a href="https://aion2codex.wiki/tools/rift-timer" target="_blank" rel="noopener noreferrer">Conflicting rift report ↗</a></p><p data-clock class="small muted"></p><div data-schedule></div></section><section class="note" data-field><h2>Field boss respawn reference</h2><p class="small muted">Loading community respawn reference…</p></section><section class="note"><h2>Field boss kills by server</h2><p class="small muted">Kills the live meter observed: found in public Live Meter recordings, or sent by the opt-in auto-report once two installs agree, and placed on the home server of the recorded characters who fought the boss. A kill appears when a recording is uploaded, not when the boss dies. A visitor from another server reports its own server, so trust a kill more when several uploaders recorded it. The expected return is the community respawn reference after the kill (unverified), or a length measured from repeated kills when the reference has none. The Discord bot's manually entered timers never appear here.</p><div class="row" style="gap:8px"><label>Game server <select data-kill-server><option value="">Load kills to choose a server</option></select></label><label>Faction <select data-kill-faction><option value="mine" ${killFaction==='mine'?'selected':''}>Mine (from the live meter)</option><option value="elyos" ${killFaction==='elyos'?'selected':''}>Elyos zones + Abyss</option><option value="asmodian" ${killFaction==='asmodian'?'selected':''}>Asmodian zones + Abyss</option><option value="all" ${killFaction==='all'?'selected':''}>Every zone</option></select></label><button class="btn small" data-kill-refresh>Load / refresh kills</button></div><p data-kill-identity class="small muted"></p><p data-kill-status role="status">Load to retrieve recent kills from the community server.</p><div data-kill-rows></div></section><section class="note"><h2>Recorded boss defeats</h2><p class="small muted">Submitted observations are separate from schedule forecasts. Region is recorded log metadata; it does not establish physical server or channel. Availability and respawn time remain unknown.</p><div class="row" style="gap:8px"><label>Recorded region <input data-boss-region placeholder="All regions" maxlength="32"></label><label>Search displayed bosses <input data-boss-search placeholder="Boss name or NPC ID"></label><button class="btn small" data-boss-refresh>Load / refresh observations</button></div><p data-boss-status role="status">Load to retrieve public observations from the community server.</p><div data-boss-rows></div><p><a href="${io.logsURL||'#/combat'}">Browse combat logs →</a></p></section>`;
      $('[data-region]').onchange=e=>{region=e.target.value;save();render();};
      $('[data-group]').onchange=e=>{group=e.target.value;save();prepare();};
      $('[data-boss-refresh]').onclick=loadBosses;
      $('[data-boss-search]').oninput=renderBosses;
      $('[data-kill-refresh]').onclick=loadKills;
      $('[data-kill-server]').onchange=e=>{killServer=e.target.value;save();renderKills();};
      $('[data-kill-faction]').onchange=e=>{killFaction=e.target.value;save();renderKills();};
      renderIdentity();
      prepare();renderFieldBosses();
    }
    function renderFieldBosses(){
      const host=$('[data-field]');
      if(!host||disposed||!root.isConnected||!fieldCatalog)return;
      const fc=fieldCatalog;
      host.innerHTML=`<h2>Field boss respawn reference</h2><p class="small muted">${esc(fc.note)}</p><div class="row" style="gap:8px"><label>Search bosses <input data-field-search placeholder="Boss name or zone" value="${esc(fieldQuery)}"></label></div><div data-field-rows></div><p class="small muted">${(fc.sources||[]).map(s=>`<a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)} ↗</a>`).join(' · ')}${fc.sources&&fc.sources.length?' · ':''}checked ${esc(fc.checked_at)} · review after ${esc(fc.review_after)}.</p>`;
      const input=host.querySelector('[data-field-search]');
      if(input)input.oninput=()=>{fieldQuery=input.value;renderFieldRows();};
      renderFieldRows();
    }
    function renderFieldRows(){
      const box=$('[data-field-rows]');
      if(!box||disposed||!root.isConnected||!fieldCatalog)return;
      const fc=fieldCatalog,q=fieldQuery.trim().toLocaleLowerCase();
      const groups=[['elyos','Verteron · Elyos'],['asmodian','Altgard · Asmodian'],['abyss','Abyss · Chaotic Lower Reshanta']];
      const match=b=>!q||(b.name+' '+b.zone).toLocaleLowerCase().includes(q);
      const rows=f=>fc.bosses.filter(b=>b.faction===f&&match(b));
      const body=groups.filter(([f])=>rows(f).length).map(([f,label])=>`<details ${(f==='abyss'||q)?'open':''} style="margin:6px 0"><summary>${esc(label)} · ${rows(f).length} boss${rows(f).length===1?'':'es'}</summary><ul class="boss-list">${rows(f).map(b=>`<li><strong>${esc(b.name)}</strong> · <span class="small muted">${esc(b.zone)} · Lv ${esc(b.level)}</span><br><span class="small">${b.respawn_minutes!=null?'Respawn ~'+esc(dur(b.respawn_minutes))+' after kill':esc(b.schedule||'Schedule unknown')}${b.checked_in_game?' · <span class="small muted">checked in game</span>':''}</span></li>`).join('')}</ul></details>`).join('');
      box.innerHTML=body||'<p class="small muted">No field boss matches your search.</p>';
    }
    function prepare(){
      const r=catalog.regions.find(r=>r.id===region),now=Date.now(),cache=new Map();
      preparedDay=new Date(now).toISOString().slice(0,10);
      if(!r){prepared=[];$('[data-schedule]').textContent='Select the region you play. Your device time zone is not used to guess the game region.';tick();return;}
      prepared=catalog.events.filter(raw=>!catalog.overrides[region]?.[raw.id]?.removed&&(!raw.regions||raw.regions.includes(region))).map(raw=>{
        const event={...raw,...(catalog.overrides[region]?.[raw.id]||{})};
        const unavailable=!!event.group_times&&!['1','2','3'].includes(group);
        if(event.group_times&&!unavailable){const [h,m]=event.group_times[Number(group)-1].split(':').map(Number);event.hours=[h];event.minute=m;}
        const zone=event.timezone||r.timezone;
        return {event,zone,unavailable,times:unavailable?[]:occurrences(event,zone,now,cache)};
      });
      $('[data-schedule]').innerHTML=`<div class="news-cards">${prepared.map(({event:e,zone,unavailable},i)=>`<article class="news-card"><h3>${esc(e.name)}</h3><p class="small muted">${e.days?e.days.map(d=>dayNames[d]).join(', '):'Daily'} · ${unavailable?'group time unavailable':e.hours.length===24?'hourly at :'+String(e.minute).padStart(2,'0'):e.hours.map(h=>String(h).padStart(2,'0')+':'+String(e.minute).padStart(2,'0')).join(', ')} · ${esc(zone)}${e.group_times?' · matching group '+esc(group||'unknown'):''}</p><p>${e.disputed?'Conflicting community reports — confirm the rift anchor in game.':e.official?'Official schedule — not live status.':'Community forecast — not live status.'}</p><p data-status="${i}"></p><strong data-countdown="${i}"></strong><p data-next="${i}"></p><p data-upcoming="${i}" class="small muted"></p>${unavailable?'<p>Select your Korean matching group to calculate this forecast.</p>':''}</article>`).join('')}</div>`;
      tick();
    }
    function tick(){
      if(disposed||!root.isConnected){dispose();return;}
      const now=Date.now();
      if(new Date(now).toISOString().slice(0,10)!==preparedDay){prepare();return;}
      $('[data-clock]').textContent=`Device time: ${local(now)} · local zone ${Intl.DateTimeFormat().resolvedOptions().timeZone}. ${new Date(catalog.review_after+'T00:00:00Z').getTime()<=now?'Schedule review is overdue; forecasts may be stale.':''}`;
      tickKills(now);
      prepared.forEach(({event:e,zone,unavailable,times},i)=>{
        if(unavailable)return;
        const active=times.filter(t=>t<=now&&now<t+e.duration_minutes*60000).at(-1);
        const next=times.find(t=>t>now);
        const entryEnd=active===undefined?null:active+(e.entry_minutes||0)*60000;
        const status=active!==undefined?(e.entry_minutes?(now<entryEnd?'Forecast: entry window':'Forecast: event window; entry closed'):'Forecast: scheduled window'):'Next scheduled start';
        const end=active!==undefined?(e.entry_minutes&&now<entryEnd?entryEnd:active+e.duration_minutes*60000):next;
        $(`[data-status="${i}"]`).textContent=status;
        $(`[data-countdown="${i}"]`).textContent=end===undefined?'No upcoming start in the calculated horizon':countdown(end-now);
        $(`[data-next="${i}"]`).textContent=next===undefined?'':`Next: ${local(next)} local · ${localIn(next,zone)} (${zone})`;
        $(`[data-upcoming="${i}"]`).textContent='Upcoming local starts: '+times.filter(t=>t>now).slice(0,3).map(local).join(' · ');
      });
    }
    const sourceLink=(id,segment)=>/^[A-Za-z0-9]{6,16}$/.test(id||'')?`<a href="${esc(io.logURL?io.logURL(id,segment):'#/combat-log/shared/'+id+'?mode=pve')}">Source log${Number.isInteger(segment)?' · encounter '+(segment+1):''}</a>`:'Source unavailable';
    function renderBosses(){
      if(!bossData||disposed||!root.isConnected)return;
      const term=$('[data-boss-search]').value.trim().toLocaleLowerCase();
      const rows=(bossData.groups||[]).filter(x=>(x.boss+' '+x.npc_id).toLocaleLowerCase().includes(term)).slice(0,25);
      $('[data-boss-status]').textContent=`${rows.length} displayed groups (up to 25). Snapshot ${local(bossData.generated_at*1000)}. ${bossData.truncated?'Server results capped. ':''}Search filters the returned snapshot.`;
      $('[data-boss-rows]').innerHTML=rows.map(x=>`<details style="margin:4px 0"><summary>${esc(x.boss)} · ${esc(x.region||'Unknown region')} · ${x.last_defeat_at==null?'Time unavailable':esc(local(x.last_defeat_at*1000))}</summary><p>${Number(x.observed_defeats)||0} observations · ${esc(build(x.game_patch))} · NPC ${esc(x.npc_id)} · map ${esc(x.map_id||'unknown')} / instance ${esc(x.instance_id||'unknown')}. ${sourceLink(x.last_log_id,x.last_segment)}</p><p class="small muted">Availability / respawn: unknown. Physical server / channel: unknown. Different perspectives may repeat one defeat.</p>${x.recent_defeats?`<h4>Recent retained observations</h4><ul>${x.recent_defeats.map(h=>`<li>${h.defeated_at==null?'Time unavailable':esc(local(h.defeated_at*1000))} · ${Number(h.engaged_roster_members)||0} engaged · ${esc(h.evidence||'Evidence unavailable')}${h.timing_basis&&h.timing_basis!=='recorded_clock'?' · '+esc(h.timing_basis):''} · ${sourceLink(h.log_id,h.segment)}</li>`).join('')}</ul><p class="small muted">${Number(x.omitted_history)||0} earlier observations omitted.</p>`:'<p>Update the community server for recent observation history.</p>'}</details>`).join('')||'<p>No recorded defeats match this view.</p>';
      $('[data-boss-rows]').insertAdjacentHTML('beforeend',`<p class="small muted">${esc(bossData.note)}</p>`);
    }
    async function loadBosses(){
      const n=++bossSerial,q=new URLSearchParams(),r=$('[data-boss-region]').value.trim();
      if(r)q.set('region',r);
      $('[data-boss-refresh]').disabled=true;$('[data-boss-status]').textContent='Loading recorded defeats…';
      try{if(!io.api)throw Error('Community server is unavailable.');const data=await io.api('/api/v1/boss-status?'+q);if(n!==bossSerial||disposed||!root.isConnected)return;bossData=data;renderBosses();}
      catch(e){if(n===bossSerial&&!disposed&&root.isConnected){bossData=null;$('[data-boss-rows]').replaceChildren();$('[data-boss-status]').textContent='Could not load observations: '+e.message;}}
      finally{if(n===bossSerial&&!disposed&&root.isConnected)$('[data-boss-refresh]').disabled=false;}
    }
    const serverLabel=k=>(k.server_name||worldFor(k.server,'Server '+k.server))+(k.region?' · '+String(k.region).toUpperCase():'');
    // The bundled reference says which faction's zone a field boss stands in ("abyss": both). A name
    // listed in both Verteron and Altgard is told apart by the map the kill was recorded on.
    const ZONE_MAPS={asmodian:m=>m===1100||m===1110||m===1111||(m>=110001&&m<112000),elyos:m=>m===1000||m===1010||m===1011||(m>=100001&&m<102000)};
    const ZONE_NAMES={asmodian:'Altgard',elyos:'Verteron'};
    const mapFaction=m=>{for(const [f,test] of Object.entries(ZONE_MAPS))if(test(Number(m)))return f;return null;};
    const nameKey=n=>String(n||'').toLocaleLowerCase().replace(/[^\p{L}\p{N} ]/gu,'').trim();   // "Argo, the Spirit King" = "Argo the Spirit King"
    // Where the kill was recorded decides whose timer it is; the reference adds the zone and respawn
    // when its row is for that zone (a name listed in both Verteron and Altgard has one row each).
    function bossEntry(k){
      const mf=mapFaction(k.map_id);
      const rows=fieldCatalog?fieldCatalog.bosses.filter(b=>nameKey(b.name)===nameKey(k.boss)):[];
      let row=rows.length<=1?rows[0]||null:(mf&&rows.find(b=>b.faction===mf))||{...rows[0],faction:'abyss',zone:rows.map(b=>b.zone).join(' / '),respawn_minutes:null};
      if(row&&mf&&row.faction!==mf)row=null;   // another zone's copy, or an Abyss namesake: the map wins
      const faction=mf||(row&&row.faction)||null;
      return {faction,zone:(row&&row.zone)||(mf?ZONE_NAMES[mf]:''),respawn_minutes:row&&row.respawn_minutes!=null?row.respawn_minutes:null};
    }
    const wantedFaction=()=>killFaction==='mine'?(identified&&identified.faction)||'':killFaction==='all'?'':killFaction;
    function renderIdentity(){
      const el=$('[data-kill-identity]');
      if(!el)return;
      if(identified&&identified.server){
        const who=identified.character?`${identified.character} on `:'';
        el.textContent=`Identified from your live meter: ${who}${identified.server_name||worldFor(identified.server,'server '+identified.server)}${identified.faction?' · '+identified.faction.charAt(0).toUpperCase()+identified.faction.slice(1):' · faction not resolved yet'}. Kills come from Live Meter recordings and corroborated auto-reports only; the Discord bot's manual timers are never used.`;
      }else el.textContent=killFaction==='mine'?'Start the live meter so your server and faction are identified, or choose a faction and server here.':'';
    }
    async function loadIdentity(){
      if(!io.identity)return;
      const n=++identitySerial;
      try{const doc=await io.identity();if(n!==identitySerial||disposed||!root.isConnected||!doc||!doc.server)return;
        identified=doc;
        if(!killServer){killServer=String(doc.server);save();}
        renderIdentity();
        if(!killData)loadKills();else renderKills();
      }catch(_){}
    }
    function tickKills(now){
      root.querySelectorAll('[data-kill-back]').forEach(el=>{
        const at=Number(el.dataset.killBack)*1000;
        el.textContent=at>now?'Expected back within '+countdown(at-now)+' ('+local(at)+')':'Expected back since '+local(at);
      });
    }
    function renderKills(){
      if(!killData||disposed||!root.isConnected)return;
      const kills=(killData.kills||[]).filter(k=>k&&k.server!=null&&Number.isFinite(k.killed_at)),servers=new Map();
      kills.forEach(k=>{if(!servers.has(String(k.server)))servers.set(String(k.server),serverLabel(k));});
      if(killServer&&!servers.has(killServer))servers.set(killServer,'Server '+killServer+' · no recent kills');
      $('[data-kill-server]').innerHTML='<option value="">Choose a server</option>'+[...servers].sort((a,b)=>a[1].localeCompare(b[1])).map(([id,name])=>`<option value="${esc(id)}" ${id===killServer?'selected':''}>${esc(name)}</option>`).join('');
      const faction=wantedFaction();
      const rows=kills.filter(k=>String(k.server)===killServer).filter(k=>{if(!faction)return true;const f=bossEntry(k).faction;return f===faction||f==='abyss';});
      $('[data-kill-status]').textContent=killServer?`${rows.length} bosses with a recorded kill in the last ${Math.round(killData.window_seconds/3600)} hours. Snapshot ${local(killData.generated_at*1000)}.`:`${servers.size} servers have recorded kills. Choose yours.`;
      $('[data-kill-rows]').innerHTML=rows.map(k=>{const e=bossEntry(k);const ref=e.respawn_minutes;const back=ref!=null?k.killed_at+ref*60:(Number.isFinite(k.respawn_at)?k.respawn_at:null);return `<details style="margin:4px 0"><summary>${esc(k.boss)}${e&&e.zone?' · <span class="small muted">'+esc(e.zone)+'</span>':''} · killed ${esc(local(k.killed_at*1000))} · ${Number(k.reports)===1?'1 uploader':esc(Number(k.reports))+' uploaders'}</summary><p>${back!=null?`<span data-kill-back="${esc(back)}"></span> · ${ref!=null?'community respawn reference '+esc(dur(ref))+' (unverified)':'respawn about '+esc(countdown(k.respawn_seconds*1000))+', measured from '+esc(Number(k.respawn_samples))+' gaps between kills'}`:'Respawn length unknown: no community reference, and it needs repeated kills of this boss in uploaded logs.'}</p><p class="small muted">${k.previous_killed_at==null?'':'Previous kill '+esc(local(k.previous_killed_at*1000))+' · '}${(k.logs||[]).slice(0,3).map(id=>sourceLink(id)).join(' · ')}</p></details>`;}).join('')+(killServer&&!rows.length?'<p class="small muted">No kills recorded for this server'+(faction?' in '+esc(faction)+' zones or the Abyss':'')+' yet. They come from public Live Meter logs uploaded by players there.</p>':'');
      tickKills(Date.now());
    }
    async function loadKills(){
      const n=++killSerial;
      $('[data-kill-refresh]').disabled=true;$('[data-kill-status]').textContent='Loading recent kills…';
      try{if(!io.api)throw Error('Community server is unavailable.');const data=await io.api('/api/v1/boss-kills?window=172800');if(n!==killSerial||disposed||!root.isConnected)return;if(!data||!Array.isArray(data.kills))throw Error('The community server does not offer kills yet.');killData=data;renderKills();}
      catch(e){if(n===killSerial&&!disposed&&root.isConnected){killData=null;$('[data-kill-rows]').replaceChildren();$('[data-kill-status]').textContent='Could not load kills: '+e.message;}}
      finally{if(n===killSerial&&!disposed&&root.isConnected)$('[data-kill-refresh]').disabled=false;}
    }
    function dispose(){disposed=true;serial++;bossSerial++;killSerial++;if(timer)clearInterval(timer);}
    async function load(){
      const n=++serial;root.textContent='Loading event schedules…';
      try{const response=await fetch(io.catalogURL||'/static/event-schedules.json');if(!response.ok)throw Error('Schedule file unavailable');const data=await response.json();if(n!==serial||disposed||!root.isConnected)return;if(data.version!==1)throw Error('Unsupported schedule format');catalog=data;render();timer=setInterval(tick,1000);loadFieldBosses();loadIdentity();}
      catch(e){if(n===serial&&!disposed&&root.isConnected)root.textContent='Could not load schedules: '+e.message;}
    }
    async function loadFieldBosses(){
      const n=serial;
      try{
        const url=io.fieldBossURL||(io.catalogURL?io.catalogURL.replace(/event-schedules\.json(\?.*)?$/,'field-bosses.json'):'/static/field-bosses.json');
        const r=await fetch(url);if(!r.ok)return;const d=await r.json();
        if(n!==serial||disposed||!root.isConnected||!d||d.version!==1||!Array.isArray(d.bosses))return;
        fieldCatalog=d;renderFieldBosses();if(killData)renderKills();
      }catch(_){/* the respawn reference is optional; leave the placeholder */}
    }
    load();return {dispose};
  }
  window.A2Timers={mount};
})();
