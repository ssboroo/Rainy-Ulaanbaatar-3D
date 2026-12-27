const fs=require('node:fs'), validator=require('gltf-validator');
(async()=>{
 for(const name of process.argv.slice(2)){
 const report=await validator.validateBytes(new Uint8Array(fs.readFileSync(name)),{uri:name,maxIssues:5000});
 const {numErrors,numWarnings,messages}=report.issues;
 console.log(name,{numErrors,numWarnings},[...new Set(messages.map(x=>x.code))]);
 fs.writeFileSync(name+'.report.json',JSON.stringify(report,null,2));
 if(numErrors)process.exitCode=1;
 }
})().catch(err=>{console.error(err);process.exitCode=1});
