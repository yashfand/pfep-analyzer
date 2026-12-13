// Independent synthetic bicycle factory. Run with Node.js.
function build(){
 const files={}
 function table(name,columns){
   const rows=[columns.split(' ')]
   files[name+'.csv']=rows
   return rows
 }
 const bom=table('inputs/bom','assembly part quantity')
 const routes=table('inputs/routing','assembly center')
 const map=table('inputs/mapping','center station')
 const master=table('inputs/parts','part description demand')
 const warehouse=table('inputs/warehouse','part station method bin capacity')
 const kits=table('inputs/kits','part station kit bin')
 const bins=table('inputs/bins','bin station')
 const old=table('inputs/history','part station proposal')
 const methods=['KANBAN','KITTING','DESBIN','DIRECT']
 for(let c=0;c<16;c++){
   map.push(['W'+c,'S'+c])
   for(const prefix of ['A','B','Z']){
     routes.push([prefix+c,'W'+c])
     master.push([prefix+c,'Frame',prefix==='Z'?0:100])
   }
 }
 routes.push(['X','WX'])
 master.push(['X','Accessory',100])
 let n=0
 for(let i=0;i<16000;i++){
   const id='F'+i
   master.push([id,['Grip','Brake','Seat','Pedal','Hub'][i%5],i%500+10])
   if(i<1400||i>=15400)bom.push(['X',id,1])
   if(i>=15400)continue
   if(i<20)bom.push(['B'+i%16,id,1])
   if(i<120)bom.push(['Z'+i%16,id,2])
   for(let j=0;j<=Number(i<5000);j++){
     const c=(i+j)%16,s='S'+c,m=methods[n++%4]
     bom.push(['A'+c,id,1+i%6])
     const ready=(i*47+j*13)%100<44
     if(!ready){
       old.push([id,s,m])
       if(n%7)continue
     }
     const b=ready?'R'+n:''
     if(b)bins.push([b,n%101?s:'SX'])
     if(m==='KITTING')kits.push([id,s,'K'+c,b])
     else warehouse.push([id,s,m,b,5+n%26])
   }
 }
 for(let i=0;i<24;i++)warehouse.push(['Spare'+i,'S0','DIRECT','',1])
 const idx=(rows,k=1)=>new Map(rows.slice(1).map(r=>[r[0],r[k]]))
 const demand=idx(master,2),wc=idx(routes),stations=idx(map),ref=idx(bins)
 const plans=new Map(),sap=new Set(),seen=new Set(),parts=new Set()
 const proposals=new Map(old.slice(1).map(([p,s,m])=>[p+'/'+s,m]))
 for(const [p,s,m,b] of warehouse.slice(1)){plans.set(p+'/'+s,[m,b]);sap.add(p)}
 for(const [p,s,k,b] of kits.slice(1))plans.set(p+'/'+s,['KITTING',b])
 const tabs=['SAP EWM PFEP','Updated PFEP data','Active PFEP','Unmapped WorkCenters','Parent Overflow','KANBAN Discrepancies','DESBIN Discrepancies','KITTING Discrepancies','JDE_PS Discrepancies']
 const out=tabs.map(t=>table('outputs/'+t,'part parent station method bin history status'))
 for(const [a,p] of bom.slice(1)){
   const s=stations.get(wc.get(a))||'',key=p+'/'+s
   const [m,b]=plans.get(key)||['','']
   const status=!s?'Unmapped':!m?'No plan':!b?'No bin':ref.get(b)!==s?'Conflict':'Ready'
   const row=[p,a,s,m,b,proposals.get(key)||'',status]
   parts.add(p)
   if(sap.has(p))out[0].push(row)
   out[1].push(row)
   if(demand.get(a)>0&&demand.get(p)>0)out[2].push(row)
   if(!s)out[3].push(row)
   if(seen.has(key))out[4].push(row)
   seen.add(key)
   if(status!=='Ready'&&m&&m!=='DIRECT')out[tabs.indexOf(m+' Discrepancies')].push(row)
   if(status==='Conflict')out[8].push(row)
 }
 const orphans=table('outputs/SAP Not In PFEP','part station method bin capacity')
 for(const r of warehouse.slice(1))if(!parts.has(r[0]))orphans.push(r)
 const result={},counts={}
 for(const [file,rows] of Object.entries(files)){
   counts[file]=rows.length-1
   result[file]=rows.map(row=>row.join(',')).join('\n')+'\n'
 }
 result['counts.json']=JSON.stringify(counts,null,2)
 return result
}

const fs=require('node:fs'),path=require('node:path')
for(const [name,text] of Object.entries(build())){
 const file=path.join(__dirname,name)
 if(process.argv.includes('--verify')){
   if(fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n')!==text)throw Error(name)
 }else{
   fs.mkdirSync(path.dirname(file),{recursive:true})
   fs.writeFileSync(file,text)
 }
}
console.log('Synthetic dataset complete')
