// Test double for Firestore that enforces the same access rules as firestore.rules
// (owner list here = ['owner@test.ph']).
import {getAuth} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-auth.js';
const OWNERS=['owner@test.ph'];
const K='fakefs';let D;try{D=JSON.parse(localStorage.getItem(K))||{}}catch{D={}}
window.__fakeD=D;window.__fakeSave=()=>{localStorage.setItem(K,JSON.stringify(D))};
const L=new Set();const save=()=>{localStorage.setItem(K,JSON.stringify(D));for(const f of L)setTimeout(f)};
const user=db=>getAuth(db.app).currentUser;
const isOwner=u=>!!u&&OWNERS.includes(u.email);
const isStaff=u=>isOwner(u)||(!!u&&!!D.access?.main&&(D.access.main.staffEmails||[]).includes(u.email));
const onlyChanges=(n,o,keys)=>{for(const k of new Set([...Object.keys(n),...Object.keys(o)]))if(JSON.stringify(n[k])!==JSON.stringify(o[k])&&!keys.includes(k))return false;return true};
const STAFF_ORDER=['totalPaid','remainingBalance','paymentStatus','open','updatedAt','delivered','deliveredAt','deliveredDate','deliveredBy'];
function allow(op,col,id,nd,od,u){const S=isStaff(u),O=isOwner(u);
  switch(col){
    case 'config':case 'access':case 'staff':return op==='read'?S:O;
    case 'products':return op==='read'||op==='create'?S:O;
    case 'customers':return op==='delete'?O:S;
    case 'orders':if(op==='read')return S;if(op==='create')return S&&nd.status==='Active'&&nd.numberKey===id;if(op==='update')return O||(S&&onlyChanges(nd,od,STAFF_ORDER));return O;
    case 'payments':if(op==='read')return S;if(op==='create')return S&&nd.voided===false&&nd.amount>0;if(op==='update')return O&&onlyChanges(nd,od,['voided','voidReason','voidedBy','voidedAt']);return false;
    case 'closings':if(op==='read'||op==='create')return S;if(op==='update')return O;return false;
    case 'auditLogs':if(op==='read')return O;if(op==='create')return S;return false;}
  return false}
window.__denials=[];
const denied=(op,col)=>{window.__denials.push(op+' '+col);const e=new Error('Missing or insufficient permissions.');e.code='permission-denied';return e};
export function initializeFirestore(app){return{app}}export function getFirestore(app){return{app}}
export const persistentLocalCache=()=>({});export const persistentMultipleTabManager=()=>({});
export function collection(db,path){return{db,col:path}}
export function doc(db,path){const[c,i]=path.split('/');return{db,col:c,id:i}}
export const where=(f,op,v)=>({t:'w',f,op,v}),orderBy=(f,d='asc')=>({t:'o',f,d}),limit=n=>({t:'l',n});
export function query(c,...cs){return{...c,cs}}
const cmp=(a,op,b)=>op==='=='?a===b:op==='!='?a!==b:op==='<'?a<b:op==='<='?a<=b:op==='>'?a>b:op==='>='?a>=b:op==='in'?b.includes(a):true;
function run(q){let r=Object.entries(D[q.col]||{}).map(([id,v])=>({id,v}));for(const c of q.cs||[])if(c.t==='w')r=r.filter(x=>x.v[c.f]!==undefined&&cmp(x.v[c.f],c.op,c.v));
  const o=(q.cs||[]).find(c=>c.t==='o');if(o){const s=o.d==='desc'?-1:1;r=r.filter(x=>x.v[o.f]!==undefined).sort((a,b)=>a.v[o.f]<b.v[o.f]?-s:a.v[o.f]>b.v[o.f]?s:0)}
  const l=(q.cs||[]).find(c=>c.t==='l');if(l)r=r.slice(0,l.n);return r}
const snapQ=r=>({docs:r.map(x=>({id:x.id,data:()=>JSON.parse(JSON.stringify(x.v))})),metadata:{fromCache:false,hasPendingWrites:false}});
export function onSnapshot(q,next,err){if(!allow('read',q.col,null,null,null,user(q.db))){setTimeout(()=>err&&err(denied('read',q.col)));return()=>{}}const f=()=>next(snapQ(run(q)));L.add(f);setTimeout(f);return()=>L.delete(f)}
export async function getDocs(q){if(!allow('read',q.col,null,null,null,user(q.db)))throw denied('read',q.col);return snapQ(run(q))}
export async function getDoc(r){if(!allow('read',r.col,r.id,null,null,user(r.db)))throw denied('read',r.col);const v=D[r.col]?.[r.id];return{id:r.id,exists:()=>!!v,data:()=>v&&JSON.parse(JSON.stringify(v))}}
export async function setDoc(r,d){const old=D[r.col]?.[r.id];if(!allow(old?'update':'create',r.col,r.id,d,old||{},user(r.db)))throw denied(old?'update':'create',r.col);(D[r.col]??={})[r.id]=JSON.parse(JSON.stringify(d));save()}
export async function updateDoc(r,d){const old=D[r.col]?.[r.id];if(!old){const e=new Error('No document to update');e.code='not-found';throw e}const nd={...old,...JSON.parse(JSON.stringify(d))};if(!allow('update',r.col,r.id,nd,old,user(r.db)))throw denied('update',r.col);D[r.col][r.id]=nd;save()}
export async function deleteDoc(r){const old=D[r.col]?.[r.id];if(!allow('delete',r.col,r.id,null,old,user(r.db)))throw denied('delete',r.col);if(D[r.col])delete D[r.col][r.id];save()}
export async function runTransaction(db,fn){let w=null;const tx={get:r=>getDoc(r),set:(r,d)=>{w=[r,d]}};const res=await fn(tx);if(w)await setDoc(...w);return res}
