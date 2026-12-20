// Adaptacja logiki mapper/map.lua Arkadii do danych TinTin++.
// Wspolrzedne rysunku sluza TYLKO do wyboru skrotu dla znanego wyjscia.
import fs from 'node:fs';
import path from 'node:path';

const long = 'north northeast east southeast south southwest west northwest up down'.split(' ');
const short = 'n ne e se s sw w nw u d'.split(' ');
const pl = 'polnoc polnocny-wschod wschod poludniowy-wschod poludnie poludniowy-zachod zachod polnocny-zachod gora dol'.split(' ');
const norm = Object.fromEntries(short.flatMap((s,i) => [[s,s],[long[i],s],[pl[i],s]]));
Object.assign(norm,{gore:'u', 'górę':'u', 'góra':'u', 'dół':'d', 'północ':'n', 'południe':'s',
 'wschód':'e','zachód':'w','północny-wschód':'ne','północny-zachód':'nw',
 'południowy-wschód':'se','południowy-zachód':'sw'});
const safe = s => /^[a-zA-Z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ -]+$/u.test(s);
function compass(a,b) {
  if(!b || a.area !== b.area) return null;
  const x = Math.sign(b.x-a.x), y = Math.sign(b.y-a.y), z = Math.sign(b.z-a.z);
  if(z) return !x && !y ? (z>0?'u':'d') : null;
  return (y>0?'n':y<0?'s':'')+(x>0?'e':x<0?'w':'') || null;
}
export function buildMovement(map, output) {
  const rows=['#NOP Indeks ruchu Arkadii. Generowany z map_master3.dat.;',
    '#VARIABLE {ark_moves} {}', '#VARIABLE {ark_block} {}',
    '#VARIABLE {ark_directions} {'+Object.entries(norm).map(([k,v])=>'{'+k+'}{'+v+'}').join('')+'}',
    '#VARIABLE {ark_bits} {'+short.map((k,i)=>'{'+k+'}{'+(1<<i)+'}').join('')+'}'];
  const names=new Set(Object.keys(norm)), stats={bindRooms:0,bindings:0,guarded:0,unresolved:0,spatial:0,unhandledScripts:0};
  for(const [id,r] of Object.entries(map.rooms)) {
    const normal={},special=r.mSpecialExits??{},moves=new Map(), reserved=new Set();
    for(let i=0;i<short.length;i++) if(r[long[i]]>0) normal[short[i]]=r[long[i]];
    const locked=new Set(r.mSpecialExitLocks??[]);
    const put=(key,to,cmds,kind)=>{
      if(!safe(key)||!cmds.length||!cmds.every(safe)||!Number.isInteger(to)||to<=0||!map.rooms[to]) return;
      moves.set(key,{to,cmds,kind});
    };
    const block=key=>{if(safe(key))reserved.add(key);};
    for(const [k,to] of Object.entries(special)) {
      if(!safe(k)){stats.unhandledScripts++;continue;}
      if(locked.has(k)){block(k);continue;}
      const d=norm[k];
      put(k,to,[d||k],'spec');
      if(d&&!normal[d])put(d,to,[d],'spec');
      if(!d)names.add(k);
    }
    const binds=r.userData?.dir_bind;
    if(binds){
      stats.bindRooms++;
      for(const rule of binds.split('&')){
        const [raw,body] = rule.split('='), d=norm[raw];
        if(!d || !body)continue;
        stats.bindings++;
        const seq=body.split('#').map(s=>s.trim()).filter(Boolean);
        if(seq.some(s=>s.startsWith('echo')||!safe(s)||locked.has(s))){
          block(d);stats.guarded++;continue;
        }
        const targets=seq.map(k=>normal[norm[k]]||special[k]||special[long[short.indexOf(norm[k])]]).filter(Boolean);
        const to=targets.at(-1) || normal[d] || special[raw];
        if(!to || new Set(targets).size>1){stats.unresolved++;continue;}
        put(d,to,seq,'bind');
        for(const k of seq)if(special[k]===to&&!locked.has(k))put(k,to,seq,'bind');
        if(special[raw]===to&&!locked.has(raw))put(raw,to,seq,'bind');
        // Nie zmieniaj celu zwyklego wyjscia, gdy dir_bind prowadzi gdzie indziej.
        if(normal[d] && normal[d]!==to)rows.push('#VARIABLE {ark_skip['+id+']['+d+']} {1}');
      }
    }
    const byDir=new Map();
    const candidates=[...Object.entries(special),...Object.entries(normal).filter(([k])=>k==='u'||k==='d')];
    for(const [key,to] of candidates){
      if(!safe(key)||locked.has(key))continue;
      const dir=compass(r,map.rooms[to]);
      if(!dir||normal[dir]||moves.has(dir)||reserved.has(dir)||reserved.has(key))continue;
      const opts=byDir.get(dir)||[];
      opts.push([key,to]);byDir.set(dir,opts);
    }
    for(const [dir,opts] of byDir){
      if(opts.length!==1)continue;
      const [k,to]=opts[0], e=moves.get(k);
      if(e && e.to!==to)continue;
      put(dir,to,e?.cmds||[norm[k]||k],'geo');stats.spatial++;
    }
    for(const key of reserved){
      moves.delete(key);
      rows.push('#VARIABLE {ark_block['+id+']['+key+']} {1}');
    }
    for(const [k,entry] of moves){
      const seq=entry.cmds.map((c,i)=>'{'+(i+1)+'}{'+c+'}').join('');
      rows.push('#VARIABLE {ark_moves['+id+']['+k+']} {{to}{'+entry.to+'}{kind}{'+entry.kind+'}{seq}{'+seq+'}}');
    }
  }
  // Dokladne dopasowanie, bez przechwytywania innych komend ani danych logowania.
  const sorted=[...names].sort((a,b)=>b.length-a.length);
  for(let i=0;i<sorted.length;i+=40)
    rows.push('#ALIAS {^{(?i:'+sorted.slice(i,i+40).join('|')+')}$} {ark_manual {%0}} {9}');
  rows.push('#VARIABLE {ark_movement_ready} {1}','');
  fs.writeFileSync(path.join(output,'arkadia-ruch.tin'),rows.join('\n'));
  return stats;
}
