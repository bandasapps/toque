// Firestore simulado: base en localStorage.__DB ({ "col/id": {...}, "col/id/sub/id2": {...} }).
// Imita las reglas de locales, versiones, resenas y fechas (loc con existsAfter); desde v0.0.11 también pre, preClave,
// reclamos (clave) y acepto al crear la banda; desde v0.0.12 locales ocultos, borrar reseñas (admin), reportes y admins.
// v0.5.1: radar con x (bandas excluidas, hasta 100) y xe (bool), opcionales.
// v0.5.2: part en locales (hasta 60; no en la copia); bandas sin control de campos acá (part / loca pasan).
// v0.6.2: reglasVer/43; tpl también con pw y pi (Promocionar Banda, hasta 3000).
// v0.5.0: reglasVer/40 (acepta 37 a 49); usuarios con radar ({on, p, b, l}); loca en locales (hasta 60; no en la copia);
// config/localidades solo administradores ({l hasta 2500, por, cuando}).
// v0.4.3: reglasVer/37; tpl también con igT (tags de {hashtags}, hasta 300).
// v0.4.1: reglasVer/36; config con tpl opcional ({cf, ig}: textos de hasta 3000; no con __REGLAS_VIEJAS).
// v0.4.0: reglasVer/35; dirV en locales ({k, t, n}; no con __REGLAS_VIEJAS); respaldos/{id} solo administradores (crear con
// tipo general / subzonas / locales, por = quien escribe; leer y borrar; no se cambian; con __REGLAS_VIEJAS, sin permiso).
// v0.3.8: reglasVer/34; genOm en fechas (lista de hasta 16; no con __REGLAS_VIEJAS).
// v0.3.3: reglasVer/33; fotoOc en bandas (lista de f1..f4, hasta 4; no con __REGLAS_VIEJAS).
// v0.2.5: reglasVer/31; config con cat (hasta 40) y equipos hasta 40; equipo de una fecha hasta 20.
// v0.2.4: reglasVer/30; locales con blU / blT (última actualización del backline): si el backline cambia, blU = quien escribe y
// blT = hora del servidor; si no cambia, quedan igual; al crear, si vienen, también quien escribe.
// v0.2.1 (Etapa C): reglasVer/28; con window.__ANON (Invitad@, cuenta anónima) solo lee bandas, fotos, pre, ocultas, fechas,
// locales, resenas y config: lo demás (equipos, aportes, intereses, postulaciones, usuarios, reportes, admins, versiones) y
// toda escritura dan "sin permiso"; se anotan en window.__ANON_NEG.
// v0.2.0 (Etapa D): reglasVer/27 (desde la v0.2.1, 28); locales con blP ('a'/'b') y blA ({bl, blE, blN}); una banda no admin solo puede guardar
// blA = lo que había si el backline era 'a' sin resguardo (y queda 'b'); si no cambia el backline, no toca blP ni blA.
// v0.1.11: reglasVer/26 (la marca se actualizó acá en la v0.2.0).
// v0.1.8: reglasVer/25 (nombre de la zona hasta 60).
// v0.1.7: reglasVer/24; tipos de local como clave [a-z0-9]{1,24} (locales, fechas, reseñas); barrio y dir en locales (en la copia); tiposL en config.
// v0.1.1 (5.1a): reglasVer/21; fotos en bandas/{uid}/fotos/{f1..f4} (solo la banda; borrar también admin; con __REGLAS_VIEJAS, sin permiso) y fotoP en bandas.
// v0.1.0: reglasVer/20; cancelada en fechas (no se descancela; con __REGLAS_VIEJAS, sin permiso) y no se postula a una cancelada.
// v0.0.19: reglasVer/19 y genBusco en bandas (no con __REGLAS_VIEJAS). v0.1.11: genTrib y genCov en bandas.
// v0.0.18: fechas con cambio; serverTimestamp también dentro de mapas; update quita los deleteField. Desde v0.0.13: deleteField, campos de bandas (bandaValida), config (solo admin) y reglasVer; window.__REGLAS_VIEJAS simula
// Desde v0.0.14: usuarios/{uid} (solo la propia cuenta; con __REGLAS_VIEJAS, sin permiso). v0.2.2: también icono.
// Desde v0.0.16: reglasVer/16, localidad en bandas (no con __REGLAS_VIEJAS) y ocAviso en config.
// Desde v0.0.15: reglasVer/15; ocultas/{id} (solo admin, banda existente; con __REGLAS_VIEJAS, sin permiso) y eqNota hasta 600.
// reglas anteriores a la v0.0.11 publicadas (rechaza reglasVer y "acepto" en bandas). Lo demás queda abierto. Los datos se copian al llamar a set (como Firestore).
const load = () => JSON.parse(localStorage.getItem("__DB") || "{}");
const store = db => localStorage.setItem("__DB", JSON.stringify(db));
window.__WRITES = window.__WRITES || [];
const TS = "__TS__";
export function getFirestore(){ return {}; }
export function serverTimestamp(){ return TS; }
const DEL = "__DEL__"; export function deleteField(){ return DEL; }
let n = 0; const auto = () => "a" + Date.now().toString(36) + (n++) + Math.floor(Math.random()*1000);
export function collection(db, ...p){ return {type:"col", path:p.join("/")}; }
export function doc(a, ...p){ if(a && a.type==="col"){ return {type:"doc", path:a.path + "/" + (p[0] || auto()), get id(){ return this.path.split("/").pop(); }}; }
  const path = p.join("/"); return {type:"doc", path, get id(){ return path.split("/").pop(); }}; }
export function where(f, op, v){ return {k:"w", f, op, v}; } export function limit(n){ return {k:"l", n}; } export function orderBy(f, d){ return {k:"o", f, d}; }
export function query(c, ...q){ return {type:"q", path:c.path, q}; }
const ts = v => v && v.__ts ? {toDate:()=>new Date(v.__ts), toMillis:()=>v.__ts} : v;
const wrap = o => { if(o===null || typeof o!=="object") return o; if(o.__ts) return ts(o); if(Array.isArray(o)) return o.map(wrap); const r = {}; for(const k in o) r[k] = wrap(o[k]); return r; };
const snap = (path, d) => ({id: path.split("/").pop(), exists:()=>d!==undefined, data:()=>d===undefined?undefined:wrap(d), ref:{path}});
export async function getDoc(r){ anon(r.path); const db = load();
  if(/^bandas\/[^/]+\/fotos\//.test(r.path) && window.__REGLAS_VIEJAS) throw perm("fotos");
  if(r.path.startsWith("reglasVer/") && (window.__REGLAS_VIEJAS || !/^reglasVer\/(3[7-9]|4\d)$/.test(r.path))) throw perm("reglasVer");
  if(r.path.startsWith("respaldos/") && (window.__REGLAS_VIEJAS || !load()["admins/" + window.__UID])) throw perm("respaldos");
  if(r.path.startsWith("usuarios/") && (window.__REGLAS_VIEJAS || r.path!=="usuarios/" + window.__UID)) throw perm("usuarios");
  return snap(r.path, db[r.path]); }
export async function getDocs(qr){ anon(qr.path); if(qr.path==="respaldos" && (window.__REGLAS_VIEJAS || !load()["admins/" + window.__UID])) throw perm("respaldos"); if((qr.path==="ocultas" || /\/fotos$/.test(qr.path)) && window.__REGLAS_VIEJAS) throw perm(qr.path); const db = load(), depth = qr.path.split("/").length + 1; let l = Object.keys(db).filter(k=>k.startsWith(qr.path + "/") && k.split("/").length===depth).map(k=>[k, db[k]]);
  for(const c of (qr.q||[])){ if(c.k==="w") l = l.filter(([k,d])=> c.op==="==" ? d[c.f]===c.v : c.op===">=" ? d[c.f]>=c.v : true);
    if(c.k==="o") l.sort((a,b)=>{ const x=a[1][c.f], y=b[1][c.f], vx = x&&x.__ts||x, vy = y&&y.__ts||y; return (vx>vy?1:vx<vy?-1:0) * (c.d==="desc"?-1:1); });
    if(c.k==="l") l = l.slice(0, c.n); }
  const docs = l.map(([k,d])=>snap(k, d)); return {docs, size:docs.length, empty:!docs.length, forEach:f=>docs.forEach(f)}; }
const fill = (d, now) => { const r = {}; for(const k in d) r[k] = d[k]===TS ? {__ts: now} : (d[k] && typeof d[k]==="object" && !Array.isArray(d[k]) && !d[k].__ts ? fill(d[k], now) : d[k]); return r; };
const sinDel = o => { for(const k in o) if(o[k]===DEL) delete o[k]; return o; };
const ANON_OK = p => /^(bandas|pre|ocultas|fechas|locales|resenas|config|reglasVer)(\/[^/]+)?$/.test(p) || /^bandas\/[^/]+\/fotos(\/[^/]+)?$/.test(p);
function anon(p){ if(window.__ANON && !ANON_OK(p)){ (window.__ANON_NEG = window.__ANON_NEG || []).push(p); throw perm("invitado " + p); } }
function perm(m){ const e = new Error("permission " + m); e.code = "permission-denied"; return e; }
function check(before, after, ops){
  if(window.__ANON){ (window.__ANON_NEG = window.__ANON_NEG || []).push("escritura " + ops.map(o=>o.path).join(",")); throw perm("invitado escribe"); }
  const uid = window.__UID, admin = !!before["admins/" + uid];
  for(const o of ops){ const [col, id, sub] = o.path.split("/");
    const nv = after[o.path], old = before[o.path];
    // v0.3.1: Volver a Activar (quien organiza, una banda de la grilla o un administrador): solo fecha, hora, cambio, actualizada y sin cancelada
    const camF = old && nv ? Object.keys(Object.assign({}, old, nv)).filter(k=>JSON.stringify(old[k])!==JSON.stringify(nv[k])) : null;
    if(col==="fechas" && o.op==="update" && old && camF.every(k=>['fecha','hora','cancelada','cambio','actualizada'].includes(k)) && ((old.cancelada && !("cancelada" in nv)) || old.org!==uid)){
      if(window.__REGLAS_VIEJAS) throw perm("reactivar (reglas viejas)");
      if(!(old.org===uid || (old.grilla||[]).some(g=>g.id===uid) || admin)) throw perm("reactivar: no es de la grilla");
      if("cancelada" in nv || !/^\d{4}-\d{2}-\d{2}$/.test(nv.fecha) || typeof nv.hora!=="string" || nv.hora.length>10) throw perm("reactivar: datos");
      continue;
    }
    // v0.4.5: una banda de la grilla (que no organiza) cambia solo su entrada de genOmB
    if(col==="fechas" && o.op==="update" && old && old.org!==uid && camF.length && camF.every(k=>k==="genOmB")){
      if(window.__REGLAS_VIEJAS) throw perm("genOmB (reglas viejas)");
      if(!(old.grilla||[]).some(g=>g.id===uid)) throw perm("genOmB: no es de la grilla");
      const a = old.genOmB||{}, b = nv.genOmB||{}, ks = Object.keys(Object.assign({}, a, b)).filter(k=>JSON.stringify(a[k])!==JSON.stringify(b[k]));
      if(ks.some(k=>k!==uid)) throw perm("genOmB ajeno");
      if(b[uid]!==undefined && (!Array.isArray(b[uid]) || !b[uid].length || b[uid].length > 16)) throw perm("genOmB datos");
      continue;
    }
    if(col==="fechas" && o.op!=="delete"){
      if(nv.org!==uid) throw perm("fecha org");
      if(old ? JSON.stringify(old.genOmB||{})!==JSON.stringify(nv.genOmB||{}) : nv.genOmB!==undefined) throw perm("genOmB por quien organiza");   // v0.4.5
      const allowed = ['org','tipo','fecha','hora','zona','local','lugar','loc','lugarD','menores','grilla','libres','generos','pub','ticket','arr','equipo','nota','creada','actualizada','cambio'].concat(window.__REGLAS_VIEJAS ? [] : ['cancelada','genOm','genOmB']);   // genOm: v0.3.8
      if(nv.genOm!==undefined && (!Array.isArray(nv.genOm) || nv.genOm.length > 16)) throw perm("fecha genOm");
      for(const k in nv) if(!allowed.includes(k)) throw perm("fecha campo " + k);
      if(old && old.cancelada && JSON.stringify(nv.cancelada)!==JSON.stringify(old.cancelada)) throw perm("descancelar");
      if(nv.loc && !after["locales/" + nv.loc]) throw perm("fecha loc inexistente");
      if(old && old.org!==uid) throw perm("fecha ajena");
    }
    // v0.1.3: quien organiza borra su fecha solo sin bandas confirmadas; un administrador, siempre.
    if(col==="fechas" && o.op==="delete" && old && !admin && (old.org!==uid || (old.grilla||[]).length > 1)) throw perm("borrar fecha");
    if(col==="postulaciones" && o.op!=="delete"){ const fe = before["fechas/" + nv.fecha]; if(!fe || fe.cancelada || fe.tipo==="cerrada" || !(fe.libres > 0)) throw perm("fecha no abierta"); }
    const OC = ['oculto','ocultoPor','ocultoCuando'];
    const cambia = old && nv ? Object.keys(Object.assign({}, old, nv)).filter(k=>JSON.stringify(old[k])!==JSON.stringify(nv[k])) : [];
    if(col==="locales" && !sub && o.op!=="delete" && old && cambia.length && cambia.every(k=>OC.includes(k))){
      if(!admin || typeof nv.oculto!=="boolean" || nv.ocultoPor!==uid) throw perm("ocultar local");
    } else if(col==="locales" && !sub && o.op!=="delete"){
      const keys = ['nombre','zona','tipo','ig','carta','comida','acceso','bano','creador','por','ver','creado','actualizada'];
      const BLK = window.__REGLAS_VIEJAS ? [] : ['bl','blE','blN','barrio','dir','gm','blP','blA','blU','blT','dirV','loca','part'];   // v0.5.2: part · v0.5.0: loca   // v0.4.0: dirV
      if(nv.dirV!==undefined && (typeof nv.dirV!=="object" || Object.keys(nv.dirV).sort().join()!=="k,n,t" || !nv.dirV.k || !/^\d{4}-\d{2}-\d{2}$/.test(nv.dirV.t) || nv.dirV.n.length>160)) throw perm("local dirV");   // v0.3.1: gm   // v0.2.4: blU/blT · v0.1.6: backline (opcional); v0.1.7: barrio y dirección; v0.2.0: blP/blA
      if(keys.some(k=>!(k in nv)) || Object.keys(nv).some(k=>!keys.includes(k) && !OC.includes(k) && !BLK.includes(k))) throw perm("local campos");
      if(nv.bl!==undefined && (!Array.isArray(nv.bl) || nv.bl.length>20)) throw perm("local bl");
      if(nv.blE!==undefined && !['nc','si','no'].includes(nv.blE)) throw perm("local blE");
      if(nv.blN!==undefined && (typeof nv.blN!=="string" || nv.blN.length>300)) throw perm("local blN");
      if(!/^[a-z0-9]{1,24}$/.test(nv.tipo) || (window.__REGLAS_VIEJAS && !['bar','club','teatro','aire'].includes(nv.tipo))) throw perm("local tipo");
      if(nv.barrio!==undefined && (typeof nv.barrio!=="string" || nv.barrio.length>40)) throw perm("local barrio");
      if(nv.dir!==undefined && (typeof nv.dir!=="string" || nv.dir.length>120)) throw perm("local dir");
      if(nv.loca!==undefined && (typeof nv.loca!=="string" || nv.loca.length>60)) throw perm("local loca");
      if(nv.part!==undefined && (typeof nv.part!=="string" || nv.part.length>60)) throw perm("local part");
      if(nv.gm!==undefined && (typeof nv.gm!=="string" || nv.gm.length>300 || (nv.gm!=="" && !/^https:\/\/.+/.test(nv.gm)))) throw perm("local gm");
      if((!old && OC.some(k=>k in nv)) || cambia.some(k=>OC.includes(k))) throw perm("oculto en edicion");
      if(nv.por!==uid) throw perm("local por");
      // v0.2.0: resguardo del backline de la administración
      if(nv.blP!==undefined && !['a','b'].includes(nv.blP)) throw perm("local blP");
      if(nv.blA!==undefined && (typeof nv.blA!=="object" || Object.keys(nv.blA).sort().join()!=="bl,blE,blN" || !Array.isArray(nv.blA.bl))) throw perm("local blA");
      const cp = x => JSON.stringify({bl: x.bl===undefined ? [] : x.bl, blE: x.blE===undefined ? 'nc' : x.blE, blN: x.blN===undefined ? '' : x.blN});
      if(!old && (nv.blA!==undefined || (!admin && nv.blP==='a'))) throw perm("local crear blA/blP");
      if(old && !admin){ const igual = cp(nv)===cp(old), J = v => JSON.stringify(v===undefined ? null : v);
        if(igual && (nv.blP!==old.blP || J(nv.blA)!==J(old.blA))) throw perm("blP/blA sin cambiar el backline");
        if(!igual){ if(nv.blP!=='b') throw perm("blP tiene que ser b");
          const debe = old.blP==='a' && old.blA===undefined ? cp(old) : J(old.blA); if(J(nv.blA)!==debe) throw perm("blA distinto"); } }
      { const J = v => JSON.stringify(v===undefined ? null : v), tsOk = v => !!(v && v.__ts);   // v0.2.4: blU / blT
        if(!old && ((nv.blU!==undefined && (nv.blU!==uid || !tsOk(nv.blT))) || (nv.blT!==undefined && nv.blU===undefined))) throw perm("local crear blU/blT");
        if(old && cp(nv)===cp(old) && (J(nv.blU)!==J(old.blU) || J(nv.blT)!==J(old.blT))) throw perm("blU/blT sin cambiar el backline");
        if(old && cp(nv)!==cp(old) && (nv.blU!==uid || !tsOk(nv.blT) || J(nv.blT)===J(old.blT))) throw perm("blU/blT al cambiar el backline"); }
      if(!old && (nv.creador!==uid || nv.ver!=="")) throw perm("local crear");
      if(old){ if(nv.ver===old.ver) throw perm("local ver"); const v = after["locales/"+id+"/versiones/"+nv.ver]; if(!v) throw perm("local sin copia");
        const ks = ['nombre','zona','tipo','ig','carta','comida','acceso','bano']; if(ks.some(k=>v.antes[k]!==old[k])) throw perm("copia distinta");
        // v0.1.6: la copia también lleva el backline, con los valores por defecto de las reglas (datosLocal)
        const df = {bl:[], blE:'nc', blN:'', barrio:'', dir:'', gm:''}; if(Object.keys(df).some(k=>JSON.stringify(v.antes[k])!==JSON.stringify(old[k]===undefined ? df[k] : old[k]))) throw perm("copia distinta (backline)");
        if(Object.keys(v.antes).length!==14) throw perm("copia con campos de más o de menos"); }
    }
    if(col==="locales" && o.op==="delete" && !sub) throw perm("borrar local");
    if(col==="respaldos"){ if(window.__REGLAS_VIEJAS || !admin || o.op==="update" || (o.op==="set" && (old || nv.por!==uid || !['general','subzonas','locales'].includes(nv.tipo)
      || typeof nv.nota!=="string" || nv.nota.length>200 || !Number.isInteger(nv.n) || Object.keys(nv).sort().join()!=="cuando,datos,n,nota,por,tipo"))) throw perm("respaldos"); continue; }
    if(col==="resenas" && o.op!=="delete" && id !== nv.loc + "_" + uid) throw perm("resena id");
    const rec = after["reclamos/" + id];
    if(col==="resenas" && o.op==="delete" && id.split("_")[1]!==uid && !admin) throw perm("borrar resena");
    if(col==="reportes" && o.op!=="delete"){ if(old || nv.por!==uid || nv.banda===uid || nv.res!==nv.loc + "_" + nv.banda || id!==nv.res + "_" + uid
      || !['ofensiva','falsa','spam','datos','otro'].includes(nv.motivo) || !after["resenas/" + nv.res]) throw perm("reporte"); }
    if(col==="reportes" && o.op==="delete" && !admin && !(old && old.por===uid)) throw perm("borrar reporte");
    if(col==="admins" && o.op!=="delete" && (!admin || old || !before["bandas/" + id] || nv.por!==uid)) throw perm("sumar admin");
    if(col==="admins" && o.op==="delete" && (!admin || id===uid)) throw perm("quitar admin");
    if(col==="bandas" && !sub && o.op!=="delete" && !old && !nv.acepto) throw perm("banda sin acepto");
    if(col==="bandas" && sub==="fotos"){ const fid = o.path.split("/")[3];
      if(window.__REGLAS_VIEJAS || (o.op==="delete" ? (id!==uid && !admin) : (id!==uid || !['f1','f2','f3','f4'].includes(fid)
        || Object.keys(nv).some(k=>!['d','w','h','subida'].includes(k)) || typeof nv.d!=="string" || nv.d.length>950000
        || !Number.isInteger(nv.w) || !Number.isInteger(nv.h) || nv.w<1 || nv.h<1 || nv.w>1080 || nv.h>1080 || !nv.subida))) throw perm("fotos");
      continue; }
    if(col==="bandas" && o.op!=="delete"){ const ok = ['nombre','generos','zona','wa','ig','mail','links','shows','estado','pausas','buscaInstr','zonas','equipoZonas','acepto','invito','creada','actualizada','localidad','genBusco','fotoP','subz','genTrib','genCov','fotoOc','genTribT','bio','part','loca'];
      const bad = Object.keys(nv).filter(k=>!ok.includes(k) || (window.__REGLAS_VIEJAS && (k==="acepto" || k==="invito" || k==="localidad" || k==="genBusco" || k==="fotoP" || k==="subz" || k==="genTrib" || k==="genCov" || k==="fotoOc")));
      if(nv.subz!==undefined && (!Array.isArray(nv.subz) || nv.subz.length > 3)) throw perm("subz");
      if(nv.fotoOc!==undefined && (!Array.isArray(nv.fotoOc) || nv.fotoOc.length > 4 || nv.fotoOc.some(x=>!['f1','f2','f3','f4'].includes(x)))) throw perm("fotoOc");
      if(nv.fotoP!==undefined && !['f1','f2','f3','f4'].includes(nv.fotoP)) throw perm("fotoP");
      if(bad.length) throw perm("banda campos " + bad.join(","));
      if(!nv.creada) throw perm("banda sin creada"); }
    if(col==="config" && o.op!=="delete" && id==="localidades"){   // v0.5.0
      if(window.__REGLAS_VIEJAS || !admin || nv.por!==uid || !Array.isArray(nv.l) || nv.l.length>2500 || Object.keys(nv).some(k=>!['l','por','cuando'].includes(k))) throw perm("config localidades");
      continue; }
    if(col==="config" && o.op!=="delete" && id==="subzonas"){   // v0.1.3
      if(window.__REGLAS_VIEJAS || !admin || nv.por!==uid || !Array.isArray(nv.l) || !Array.isArray(nv.x) || nv.l.length>300 || nv.x.length>300
        || Object.keys(nv).some(k=>!['l','x','por','cuando'].includes(k))) throw perm("config subzonas");
      continue; }
    if(col==="config" && o.op!=="delete"){ const t = nv.ticket || {};
      if(!admin || id!=="general" || nv.por!==uid || !Number.isInteger(t.paso) || !Number.isInteger(t.min) || !Number.isInteger(t.max) || t.max<=t.min
        || !Array.isArray(nv.equipos) || !nv.equipos.length || nv.equipos.length>40 || typeof nv.eqNota!=="string" || nv.eqNota.length>600
        || (nv.tiposL!==undefined && (window.__REGLAS_VIEJAS || !Array.isArray(nv.tiposL) || !nv.tiposL.length || nv.tiposL.length>20))
        || (nv.cat!==undefined && (window.__REGLAS_VIEJAS || !Array.isArray(nv.cat) || !nv.cat.length || nv.cat.length>40))   // v0.2.5
        || (nv.tpl!==undefined && (window.__REGLAS_VIEJAS || !nv.tpl || typeof nv.tpl!=="object" || Object.keys(nv.tpl).some(k=>!['cf','ig','igT','pw','pi'].includes(k) || typeof nv.tpl[k]!=="string" || nv.tpl[k].length>(k==='igT' ? 300 : 3000))))   // v0.4.1 / v0.4.3
        || Object.keys(nv).some(k=>!['ticket','equipos','eqNota','zonas','ocAviso','tiposL','cat','tpl','por','cuando'].includes(k))) throw perm("config"); }
    if(col==="fechas" && o.op!=="delete" && nv && nv.local!==undefined && !/^[a-z0-9]{1,24}$/.test(nv.local)) throw perm("fecha local");
    if(col==="resenas" && o.op!=="delete" && nv && nv.tl!==undefined && !/^[a-z0-9]{1,24}$/.test(nv.tl)) throw perm("resena tl");
    if(col==="usuarios" && (window.__REGLAS_VIEJAS || id!==uid || (o.op!=="delete" && (!Array.isArray(nv.buscoEn) || !nv.buscoEn.length
      || Object.keys(nv).some(k=>!['buscoEn','actualizada','icono','radar'].includes(k))
      || (nv.radar!==undefined && (typeof nv.radar!=="object" || !["b","l","on","p"].every(k=>k in nv.radar) || Object.keys(nv.radar).some(k=>!["b","l","on","p","x","xe"].includes(k)) || typeof nv.radar.on!=="boolean" || typeof nv.radar.p!=="boolean" || !Array.isArray(nv.radar.b) || nv.radar.b.length>40 || !Array.isArray(nv.radar.l) || nv.radar.l.length>40 || (nv.radar.x!==undefined && (!Array.isArray(nv.radar.x) || nv.radar.x.length>100)) || (nv.radar.xe!==undefined && typeof nv.radar.xe!=="boolean")))
      || (nv.icono!==undefined && !['menu','fechas','banda','invitar'].includes(nv.icono)))))) throw perm("usuarios");   // v0.2.2: icono
    if(col==="ocultas" && (window.__REGLAS_VIEJAS || !admin || (o.op!=="delete" && (old || nv.por!==uid || !before["bandas/" + id]
      || Object.keys(nv).some(k=>!['por','cuando'].includes(k)))))) throw perm("ocultas");
    if((col==="pre" || col==="preClave") && o.op!=="delete" && !admin) throw perm(col + " sin admin");
    if((col==="pre" || col==="preClave") && o.op==="delete" && !admin && !(rec && !before["reclamos/" + id] && rec.uid===uid)) throw perm(col + " borrar");
    if(col==="reclamos" && o.op!=="delete"){ const c = before["preClave/" + id];
      if(old || !c || c.tok!==nv.tok || nv.uid!==uid || before["bandas/" + uid] || !after["bandas/" + uid] || after["pre/" + id]) throw perm("reclamo"); }
  }
}
// v0.4.5: update con "campo.subcampo" (y deleteField adentro)
function dots(base, d){ const r = Object.assign({}, base); for(const k in d){ const i = k.indexOf("."); if(i < 0){ r[k] = d[k]; continue; }
  const a = k.slice(0, i), b = k.slice(i + 1), m = Object.assign({}, r[a] || {}); if(d[k]===DEL) delete m[b]; else m[b] = d[k]; r[a] = m; } return r; }
function apply(ops){ const before = load(), after = JSON.parse(JSON.stringify(before)), now = Date.now();
  for(const o of ops){ if(o.op==="set") after[o.path] = sinDel(o.merge ? Object.assign({}, after[o.path]||{}, fill(o.d, now)) : fill(o.d, now));
    else if(o.op==="update"){ if(!after[o.path]) { const e = new Error("not-found"); e.code = "not-found"; throw e; } after[o.path] = sinDel(dots(after[o.path], fill(o.d, now))); }
    else if(o.op==="delete") delete after[o.path]; }
  if(window.__FAIL) { const e = window.__FAIL; window.__FAIL = null; throw e; }
  check(before, after, ops); store(after); window.__WRITES.push(...ops.map(o=>o.op + " " + o.path)); }
const cp = d => JSON.parse(JSON.stringify(d));
export async function setDoc(r, d, opt){ apply([{op:"set", path:r.path, d: cp(d), merge: !!(opt && opt.merge)}]); }
export async function deleteDoc(r){ apply([{op:"delete", path:r.path}]); }
export async function updateDoc(r, d){ apply([{op:"update", path:r.path, d}]); }
export function writeBatch(){ const ops = []; return { set(r, d, opt){ ops.push({op:"set", path:r.path, d: cp(d), merge: !!(opt && opt.merge)}); return this; },
  update(r, d){ ops.push({op:"update", path:r.path, d}); return this; }, delete(r){ ops.push({op:"delete", path:r.path}); return this; },
  async commit(){ apply(ops); } }; }
