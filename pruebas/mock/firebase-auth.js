export const indexedDBLocalPersistence = {}, browserLocalPersistence = {}, browserPopupRedirectResolver = {};
export function initializeAuth(app){ const uid = window.__UID; const u = uid ? {uid, isAnonymous: !!window.__ANON, email: window.__ANON ? null : uid+"@x.com", emailVerified: !window.__ANON, providerData:[], metadata:{lastSignInTime: new Date(Date.now() - (window.__VIEJO ? 3600e3 : 0)).toUTCString()}, reload: async()=>{}} : null; return {currentUser:u, _u:u}; }
export function onAuthStateChanged(auth, cb){ auth._cb = cb; setTimeout(()=>cb(auth._u), 0); return ()=>{}; }
// v0.2.1: ingreso anónimo (Invitad@). window.__ANON_OFF simula el método deshabilitado en la consola.
export async function signInAnonymously(auth){ if(window.__ANON_OFF) throw {code:"auth/operation-not-allowed"};
  window.__ANON = true; window.__UID = "anon1"; const u = {uid:"anon1", isAnonymous:true, email:null, emailVerified:false, providerData:[], metadata:{}, reload: async()=>{}};
  auth._u = auth.currentUser = u; setTimeout(()=>auth._cb && auth._cb(u), 0); return {user:u}; }
export class GoogleAuthProvider { setCustomParameters(){} }
export async function signInWithPopup(){ throw {code:"auth/popup-blocked"}; }
export async function signOut(){ location.reload(); }
export async function createUserWithEmailAndPassword(){} export async function signInWithEmailAndPassword(){}
export async function sendEmailVerification(){} export async function sendPasswordResetEmail(){}
export async function deleteUser(u){ window.__DELETED = u.uid; try{ localStorage.setItem("__DELETED", u.uid); }catch(e){} }
// (v0.2.1) Invitad@: el ingreso anónimo y su borrado al salir se ven en window.__ANON y window.__DELETED.
