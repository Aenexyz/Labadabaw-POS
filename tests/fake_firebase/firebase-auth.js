// Test double: email/password accounts used by tests/test_firebase_mode.py
const USERS={'owner@test.ph':'ownerpw','labadabaw@labadabaw-pos.firebaseapp.com':'testpin#labadabaw','stranger@test.ph':'strangerpw','owner@labadabaw-pos.firebaseapp.com':'testpin2#labadabaw'};
const auths={};
export const inMemoryPersistence={type:'NONE'};
export function getAuth(app){return auths[app.name]??=({app,currentUser:null,ls:[]})}
export async function setPersistence(){}
export function onAuthStateChanged(a,cb){a.ls.push(cb);if(a.app.name==='[DEFAULT]'){try{a.currentUser=JSON.parse(localStorage.getItem('fakeauth'))}catch{}}setTimeout(()=>cb(a.currentUser));return()=>{}}
export async function signInWithEmailAndPassword(a,e,p){e=String(e).toLowerCase();if(USERS[e]!==p){const x=new Error('invalid');x.code='auth/invalid-credential';throw x}
  a.currentUser={uid:'u_'+e,email:e};if(a.app.name==='[DEFAULT]')localStorage.setItem('fakeauth',JSON.stringify(a.currentUser));a.ls.forEach(f=>f(a.currentUser));return{user:a.currentUser}}
export async function signOut(a){a.currentUser=null;if(a.app.name==='[DEFAULT]')localStorage.removeItem('fakeauth');a.ls.forEach(f=>f(null))}
export async function sendPasswordResetEmail(){}
