export const indexedDBLocalPersistence = {}, browserLocalPersistence = {}, browserPopupRedirectResolver = {};
// v0.3.7: con window.__MULTI cada "app" (lugar de cuenta) guarda su sesión en localStorage "__AUTH_<nombre>" (la de siempre: "__U"),
// signOut cierra solo esa sesión (sin recargar) y signInWithEmailAndPassword entra con uid = lo que va antes de la @.
const usr = uid => ({uid, isAnonymous:false, email: uid+"@x.com", emailVerified:true, providerData:[], metadata:{lastSignInTime: new Date().toUTCString()}, reload: async()=>{}});
const clave = app => app.name==="[DEFAULT]" ? "__U" : "__AUTH_" + app.name;
export function initializeAuth(app){
  if(window.__MULTI){ const k = clave(app), uid = localStorage.getItem(k) || "", u = uid ? usr(uid) : null, act = !window.__AUTH_ACT;
    if(act){ window.__AUTH_ACT = 1; window.__UID = uid; }   // la primera en abrirse es la de la página; las demás (Quitar) no cambian __UID
    return {currentUser:u, _u:u, _k:k, _def: act, authStateReady: async()=>{}}; }
  const uid = window.__UID; const u = uid ? {uid, isAnonymous: !!window.__ANON, email: window.__ANON ? null : uid+"@x.com", emailVerified: !window.__ANON, providerData:[], metadata:{lastSignInTime: new Date(Date.now() - (window.__VIEJO ? 3600e3 : 0)).toUTCString()}, reload: async()=>{}} : null; return {currentUser:u, _u:u}; }
export function onAuthStateChanged(auth, cb){ auth._cb = cb; setTimeout(()=>cb(auth._u), 0); return ()=>{}; }
// v0.2.1: ingreso anónimo (Invitad@). window.__ANON_OFF simula el método deshabilitado en la consola.
export async function signInAnonymously(auth){ if(window.__ANON_OFF) throw {code:"auth/operation-not-allowed"};
  window.__ANON = true; window.__UID = "anon1"; const u = {uid:"anon1", isAnonymous:true, email:null, emailVerified:false, providerData:[], metadata:{}, reload: async()=>{}};
  auth._u = auth.currentUser = u; setTimeout(()=>auth._cb && auth._cb(u), 0); return {user:u}; }
export class GoogleAuthProvider { setCustomParameters(){} }
export async function signInWithPopup(){ throw {code:"auth/popup-blocked"}; }
export async function signOut(auth){ if(!window.__MULTI) return location.reload();
  localStorage.removeItem(auth._k); auth._u = auth.currentUser = null; if(auth._def) window.__UID = ""; setTimeout(()=>auth._cb && auth._cb(null), 0); }
export async function createUserWithEmailAndPassword(){}
export async function signInWithEmailAndPassword(auth, em){ if(!window.__MULTI) return; const uid = em.split("@")[0], u = usr(uid);
  localStorage.setItem(auth._k, uid); if(auth._def) window.__UID = uid; auth._u = auth.currentUser = u; setTimeout(()=>auth._cb && auth._cb(u), 0); return {user:u}; }
export async function sendEmailVerification(){} export async function sendPasswordResetEmail(){}
export async function deleteUser(u){ window.__DELETED = u.uid; try{ localStorage.setItem("__DELETED", u.uid); }catch(e){} }
// (v0.2.1) Invitad@: el ingreso anónimo y su borrado al salir se ven en window.__ANON y window.__DELETED.
