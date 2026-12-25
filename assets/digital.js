/* All eligibility tokens are derived at validated build time, never from legacy petSafety. */
const KastaniePetFilters=(()=>{
  const tokens=s=>String(s||'').trim().split(/\s+/).filter(Boolean);
  function allEligible(eligible,selected){
    const set=new Set(tokens(eligible));
    return selected.every(p=>set.has(p));
  }
  function matches(card,query,light,difficulty,selected,water=""){
    const normalise=s=>String(s||'').toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
    return (!query||normalise(card.search).includes(normalise(query)))&&(!light||tokens(card.light).includes(light))&&(!difficulty||card.difficulty===difficulty)&&(!water||card.water===water)&&allEligible(card.petEligible,selected);
  }
  function selectedCategories(selected){return [...new Set(selected.map(p=>p.split(':')[0]))];}
  function strictest(rows,selected,unknownLabel){
    const categories=selectedCategories(selected);
    let candidates=rows.filter(r=>!categories.length||categories.includes(r.animal));
    if(categories.some(a=>!candidates.some(r=>r.animal===a)))return unknownLabel;
    return candidates.reduce((max,r)=>!max||r.rank>max.rank?r:max,null)?.label||unknownLabel;
  }
  function withPets(href,selection){
    // Local static HTML navigation, including file:// pages. Never touch external evidence links.
    if(!/^[a-zA-Z0-9][a-zA-Z0-9_.-]*\.html(?:[?#]|$)/.test(href))return href;
    const [base,hash]=href.split('#',2);
    const [path,query]=base.split('?',2);
    const params=new URLSearchParams(query||'');params.delete('pet');
    for(const pet of selection)params.append('pet',pet);
    const q=params.toString();return path+(q?'?'+q:'')+(hash?'#'+hash:'');
  }
  return {tokens,allEligible,matches,selectedCategories,strictest,withPets};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=KastaniePetFilters;
if(typeof document!=='undefined')(()=>{
  const copy = document.querySelector('[data-copy-email]');
  if(copy) copy.addEventListener('click', async () => {
    const status = document.querySelector('[data-copy-status]');
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText('hallo@kastanie.wien');
      else {
        const area = document.createElement('textarea');
        area.value='hallo@kastanie.wien';area.style.position='fixed';area.style.opacity='0';
        document.body.append(area);area.select();const success=document.execCommand('copy');area.remove();if(!success)throw new Error('copy failed');
      }
      status.textContent=copy.dataset.success;
    } catch { status.textContent=copy.dataset.failure; }
  });
  const api=KastaniePetFilters;
  const form=document.querySelector('[data-filters]');
  const checkboxes=[...document.querySelectorAll('[data-pet-select]')];
  const cards=[...document.querySelectorAll('.plant-card')];
  const params=new URLSearchParams(location.search);
  const known=new Set(api.tokens(document.body.dataset.petOptions));
  // An unsupported token in a linked selection excludes all matches until reset; never silently drop it.
  let unknown=params.getAll('pet').filter(p=>!known.has(p));
  let selected=[...new Set(params.getAll('pet'))];
  for(const checkbox of checkboxes){
    checkbox.disabled=false;checkbox.checked=selected.includes(checkbox.value);
    if(checkbox.checked&&checkbox.closest('details'))checkbox.closest('details').open=true;
  }
  const light=form?.querySelector('#light'), search=form?.querySelector('#plant-search'), difficulty=form?.querySelector('#difficulty'), water=form?.querySelector('#water');
  if(light&&['low','indirect','sunny'].includes(params.get('light')))light.value=params.get('light');
  const profile=document.querySelector('[data-profile-eligible]');
  const links=[...document.querySelectorAll('a[href]')].map(a=>[a,a.getAttribute('href')]);
  function render(){
    if(checkboxes.length)selected=[...new Set([...checkboxes.filter(el=>el.checked).map(el=>el.value),...unknown])];
    let count=0;
    for(const card of cards){
      if(form)card.hidden=!api.matches(card.dataset,search.value,light.value,difficulty.value,selected,water?.value||'');
      else if(profile&&selected.length)card.hidden=!api.allEligible(card.dataset.petEligible,selected);
      else card.hidden=false;
      if(!card.hidden)count++;
    }
    const result=document.querySelector('[data-count]'),empty=document.querySelector('[data-empty]');
    if(result)result.textContent=count;
    if(empty){empty.hidden=count!==0;empty.textContent=selected.length?empty.dataset.pets:empty.dataset.general;}
    for(const [a,href] of links)a.setAttribute('href',api.withPets(href,selected));
    if(profile){
      const combined=profile.querySelector('[data-profile-result]');
      combined.textContent=selected.length?(api.allEligible(profile.dataset.profileEligible,selected)?combined.dataset.pass:combined.dataset.fail):combined.dataset.none;
      for(const row of profile.querySelectorAll('[data-assessment-token]')){
        const isSelected=selected.includes(row.dataset.assessmentToken);
        row.classList.toggle('selected-assessment',isSelected);
        if(isSelected&&row.closest('details'))row.closest('details').open=true;
      }
    }
    const categories=api.selectedCategories(selected);
    for(const topic of document.querySelectorAll('[data-precaution-topic]')){
      const rows=[...topic.querySelectorAll('[data-precaution-animal]')];
      const gates=rows.map(row=>({animal:row.dataset.precautionAnimal,rank:Number(row.dataset.gateRank),label:row.dataset.gateLabel}));
      topic.querySelector('[data-combined-gate]').textContent=api.strictest(gates,selected,topic.dataset.unknownGate);
      for(const row of rows)row.hidden=categories.length>0&&!categories.includes(row.dataset.precautionAnimal);
    }
    try{
      const current=new URL(location.href);current.searchParams.delete('pet');
      for(const pet of selected)current.searchParams.append('pet',pet);
      if(current.href!==location.href)history.replaceState(null,'',current.href);
    }catch{} // file:// restrictions do not block filters or link propagation
  }
  if(form){
    form.addEventListener('input',render);form.addEventListener('change',render);
    form.addEventListener('submit',e=>e.preventDefault());
    form.addEventListener('reset',()=>{unknown=[];setTimeout(render,0);});
  }else for(const c of checkboxes)c.addEventListener('change',()=>{unknown=[];render();});
  render();
})();
