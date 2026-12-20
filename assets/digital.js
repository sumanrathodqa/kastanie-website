(() => {
  const copy = document.querySelector('[data-copy-email]');
  if(copy) copy.addEventListener('click', async () => {
    const status = document.querySelector('[data-copy-status]');
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText('hallo@kastanie.wien');
      else {
        const area = document.createElement('textarea');
        area.value='hallo@kastanie.wien'; area.style.position='fixed'; area.style.opacity='0';
        document.body.append(area); area.select(); const success=document.execCommand('copy'); area.remove();
        if(!success) throw new Error('copy failed');
      }
      status.textContent=copy.dataset.success;
    } catch { status.textContent=copy.dataset.failure; }
  });
  const form=document.querySelector('[data-filters]');
  if(!form) return;
  const search=form.querySelector('#plant-search'), light=form.querySelector('#light'), water=form.querySelector('#water'), pet=form.querySelector('#pet');
  const cards=[...document.querySelectorAll('.plant-card')], result=document.querySelector('[data-count]'), empty=document.querySelector('[data-empty]');
  const normalise=s=>s.toLocaleLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
  function filter(){
    const q=normalise(search.value); let n=0;
    for(const card of cards){
      const visible=(!q||normalise(card.dataset.search).includes(q))&&(!light.value||card.dataset.light.split(' ').includes(light.value))&&(!water.value||card.dataset.water===water.value)&&(!pet.checked||card.dataset.pet==='true');
      card.hidden=!visible;
      if(visible) n++;
    }
    result.textContent=n;
    empty.hidden=n!==0;
  }
  form.addEventListener('input',filter);
  form.addEventListener('change',filter);
  form.addEventListener('submit',e=>e.preventDefault());
  form.addEventListener('reset',()=>setTimeout(filter,0));
  const params=new URLSearchParams(location.search);
  if(['low','indirect','sunny'].includes(params.get('light'))) light.value=params.get('light');
  filter();
})();
