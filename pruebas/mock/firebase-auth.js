export const indexedDBLocalPersistence = {}, browserLocalPersistence = {}, browserPopupRedirectResolver = {};
export function initializeAuth(app){ const uid = window.__UID; const u = uid ? {uid, email: uid+"@x.com", emailVerified:true, providerData:[], metadata:{lastSignInTime: new Date(Date.now() - (window.__VIEJO ? 3600e3 : 0)).toUTCString()}, reload: async()=>{}} : null; return {currentUser:u, _u:u}; }
export function onAuthStateChanged(auth, cb){ setTimeout(()=>cb(auth._u), 0); return ()=>{}; }
export class GoogleAuthProvider { setCustomParameters(){} }
export async function signInWithPopup(){ throw {code:"auth/popup-blocked"}; }
export async function signOut(){ location.reload(); }
export async function createUserWithEmailAndPassword(){} export async function signInWithEmailAndPassword(){}
export async function sendEmailVerification(){} export async function sendPasswordResetEmail(){}
export async function deleteUser(u){ window.__DELETED = u.uid; }
