/* Dependency-free unit test of browser filter logic with mocked controls and card nodes. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const plants=JSON.parse(fs.readFileSync(path.join(root,'content/plants.json'),'utf8'));
const script=fs.readFileSync(path.join(root,'assets/digital.js'),'utf8');
for(const lang of ['en','de']){
 const fields={'#plant-search':{value:''},'#light':{value:''},'#water':{value:''},'#pet':{checked:false}};
 const handlers={};
 const form={querySelector:k=>fields[k],addEventListener:(k,fn)=>handlers[k]=fn};
 const cards=plants.map(p=>({hidden:false,dataset:{search:[p.en.name,p.de.name,p.botanical,...p.synonyms].join(' '),light:p.light.join(' '),water:p.water,pet:String(p.petSafe)}}));
 const count={textContent:0},empty={hidden:true};
 const document={querySelector:k=>({'[data-filters]':form,'[data-count]':count,'[data-empty]':empty}[k]||null),querySelectorAll:()=>cards};
 vm.runInNewContext(script,{document,URLSearchParams,location:{search:''},setTimeout:f=>f()});
 assert.equal(count.textContent,5);
 fields['#light'].value='low';handlers.input();assert.equal(count.textContent,3);
 fields['#water'].value='dry';handlers.change();assert.equal(count.textContent,2);
 fields['#pet'].checked=true;handlers.change();assert.equal(count.textContent,0);assert.equal(empty.hidden,false);
 fields['#light'].value='';fields['#water'].value='';fields['#pet'].checked=false;handlers.reset();assert.equal(count.textContent,5);
 fields['#plant-search'].value=lang==='en'?'ZZ plant':'glucksfeder';handlers.input();assert.equal(count.textContent,1);
 assert.equal(cards.find(c=>!c.hidden).dataset.search.includes('Zamioculcas'),true);
}
console.log('PASS: filters, combined conditions, zero results, reset and accented name search.');
