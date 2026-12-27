import {grow,rules} from 'threejs-tree-gen';
import {MeshoptSimplifier as simplifier} from 'meshoptimizer';
import {writeFileSync} from 'node:fs';
await simplifier.ready;
const models=[];
for (const [n,species] of ['English Oak','Silver Birch','Scots Pine','Norway Spruce'].entries()){
 const {wood,foliage}=grow(rules({species,height:8,seed:825+n,detail:'balanced'}));
 const pos=wood.attributes.position.array;
 const map=simplifier.generatePositionRemap(pos,3);
 const [ids]=simplifier.simplify(Uint32Array.from(wood.index.array,i=>map[i]),pos,3,1950,0.06,['Prune','Permissive']);
 const vertices=[],faces=[],used=new Map(), cells=new Map();
 function index(i){
   if(!used.has(i)){
     used.set(i,vertices.length);
     vertices.push([pos[3*i],-pos[3*i+2],pos[3*i+1]]);
   }
   return used.get(i);
 }
 for(let k=0;k<ids.length;k+=3)faces.push([index(ids[k]),index(ids[k+1]),index(ids[k+2])]);
 // Preserve each crown silhouette by pooling nearby foliage into small volumetric clusters.
 const coord=foliage.attributes.position.array, scale=n<2?1.18:.94;
 for(let k=0;k<coord.length;k+=3){
   const point=[coord[k],-coord[k+2],coord[k+1]], key=point.map(a=>Math.floor(a/scale)).join(',');
   if(!cells.has(key)) cells.set(key,[0,0,0,0]);
   const c=cells.get(key);
   for(let j=0;j<3;j++)c[j]+=point[j];
   c[3]++;
 }
 const clusters=[];
 for(const [x,y,z,m] of cells.values())if(m>25)clusters.push([x/m,y/m,z/m,scale*Math.min(.86,.39+Math.sqrt(m)/55)]);
 console.log(species,faces.length,clusters.length);
 models.push({species,vertices,faces,clusters});
}
writeFileSync('.cache/trees.json',JSON.stringify(models));
