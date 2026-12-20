#!/usr/bin/env node
// Arkadia Mudlet map -> TinTin++ native map + GMCP hash index.
// Uses Delwing's MIT-licensed decoder (mudlet-map-binary-reader 2.0.0).
import fs from 'node:fs';
import {buildMovement} from './movement.mjs';
import path from 'node:path';
import crypto from 'node:crypto';
import { MudletMapReader } from 'mudlet-map-binary-reader';

const input = process.argv[2] ?? 'map_master3.dat';
const output = process.argv[3] ?? '.';
fs.mkdirSync(output, { recursive: true });
const bytes = fs.readFileSync(input);
const map = MudletMapReader.readBuffer(bytes);
const rooms = Object.entries(map.rooms).sort(([a],[b]) => Number(a)-Number(b));

// Mudlet direction numbers, TinTin++ direction bitmask, and Arkadia commands.
const dirs = [
  ['north','n',1,1], ['northeast','ne',2,3], ['northwest','nw',3,9],
  ['east','e',4,2], ['west','w',5,8], ['south','s',6,4],
  ['southeast','se',7,6], ['southwest','sw',8,12], ['up','u',9,16],
  ['down','d',10,32], ['in','in',11,0], ['out','out',12,0],
];
const dirByName = new Map(dirs.map(d => [d[0],d]));
const trim = value => String(value ?? '').replace(/[\x00-\x1f\x7f]/g, ' ').replace(/[{}]/g, c => c === '{' ? '(' : ')');
const brace = value => '{' + trim(value) + '}';
const raw = value => '{' + value + '}';
const weight = value => Number.isFinite(Number(value)) && Number(value) > 0 ? Number(value).toFixed(3) : '1.000';
function color(env) {
  const c = map.mCustomEnvColors[env] ?? map.mCustomEnvColors[map.envColors[env]];
  if (!c || !c.alpha) return '';
  // Same RGB as Mudlet, as foreground ANSI truecolor rather than room fill.
  return '\x1b[38;2;' + [c.r,c.g,c.b].map(n => Math.max(0,Math.min(255,Math.round(n)))).join(';') + 'm';
}
let maxVnum=0, regular=0, special=0, colored=0, withInternal=0, lockedRooms=0, lockedExits=0, omitted=0;
let shortSymbols=0;
for(const [id] of rooms) {
  if(!Number.isSafeInteger(+id)||+id<1) throw Error('Invalid room ID: '+id);
  maxVnum=Math.max(maxVnum,+id);
}
const lines = ['C '+Math.max(maxVnum+1, 50000), '', 'V 20231', '', 'F 73', 'G 0', 'I 0',''];
// flags: STATIC | ASCIIGRAPHICS | NOFOLLOW (no automatic room creation/follow).
const roomIds = new Set(rooms.map(([id]) => +id));
for(const [id,r] of rooms) {
  const area=map.areaNames[r.area] ?? 'Area '+r.area;
  const internal=r.userData?.internal_id ?? '';
  const c=color(r.environment);
  if(c) colored++;
  if(internal) withInternal++;
  // Room and exit locks map to TinTin++ AVOID flags.
  if(r.isLocked) lockedRooms++;
  const flags=r.isLocked?1:0;
  let symbol=trim(r.symbol || ' ');
  if([...symbol].length>2) {symbol=[...symbol].slice(0,2).join('');shortSymbols++;}
  // Store original coordinates as metadata; do not treat manually drawn positions as GMCP hashes.
  const data = [
    'mudlet_x='+r.x, 'mudlet_y='+r.y, 'mudlet_z='+r.z, 'mudlet_env='+r.environment,
    'gmcp_hash='+(r.hash??''), 'symbol='+(r.symbol??'')
  ].join(' | ');
  lines.push('R '+[id,flags].map(brace).join('')+raw(c)+[r.name||id,symbol,'',area,'','',data,weight(r.weight),internal].map(brace).join(''));
  const usedDirections=new Set();
  for(const [name,short,lockNum,dir] of dirs) {
    const target=r[name];
    if(target<=0) continue;
    if(!roomIds.has(target)) { omitted++; continue; }
    const locked=r.exitLocks.includes(lockNum);
    if(locked) lockedExits++;
    const door=r.doors?.[short] ?? r.doors?.[name] ?? 0;
    lines.push('E '+[target,short,short,dir,locked?2:0,door?'mudlet_door='+door:'',weight(r.exitWeights?.[short]??r.exitWeights?.[name]),'',0].map(brace).join(''));
    if(dir) usedDirections.add(dir);
    regular++;
  }
  for(const [cmd,target] of Object.entries(r.mSpecialExits??{})) {
    if(!roomIds.has(target)) { omitted++; continue; }
    const d=dirByName.get(cmd)?.[3]??0;
    // Keep distinct full-name special exits. Only assign a spatial direction
    // when it is explicit and the equivalent ordinary exit is absent.
    const dir=d&&!usedDirections.has(d)?d:0;
    if(dir) usedDirections.add(dir);
    const locked=r.mSpecialExitLocks?.includes(cmd)??false;
    if(locked) lockedExits++;
    const door=r.doors?.[cmd]??0;
    lines.push('E '+[target,cmd,cmd,dir,locked?2:0,door?'mudlet_door='+door:'',weight(r.exitWeights?.[cmd]),'',0].map(brace).join(''));
    special++;
  }
  lines.push('');
}
const hashes = Object.entries(map.mpRoomDbHashToRoomId).sort(([a],[b]) => a<b?-1:a>b?1:0);
const idx=['#NOP Generated from the canonical Mudlet GMCP hash table.;','#VARIABLE {arkadia_index_loaded} {0}'];
let indexed=0;
for(const [key,id] of hashes) {
  if(!roomIds.has(id)) throw Error('Hash points to missing room: '+key);
  if(/[{}\[\]$@%;&*\\\r\n]/.test(key)) throw Error('Unsupported hash key: '+key);
  idx.push('#VARIABLE {arkadia_lookup['+key+']} {'+id+'}');
  indexed++;
}
const probe = rooms.find(([,r]) => r.userData?.internal_id);
if(!probe) throw Error('Map lacks an internal ID for compatibility probe');
idx.push('#VARIABLE {arkadia_index_rooms} {'+rooms.length+'}',
 '#VARIABLE {arkadia_index_exits} {'+(regular+special)+'}',
 '#VARIABLE {arkadia_index_probe_vnum} {'+probe[0]+'}',
 '#VARIABLE {arkadia_index_probe_internal} {'+probe[1].userData.internal_id+'}',
 '#VARIABLE {arkadia_index_loaded} {1}', '');
if(omitted) throw Error('Invalid exit destinations: '+omitted);
fs.writeFileSync(path.join(output,'arkadia.map'),lines.join('\n')+'\n');
fs.writeFileSync(path.join(output,'arkadia-gmcp-index.tin'),idx.join('\n'));
const movement=buildMovement(map,output);
const report={
 movement,
 source:'https://github.com/Delwing/arkadia-mapa/raw/refs/heads/master/map_master3.dat',
 sourceSha256:crypto.createHash('sha256').update(bytes).digest('hex'),
 mudletMapVersion:map.version, mapRelease:map.mUserData?.version??null, mapRevision:map.mUserData?.revision??null,
 rooms:rooms.length, areas:Object.keys(map.areaNames).length, maxVnum, regularExits:regular, specialExits:special,
 totalExits:regular+special, gmcpHashes:indexed, withInternalId:withInternal, coloredRooms:colored,
 lockedRooms, lockedExits, shortenedSymbols:shortSymbols, omittedExits:omitted,
 limitations:['Only hashes present in Mudlet map are authoritative for GMCP localization.', 'Native TinTin map draws relative graph geometry, not Mudlet custom lines or map labels.', 'Full symbols are in roomdata; display symbols longer than 2 characters are shortened.', 'Door state is retained as exit data, not an open/close automation.']
};
fs.writeFileSync(path.join(output,'map-conversion.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));
