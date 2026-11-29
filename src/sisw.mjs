function roots(){const r=[];for(let i=0;i<8;i++)for(let j=i+1;j<8;j++)for(const a of [-2,2])for(const b of [-2,2]){const v=Array(8).fill(0);v[i]=a;v[j]=b;r.push(v)}for(let n=0;n<256;n++){const v=Array.from({length:8},(_,i)=>(n>>i)&1?-1:1);if(v.filter(x=>x<0).length%2===0)r.push(v)}return r}

function dot(a,b){if(a.length!==b.length)throw Error("dimension mismatch");return a.reduce((s,x,i)=>s+x*b[i],0)}

function reflect(v,a){if(v.length!==8||a.length!==8||dot(a,a)!==8||!rootsSet.has(a.join(",")))throw Error("not an E8 root");const k=dot(v,a)/4;if(!Number.isInteger(k))throw Error("not an integral reflection coefficient");return v.map((x,i)=>x-k*a[i])}

const rootsSet=new Set(roots().map(a=>a.join(',')));

function validateTransport(t){if(!Array.isArray(t)||t.length!==2)throw Error("expected two sectors");for(const word of t){if(!Array.isArray(word)||word.some(a=>!Array.isArray(a)||!rootsSet.has(a.join(","))))throw Error("invalid reflection word")}return t}

function transport(v,t){validateTransport(t);if(v.length!==16)throw Error("expected dimension 16");return t.flatMap((w,i)=>w.reduce((x,a)=>reflect(x,a),v.slice(8*i,8*i+8)))}

function inverse(t){return validateTransport(t).map(w=>[...w].reverse())}

function compose(after,before){validateTransport(after);validateTransport(before);return after.map((w,i)=>[...before[i],...w])}

function holonomy(cycle){return cycle.reduce((p,t)=>compose(t,p),[[],[]])}

function isIdentity(t){return roots().every(a=>{const z=Array(8).fill(0);return [a.concat(z),z.concat(a)].every(v=>transport(v,t).every((x,i)=>x===v[i]))})}

function stable(x){if(x===null||typeof x==="string"||typeof x==="boolean"||typeof x==="number"&&Number.isFinite(x))return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(stable).join(",")+"]";if(typeof x==="object"&&x!==null)return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+stable(x[k])).join(",")+"}";throw Error("invalid JSON value")}

function canonical(graph){if(!graph||!Array.isArray(graph.records)||!Array.isArray(graph.relations))throw Error("invalid graph");const ids=new Map(), statuses=new Set(["proved","established","inferred","conjecture","contradiction","proposed"]);for(const x of [...graph.records,...graph.relations]){if(!x||typeof x.id!=="string"||!x.id||ids.has(x.id)||typeof x.project!=="string"||!x.project||!Array.isArray(x.sources)||x.sources.length===0||x.sources.some(s=>typeof s!=="string"||!s)||!Number.isInteger(x.revision)||x.revision<1||!statuses.has(x.status))throw Error("invalid or duplicate canonical object");ids.set(x.id,x)}
for(const r of graph.records)if(typeof r.kind!=="string"||!r.kind||typeof r.body!=="string")throw Error("invalid record");
for(const e of graph.relations){const a=ids.get(e.from),b=ids.get(e.to);if(!a||!b||typeof e.type!=="string"||!e.type)throw Error("invalid relation");if(e.transport!==undefined)validateTransport(e.transport);if(new Set([a.project,b.project,e.project]).size>1&&e.reviewed!==true)throw Error("unreviewed cross-project relation")}
const sort=a=>[...a].sort((x,y)=>x.id<y.id?-1:x.id>y.id?1:0);return stable({records:sort(graph.records),relations:sort(graph.relations)})}

function index(graph){const g=JSON.parse(canonical(graph));const forward=Object.create(null),reverse=Object.create(null),byProject=Object.create(null);for(const x of [...g.records,...g.relations]){forward[x.id]=[];reverse[x.id]=[];(byProject[x.project]??=[]).push(x.id)}for(const e of g.relations){forward[e.from].push(e.id);reverse[e.to].push(e.id)}return {forward,reverse,byProject}}

export {roots, rootsSet, dot, reflect, validateTransport, transport, inverse, compose, holonomy, isIdentity, stable, canonical, index};
