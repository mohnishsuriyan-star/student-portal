document.addEventListener('DOMContentLoaded', () => {
  AOS.init({ duration: 650, once: true, offset: 30 });
  const toggle = document.querySelector('.theme-toggle');
  if (localStorage.theme === 'dark') document.body.classList.add('dark');
  toggle?.addEventListener('click', () => { document.body.classList.toggle('dark'); localStorage.theme = document.body.classList.contains('dark') ? 'dark' : 'light'; });
  const search = (input, items) => input?.addEventListener('input', () => { const q=input.value.toLowerCase(); document.querySelectorAll(items).forEach(x => x.style.display=x.innerText.toLowerCase().includes(q) ? '' : 'none'); });
  search(document.querySelector('#eventSearch'), '.event-item'); search(document.querySelector('#facultySearch'), '.faculty-item');
  document.querySelectorAll('.filter').forEach(button => button.addEventListener('click', () => { document.querySelectorAll('.filter').forEach(x=>x.classList.remove('active')); button.classList.add('active'); document.querySelectorAll('.event-item').forEach(item => item.style.display=(button.dataset.filter==='all'||item.dataset.category===button.dataset.filter)?'':'none'); }));
  const form=document.querySelector('#chatForm');
  form?.addEventListener('submit', async e => { e.preventDefault(); const input=document.querySelector('#chatInput'), box=document.querySelector('#chatMessages'), message=input.value.trim(); if(!message)return; box.insertAdjacentHTML('beforeend', `<div class="message user"></div>`); box.lastElementChild.textContent=message; input.value=''; box.insertAdjacentHTML('beforeend','<div class="message assistant typing">Sara is thinking…</div>'); box.scrollTop=box.scrollHeight; try { const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})}); const data=await res.json(); box.lastElementChild.classList.remove('typing'); box.lastElementChild.textContent=data.reply||'I could not answer that right now.'; } catch { box.lastElementChild.textContent='Connection issue — please try again.'; } box.scrollTop=box.scrollHeight; });
  document.querySelectorAll('.prompt').forEach(p=>p.addEventListener('click',()=>{document.querySelector('#chatInput').value=p.textContent;form.requestSubmit();}));
});
