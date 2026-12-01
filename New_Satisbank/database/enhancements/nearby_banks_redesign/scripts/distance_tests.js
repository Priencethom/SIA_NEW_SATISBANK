/* Independent geography/filter expectations; no browser permissions or network. */
"use strict";
const assert=require("assert");
const core=require("../../../../static/js/nearby_core.js");
const checks={};
function check(name,action){try{action();checks[name]=true;}catch(error){checks[name]=false;}}
function close(a,b,tolerance=1e-9){assert(Math.abs(a-b)<=tolerance,a+" versus "+b);}
check("zero distance",()=>close(core.distance(16,120,16,120),0));
check("equatorial degree R*pi/180",()=>close(core.distance(0,0,0,1),6371*Math.PI/180));
check("antipodal R*pi",()=>close(core.distance(0,0,0,180),6371*Math.PI));
check("north south half degree",()=>close(core.distance(16,120,16.5,120),6371*Math.PI/360));
check("symmetric",()=>close(core.distance(16,120,17,121),core.distance(17,121,16,120)));
check("invalid latitude",()=>assert.strictEqual(core.distance(91,120,16,120),null));
check("invalid longitude",()=>assert.strictEqual(core.distance(16,181,16,120),null));
check("nonfinite",()=>assert.strictEqual(core.distance(NaN,120,16,120),null));
check("string rejected",()=>assert.strictEqual(core.validCoordinates("16",120),false));
check("boolean rejected",()=>assert.strictEqual(core.validCoordinates(true,120),false));
check("valid endpoints",()=>assert(core.validCoordinates(90,180)&&core.validCoordinates(-90,-180)));
check("meter format",()=>assert.strictEqual(core.distanceLabel(.35),"350 m away"));
check("kilometer format",()=>assert.strictEqual(core.distanceLabel(1.24),"1.2 km away"));
check("zero meters",()=>assert.strictEqual(core.distanceLabel(0),"0 m away"));
check("missing not zero",()=>assert.strictEqual(core.distanceLabel(null),"Distance unavailable"));
check("directions branch destination no origin or API key",()=>{
 const url=new URL(core.directionURL(16.04,120.33));assert.strictEqual(url.origin,"https://www.google.com");
 assert.strictEqual(url.searchParams.get("destination"),"16.04,120.33");assert(!url.searchParams.has("origin")&&!url.searchParams.has("key"));
});
check("invalid destination",()=>assert.strictEqual(core.directionURL(16,Infinity),null));
const rows=[{branch_id:"one",bank_id:"A",bank_name:"Alpha",branch_name:"North",address:"Test Avenue",locality:"Dagupan",locality_id:"L1",latitude:0,longitude:0,aliases:["Approved Alias"]},
 {branch_id:"two",bank_id:"A",bank_name:"Alpha",branch_name:"South",address:"Other Street",locality:"Dagupan",locality_id:"L1",latitude:.005,longitude:0,aliases:[]},
 {branch_id:"three",bank_id:"B",bank_name:"Beta",branch_name:"Far",address:"Distant Street",locality:"Urdaneta",locality_id:"L2",latitude:.05,longitude:0,aliases:[]}];
const defaults={mode:"current",q:"",bank:"",locality:"",radius:"",sort:"nearest"},position={latitude:0,longitude:0};
check("nearest numeric",()=>assert.deepStrictEqual(core.select(rows,defaults,position).map(r=>r.branch_id),["one","two","three"]));
check("farthest numeric",()=>assert.deepStrictEqual(core.select(rows,{...defaults,sort:"farthest"},position).map(r=>r.branch_id),["three","two","one"]));
check("raw radius",()=>assert.deepStrictEqual(core.select(rows,{...defaults,radius:"1"},position).map(r=>r.branch_id),["one","two"]));
check("multiple branches per bank",()=>assert.strictEqual(core.select(rows,{...defaults,bank:"A"},position).length,2));
check("locality and radius combined",()=>assert.strictEqual(core.select(rows,{...defaults,locality:"L2",radius:"1"},position).length,0));
check("case partial address",()=>assert.strictEqual(core.select(rows,{...defaults,q:"aVeN"},position).length,1));
check("approved alias",()=>assert.strictEqual(core.select(rows,{...defaults,q:"approved alias"},position).length,1));
check("manual no origin distance",()=>{const r=core.select(rows,{...defaults,mode:"manual",locality:"L1",radius:"1"},{latitude:89,longitude:179});assert.strictEqual(r.length,2);assert(r.every(x=>x.distance===null));});
check("manual requires locality",()=>assert.strictEqual(core.select(rows,{...defaults,mode:"manual"},position).length,0));
check("alphabetical descending",()=>assert.strictEqual(core.select(rows,{...defaults,sort:"za"},position)[0].bank_name,"Beta"));
check("source never stores distances",()=>{core.select(rows,defaults,position);assert(rows.every(r=>!Object.hasOwn(r,"distance")));});
check("refresh changes order",()=>assert.strictEqual(core.select(rows,defaults,{latitude:.05,longitude:0})[0].branch_id,"three"));
process.stdout.write(JSON.stringify({passed:Object.values(checks).filter(Boolean).length,failed:Object.values(checks).filter(v=>!v).length,checks},null,2));
process.exitCode=Object.values(checks).every(Boolean)?0:1;
