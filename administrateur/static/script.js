
/* ═══════════════════════════════════════════
   DATA
═══════════════════════════════════════════ */
let MESSAGES = [
  {id:1,nome:"John Doe",email:"john@example.com",subject:"Demande d'information",body:"Bonjour, je souhaite en savoir plus sur vos formations disponibles pour le prochain trimestre.",date:"2025-12-04 09:20",read:false,attachment:null},
  {id:2,nome:"Aissatou Camara",email:"aissatou@example.com",subject:"Inscription formation GRH",body:"Bonjour, je souhaite m'inscrire à la formation en Gestion des Ressources Humaines. Pourriez-vous me préciser les modalités ?",date:"2025-12-03 14:05",read:true,attachment:null},
  {id:3,nome:"Ousmane Barry",email:"ousmane@example.com",subject:"Proposition de partenariat",body:"Bonjour, nous représentons une entreprise souhaitant établir un partenariat B2B avec votre plateforme. Merci de nous contacter.",date:"2025-11-28 10:12",read:false,attachment:{name:"proposal.pdf",url:"#"}},
  {id:4,nome:"Mariame Bah",email:"mariame@example.com",subject:"Bug sur la plateforme",body:"Bonjour, je rencontre un problème lors de ma connexion depuis ce matin. Le mot de passe ne fonctionne plus.",date:"2025-11-27 08:55",read:false,attachment:null},
  {id:5,nome:"Ibrahima Sow",email:"ibrahima@example.com",subject:"Demande de facture",body:"Bonjour, suite à mon inscription, je n'ai pas reçu ma facture. Pouvez-vous me la renvoyer ?",date:"2025-11-25 16:30",read:true,attachment:null},
];

let OFFRES = [
  {id:1,title:"Développeur Full Stack",company:"TechGuinée",location:"Conakry",status:"active",date:"2025-12-01"},
  {id:2,title:"Responsable RH",company:"K-OZONE",location:"Conakry",status:"active",date:"2025-11-28"},
  {id:3,title:"Comptable Senior",company:"Banque BOA",location:"Conakry",status:"pending",date:"2025-11-20"},
  {id:4,title:"Ingénieur Réseau",company:"Orange Guinée",location:"Conakry",status:"active",date:"2025-11-15"},
  {id:5,title:"Chargé de communication",company:"MediaGuinée",location:"Kindia",status:"closed",date:"2025-11-10"},
  {id:6,title:"Analyste financier",company:"Ecobank",location:"Conakry",status:"active",date:"2025-11-08"},
  {id:7,title:"Chef de projet IT",company:"Sotelgui",location:"Conakry",status:"active",date:"2025-11-05"},
  {id:8,title:"Stagiaire Marketing",company:"K-OZONE",location:"Conakry",status:"active",date:"2025-11-01"},
];

let FORMATIONS = [
  {id:1,title:"Python & Intelligence Artificielle",cat:"Technologie",dur:"3 mois",price:"1 500 000 GNF",desc:"Apprenez Python, NumPy, Pandas et les bases du Machine Learning.",students:24},
  {id:2,title:"Gestion des Ressources Humaines",cat:"Gestion",dur:"2 mois",price:"800 000 GNF",desc:"Formation complète en GRH : recrutement, gestion des paies, droit du travail.",students:18},
  {id:3,title:"Développement Web React",cat:"Technologie",dur:"4 mois",price:"1 200 000 GNF",desc:"Créez des applications web modernes avec React, Node.js et MongoDB.",students:31},
  {id:4,title:"Anglais des Affaires",cat:"Langues",dur:"6 mois",price:"600 000 GNF",desc:"Perfectionnez votre anglais pour les réunions, emails et négociations professionnelles.",students:12},
  {id:5,title:"Comptabilité & Finance",cat:"Gestion",dur:"3 mois",price:"900 000 GNF",desc:"Maîtrisez les outils comptables : bilan, compte de résultat, trésorerie.",students:9},
  {id:6,title:"Cybersécurité",cat:"Technologie",dur:"2 mois",price:"1 100 000 GNF",desc:"Protégez les systèmes d'information contre les cyberattaques.",students:15},
];

let ACTUS = [
  {id:1,title:"K-OZONE ouvre un bureau à Kindia",cat:"Annonce",date:"2025-12-04",status:"published"},
  {id:2,title:"Partenariat avec l'USAID pour la formation professionnelle",cat:"Partenariat",date:"2025-11-30",status:"published"},
  {id:3,title:"Forum de l'emploi K-OZONE 2025 : bilan positif",cat:"Événement",date:"2025-11-20",status:"published"},
  {id:4,title:"Nouvelle fonctionnalité : candidature en un clic",cat:"Annonce",date:"2025-11-10",status:"draft"},
];

let USERS = [
  {id:1,name:"Fatoumata Diallo",email:"fatoumata@gmail.com",role:"user",date:"2025-12-04",status:"active"},
  {id:2,name:"Mamadou Kouyaté",email:"mamadou@gmail.com",role:"recruteur",date:"2025-11-28",status:"active"},
  {id:3,name:"Kadiatou Baldé",email:"kadiabalde@gmail.com",role:"user",date:"2025-11-20",status:"active"},
  {id:4,name:"Alpha Condé",email:"alphac@pro.com",role:"recruteur",date:"2025-11-15",status:"inactive"},
  {id:5,name:"Admin K-OZONE",email:"admin@k-ozone.com",role:"admin",date:"2025-01-01",status:"active"},
  {id:6,name:"Ibrahima Barry",email:"ibrahima.b@email.com",role:"user",date:"2025-10-10",status:"active"},
  {id:7,name:"Mariama Sylla",email:"mariama.s@email.com",role:"user",date:"2025-09-18",status:"active"},
];

/* ═══════════════════════════════════════════
   NAVIGATION
═══════════════════════════════════════════ */
const pageTitles = {
  dashboard:"Tableau de bord",offres:"Offres d'emploi",
  formations:"Formations",actualites:"Actualités",
  utilisateurs:"Utilisateurs",messagerie:"Messagerie",
  parametres:"Paramètres"
};

function navigate(name){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));
  document.querySelectorAll('.nav-link').forEach(l=>l.classList.remove('active'));
  const page = document.getElementById('page-'+name);
  if(page) page.classList.add('active');
  const link = document.querySelector(`[data-page="${name}"]`);
  if(link) link.classList.add('active');
  document.getElementById('currentPageName').textContent = pageTitles[name]||name;
  closeSidebarMobile();
  // lazy render
  if(name==='messagerie') renderMessages();
  if(name==='offres') renderOffres();
  if(name==='formations') renderFormations();
  if(name==='actualites') renderActus();
  if(name==='utilisateurs') renderUsers();
  if(name==='dashboard') updateDashboard();
}

document.querySelectorAll('.nav-link[data-page]').forEach(btn=>{
  btn.addEventListener('click',()=>navigate(btn.dataset.page));
});

/* ═══════════════════════════════════════════
   SIDEBAR
═══════════════════════════════════════════ */
const sidebar = document.getElementById('sidebar');
const main = document.getElementById('main');
const overlay = document.getElementById('overlay');
let sidebarCollapsed = false;

function isMobile(){ return window.innerWidth < 992; }

document.getElementById('menuToggle').addEventListener('click',()=>{
  if(isMobile()){
    sidebar.classList.toggle('open');
    overlay.classList.toggle('open');
  } else {
    sidebarCollapsed = !sidebarCollapsed;
    sidebar.classList.toggle('collapsed',sidebarCollapsed);
    main.classList.toggle('collapsed',sidebarCollapsed);
  }
});

overlay.addEventListener('click',closeSidebarMobile);
function closeSidebarMobile(){
  if(isMobile()){
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
  }
}

window.addEventListener('resize',()=>{
  if(!isMobile()){
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
  }
});

document.addEventListener('keydown',(e)=>{
  if(e.key==='Escape'){
    document.querySelectorAll('.modal-overlay.open').forEach(m=>m.classList.remove('open'));
    closeSidebarMobile();
    closeAvatarMenu();
  }
});

/* ═══════════════════════════════════════════
   AVATAR MENU
═══════════════════════════════════════════ */
document.getElementById('avatarBtn').addEventListener('click',(e)=>{
  e.stopPropagation();
  const m = document.getElementById('avatarMenu');
  m.style.display = m.style.display==='block' ? 'none' : 'block';
});
document.addEventListener('click',closeAvatarMenu);
function closeAvatarMenu(){ document.getElementById('avatarMenu').style.display='none'; }

/* ═══════════════════════════════════════════
   MODALS
═══════════════════════════════════════════ */
function openModal(id){
  document.getElementById(id).classList.add('open');
}
function closeModal(id){
  document.getElementById(id).classList.remove('open');
}
document.querySelectorAll('.modal-overlay').forEach(m=>{
  m.addEventListener('click',(e)=>{
    if(e.target===m) m.classList.remove('open');
  });
});

/* ═══════════════════════════════════════════
   TOAST
═══════════════════════════════════════════ */
function showToast(msg, type='primary'){
  const c = document.getElementById('toastContainer');
  const t = document.createElement('div');
  const icon = type==='success'?'bi-check-circle-fill':type==='danger'?'bi-x-circle-fill':'bi-info-circle-fill';
  const col = type==='success'?'var(--success)':type==='danger'?'var(--danger)':'var(--primary)';
  t.className = `toast ${type}`;
  t.innerHTML = `<i class="bi ${icon}" style="color:${col};font-size:1rem;"></i>${msg}`;
  c.appendChild(t);
  setTimeout(()=>{ t.style.opacity='0'; t.style.transform='translateX(20px)'; t.style.transition='.3s'; setTimeout(()=>t.remove(),300); }, 2800);
}

/* ═══════════════════════════════════════════
   MESSAGES
═══════════════════════════════════════════ */
let msgState = {query:'',status:'',order:'recent',page:1,pageSize:10,currentId:null};

function escHtml(s){ return (s+'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

function applyMsgFilters(){
  msgState.query = document.getElementById('msgSearch').value;
  msgState.status = document.getElementById('msgStatus').value;
  msgState.order = document.getElementById('msgOrder').value;
  msgState.page = 1;
  renderMessages();
}

function renderMessages(){
  let list = MESSAGES.filter(m=>{
    const q = msgState.query.toLowerCase().trim();
    if(q && !(m.nome.toLowerCase().includes(q)||m.email.toLowerCase().includes(q)||m.subject.toLowerCase().includes(q)||m.body.toLowerCase().includes(q))) return false;
    if(msgState.status==='nonlu' && m.read) return false;
    if(msgState.status==='lu' && !m.read) return false;
    return true;
  });
  list.sort((a,b)=>{
    const da=new Date(a.date),db=new Date(b.date);
    return msgState.order==='recent'?db-da:da-db;
  });
  const total=list.length, ps=msgState.pageSize;
  const pc=Math.max(1,Math.ceil(total/ps));
  if(msgState.page>pc) msgState.page=pc;
  const items=list.slice((msgState.page-1)*ps, msgState.page*ps);

  const tbody = document.getElementById('messagesTbody');
  tbody.innerHTML='';
  if(items.length===0){
    tbody.innerHTML=`<tr><td colspan="5"><div class="empty-state"><i class="bi bi-inbox"></i><p>Aucun message trouvé</p></div></td></tr>`;
  } else {
    items.forEach(m=>{
      const tr = document.createElement('tr');
      tr.className='msg-row'+(m.read?'':' msg-unread');
      tr.innerHTML=`
        <td><span class="badge ${m.read?'badge-read':'badge-unread'}">${m.read?'Lu':'Non lu'}</span></td>
        <td><div style="font-weight:${m.read?'500':'700'}">${escHtml(m.nome)}</div><div style="font-size:.76rem;color:var(--muted)">${escHtml(m.email)}</div></td>
        <td><div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:260px;">${escHtml(m.subject)}</div>${m.attachment?'<div style="font-size:.72rem;color:var(--primary);margin-top:2px"><i class="bi bi-paperclip"></i> '+escHtml(m.attachment.name)+'</div>':''}</td>
        <td style="font-size:.82rem;color:var(--muted);white-space:nowrap">${m.date}</td>
        <td><div class="action-group">
          <button class="btn-icon primary" title="Voir"><i class="bi bi-eye"></i></button>
          <button class="btn-icon success" title="Répondre"><i class="bi bi-reply"></i></button>
          <button class="btn-icon danger" title="Supprimer"><i class="bi bi-trash"></i></button>
        </div></td>
      `;
      tr.querySelector('.btn-icon.primary').addEventListener('click',(e)=>{e.stopPropagation();openViewModal(m.id);});
      tr.querySelector('.btn-icon.success').addEventListener('click',(e)=>{e.stopPropagation();openReplyModal(m.id);});
      tr.querySelector('.btn-icon.danger').addEventListener('click',(e)=>{
        e.stopPropagation();
        if(confirm('Supprimer ce message ?')){ MESSAGES=MESSAGES.filter(x=>x.id!==m.id);renderMessages();showToast('Message supprimé','danger'); }
      });
      tr.addEventListener('click',()=>openViewModal(m.id));
      tbody.appendChild(tr);
    });
  }

  document.getElementById('msgTotalCount').textContent=total;
  // pager
  const pager=document.getElementById('msgPager');
  pager.innerHTML='';
  const prevBtn = document.createElement('button');
  prevBtn.className='pager-btn'; prevBtn.innerHTML='<i class="bi bi-chevron-left"></i>';
  prevBtn.disabled=msgState.page===1;
  prevBtn.onclick=()=>{if(msgState.page>1){msgState.page--;renderMessages();}};
  pager.appendChild(prevBtn);
  for(let i=1;i<=pc;i++){
    const b=document.createElement('button');
    b.className='pager-btn'+(i===msgState.page?' active':'');
    b.textContent=i;
    b.onclick=(()=>{const p=i;return()=>{msgState.page=p;renderMessages();}})();
    pager.appendChild(b);
  }
  const nextBtn=document.createElement('button');
  nextBtn.className='pager-btn'; nextBtn.innerHTML='<i class="bi bi-chevron-right"></i>';
  nextBtn.disabled=msgState.page===pc;
  nextBtn.onclick=()=>{if(msgState.page<pc){msgState.page++;renderMessages();}};
  pager.appendChild(nextBtn);

  // stats
  const unread=MESSAGES.filter(x=>!x.read).length;
  const read=MESSAGES.filter(x=>x.read).length;
  const ts=document.getElementById('msgTotalStat');if(ts)ts.textContent=MESSAGES.length;
  const us=document.getElementById('msgUnreadStat');if(us)us.textContent=unread;
  const rs=document.getElementById('msgReadStat');if(rs)rs.textContent=read;
  // notif badge
  const nb=document.getElementById('notifBadge');
  if(unread>0){nb.style.display='inline-flex';nb.textContent=unread;}else{nb.style.display='none';}
  const bm=document.getElementById('badgeMsgs');
  if(bm){bm.textContent=unread;bm.style.display=unread>0?'':'none';}
}

function openViewModal(id){
  const m=MESSAGES.find(x=>x.id===id);
  if(!m) return;
  if(!m.read){ m.read=true; renderMessages(); }
  document.getElementById('viewSubject').innerHTML=`<i class="bi bi-envelope-open" style="color:var(--primary);margin-right:6px;"></i>${escHtml(m.subject)}`;
  document.getElementById('viewFrom').textContent=m.nome;
  document.getElementById('viewEmail').textContent=m.email;
  document.getElementById('viewDate').textContent=m.date;
  document.getElementById('viewBody').textContent=m.body;
  document.getElementById('viewAttach').innerHTML=m.attachment?`<a href="${m.attachment.url}" style="color:var(--primary);font-size:.85rem;"><i class="bi bi-paperclip me-1"></i>${escHtml(m.attachment.name)}</a>`:'<span style="color:var(--muted)">Aucune</span>';
  document.getElementById('btnMarkUnread').style.display='';
  msgState.currentId=id;
  openModal('modalView');
}

function openReplyModal(id){
  const m=MESSAGES.find(x=>x.id===id);
  if(!m) return;
  document.getElementById('reply_to').value=m.email;
  document.getElementById('reply_subject').value='Re: '+m.subject;
  document.getElementById('reply_body').value=`Bonjour ${m.nome},\n\n`;
  openModal('modalReply');
}

function openReplyFromView(){
  const id=msgState.currentId;
  closeModal('modalView');
  setTimeout(()=>openReplyModal(id),100);
}

function markUnread(){
  const m=MESSAGES.find(x=>x.id===msgState.currentId);
  if(m){ m.read=false; renderMessages(); }
  closeModal('modalView');
  showToast('Message marqué comme non lu');
}

function sendReply(){
  showToast('Réponse envoyée avec succès !','success');
  closeModal('modalReply');
  document.getElementById('reply_body').value='';
}

function sendPrivate(){
  const n=document.getElementById('priv_name').value;
  const e=document.getElementById('priv_email').value;
  if(!n||!e){ showToast('Veuillez remplir tous les champs requis','danger'); return; }
  showToast(`Message envoyé à ${n} !`,'success');
  closeModal('modalPrivate');
  document.getElementById('priv_name').value='';
  document.getElementById('priv_email').value='';
  document.getElementById('priv_subject').value='';
  document.getElementById('priv_body').value='';
  document.getElementById('privFilePreview').style.display='none';
}

function sendGroup(){
  const s=document.getElementById('grp_subject').value;
  if(!s){ showToast('Veuillez saisir un sujet','danger'); return; }
  showToast('Message général envoyé à tous les utilisateurs !','success');
  closeModal('modalGroup');
  document.getElementById('grp_subject').value='';
  document.getElementById('grp_body').value='';
}

function showPrivFile(input){
  const pv=document.getElementById('privFilePreview');
  if(input.files[0]){ pv.style.display='block'; pv.innerHTML=`<i class="bi bi-paperclip me-1"></i>${input.files[0].name}`; }
  else { pv.style.display='none'; }
}

/* ═══════════════════════════════════════════
   OFFRES
═══════════════════════════════════════════ */
let offresPage=1;
function renderOffres(){
  const q=document.getElementById('offreSearch').value.toLowerCase();
  const s=document.getElementById('offreStatus').value;
  let list=OFFRES.filter(o=>{
    if(q&&!(o.title.toLowerCase().includes(q)||o.company.toLowerCase().includes(q))) return false;
    if(s&&o.status!==s) return false;
    return true;
  });
  const statusMap={active:'<span class="badge badge-active">Actif</span>',pending:'<span class="badge badge-pending">En attente</span>',closed:'<span class="badge" style="background:#f1f5f9;color:#64748b;">Clôturé</span>'};
  const tbody=document.getElementById('offresTbody');
  tbody.innerHTML='';
  list.forEach(o=>{
    const tr=document.createElement('tr');
    tr.innerHTML=`<td style="font-weight:600">${escHtml(o.title)}</td><td>${escHtml(o.company)}</td><td><i class="bi bi-geo-alt" style="color:var(--primary)"></i> ${escHtml(o.location)}</td><td>${statusMap[o.status]||o.status}</td><td style="font-size:.82rem;color:var(--muted)">${o.date}</td><td><div class="action-group"><button class="btn-icon primary" title="Modifier"><i class="bi bi-pencil"></i></button><button class="btn-icon danger" title="Supprimer" onclick="delOffre(${o.id})"><i class="bi bi-trash"></i></button></div></td>`;
    tbody.appendChild(tr);
  });
  if(list.length===0) tbody.innerHTML=`<tr><td colspan="6"><div class="empty-state"><i class="bi bi-briefcase"></i><p>Aucune offre trouvée</p></div></td></tr>`;
  document.getElementById('offreTotal').textContent=list.length;
  document.getElementById('badgeOffres').textContent=OFFRES.filter(o=>o.status==='active').length;
}

function delOffre(id){ if(confirm('Supprimer cette offre ?')){ OFFRES=OFFRES.filter(o=>o.id!==id); renderOffres(); showToast('Offre supprimée','danger'); } }

function addOffre(){
  const t=document.getElementById('off_title').value;
  const c=document.getElementById('off_company').value;
  if(!t||!c){ showToast('Veuillez remplir les champs requis','danger'); return; }
  OFFRES.unshift({id:Date.now(),title:t,company:c,location:document.getElementById('off_loc').value||'Conakry',status:'pending',date:new Date().toISOString().slice(0,10)});
  renderOffres();
  showToast('Offre publiée avec succès !','success');
  closeModal('modalAddOffre');
  ['off_title','off_company','off_loc','off_desc','off_salary'].forEach(id=>{const el=document.getElementById(id);if(el)el.value='';});
}

/* ═══════════════════════════════════════════
   FORMATIONS
═══════════════════════════════════════════ */
function renderFormations(){
  const q=document.getElementById('formSearch').value.toLowerCase();
  const cat=document.getElementById('formCat').value;
  const catMap={tech:'Technologie',gestion:'Gestion',langues:'Langues'};
  let list=FORMATIONS.filter(f=>{
    if(q&&!f.title.toLowerCase().includes(q)) return false;
    if(cat&&f.cat!==catMap[cat]) return false;
    return true;
  });
  const grid=document.getElementById('formationsGrid');
  grid.innerHTML='';
  list.forEach(f=>{
    const card=document.createElement('div');
    card.className='item-card';
    const catColors={Technologie:'blue',Gestion:'amber',Langues:'purple',Finance:'green'};
    const cc=catColors[f.cat]||'blue';
    card.innerHTML=`
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
        <span class="badge badge-${cc==='blue'?'info':cc==='amber'?'pending':cc==='purple'?'info':'active'}" style="font-size:.7rem">${f.cat}</span>
        <div class="action-group"><button class="btn-icon primary" title="Modifier"><i class="bi bi-pencil"></i></button><button class="btn-icon danger" title="Supprimer" onclick="delFormation(${f.id})"><i class="bi bi-trash"></i></button></div>
      </div>
      <div class="item-card-title">${escHtml(f.title)}</div>
      <div class="item-card-meta" style="margin-top:4px">${escHtml(f.desc)}</div>
      <div class="item-card-footer">
        <div style="font-size:.78rem;color:var(--muted)"><i class="bi bi-clock me-1"></i>${f.dur}</div>
        <div style="font-size:.78rem;color:var(--muted)"><i class="bi bi-people me-1"></i>${f.students} apprenants</div>
        <div style="font-size:.78rem;font-weight:700;color:var(--primary)">${f.price}</div>
      </div>
    `;
    grid.appendChild(card);
  });
  if(list.length===0) grid.innerHTML=`<div class="empty-state" style="grid-column:1/-1"><i class="bi bi-mortarboard"></i><p>Aucune formation trouvée</p></div>`;
  document.getElementById('formTotal').textContent=`${list.length} formation(s) affichée(s)`;
}

function delFormation(id){ if(confirm('Supprimer ?')){ FORMATIONS=FORMATIONS.filter(f=>f.id!==id); renderFormations(); showToast('Formation supprimée','danger'); } }

function addFormation(){
  const t=document.getElementById('form_title').value;
  if(!t){ showToast('Veuillez remplir le titre','danger'); return; }
  FORMATIONS.unshift({id:Date.now(),title:t,cat:document.getElementById('form_cat').value,dur:document.getElementById('form_dur').value||'—',price:document.getElementById('form_price').value||'—',desc:document.getElementById('form_desc').value||'',students:0});
  renderFormations();
  showToast('Formation publiée !','success');
  closeModal('modalAddFormation');
}

/* ═══════════════════════════════════════════
   ACTUALITES
═══════════════════════════════════════════ */
function renderActus(){
  const q=document.getElementById('actuSearch').value.toLowerCase();
  let list=ACTUS.filter(a=>!q||a.title.toLowerCase().includes(q));
  const tbody=document.getElementById('actusTbody');
  tbody.innerHTML='';
  list.forEach(a=>{
    const tr=document.createElement('tr');
    tr.innerHTML=`<td style="font-weight:600">${escHtml(a.title)}</td><td><span class="badge badge-info" style="font-size:.7rem">${a.cat}</span></td><td style="font-size:.82rem;color:var(--muted)">${a.date}</td><td><span class="badge ${a.status==='published'?'badge-active':'badge-pending'}">${a.status==='published'?'Publié':'Brouillon'}</span></td><td><div class="action-group"><button class="btn-icon primary"><i class="bi bi-pencil"></i></button><button class="btn-icon danger" onclick="delActu(${a.id})"><i class="bi bi-trash"></i></button></div></td>`;
    tbody.appendChild(tr);
  });
  if(list.length===0) tbody.innerHTML=`<tr><td colspan="5"><div class="empty-state"><i class="bi bi-newspaper"></i><p>Aucune actualité</p></div></td></tr>`;
}

function delActu(id){ if(confirm('Supprimer ?')){ ACTUS=ACTUS.filter(a=>a.id!==id); renderActus(); showToast('Actualité supprimée','danger'); } }

function addActu(){
  const t=document.getElementById('actu_title').value;
  if(!t){ showToast('Titre requis','danger'); return; }
  ACTUS.unshift({id:Date.now(),title:t,cat:document.getElementById('actu_cat').value,date:new Date().toISOString().slice(0,10),status:'draft'});
  renderActus();
  showToast('Actualité créée !','success');
  closeModal('modalAddActu');
}

/* ═══════════════════════════════════════════
   USERS
═══════════════════════════════════════════ */
function renderUsers(){
  const q=document.getElementById('userSearch').value.toLowerCase();
  const r=document.getElementById('userRole').value;
  let list=USERS.filter(u=>{
    if(q&&!(u.name.toLowerCase().includes(q)||u.email.toLowerCase().includes(q))) return false;
    if(r&&u.role!==r) return false;
    return true;
  });
  const roleLabel={admin:'<span class="badge badge-unread">Admin</span>',recruteur:'<span class="badge badge-info">Recruteur</span>',user:'<span class="badge badge-read">Utilisateur</span>'};
  const tbody=document.getElementById('usersTbody');
  tbody.innerHTML='';
  list.forEach(u=>{
    const initials=u.name.split(' ').map(n=>n[0]).slice(0,2).join('').toUpperCase();
    const tr=document.createElement('tr');
    tr.innerHTML=`<td><div class="user-cell"><div class="user-av">${initials}</div><span style="font-weight:600">${escHtml(u.name)}</span></div></td><td style="font-size:.84rem">${escHtml(u.email)}</td><td>${roleLabel[u.role]||u.role}</td><td style="font-size:.82rem;color:var(--muted)">${u.date}</td><td><span class="badge ${u.status==='active'?'badge-active':'badge-read'}">${u.status==='active'?'Actif':'Inactif'}</span></td><td><div class="action-group"><button class="btn-icon primary"><i class="bi bi-pencil"></i></button><button class="btn-icon danger" onclick="delUser(${u.id})"><i class="bi bi-trash"></i></button></div></td>`;
    tbody.appendChild(tr);
  });
  if(list.length===0) tbody.innerHTML=`<tr><td colspan="6"><div class="empty-state"><i class="bi bi-people"></i><p>Aucun utilisateur trouvé</p></div></td></tr>`;
  document.getElementById('userTotal').textContent=list.length;
}

function delUser(id){ if(confirm('Supprimer cet utilisateur ?')){ USERS=USERS.filter(u=>u.id!==id); renderUsers(); showToast('Utilisateur supprimé','danger'); } }

function addUser(){
  const n=document.getElementById('user_name').value;
  const e=document.getElementById('user_email').value;
  if(!n||!e){ showToast('Nom et email requis','danger'); return; }
  USERS.unshift({id:Date.now(),name:n,email:e,role:document.getElementById('user_role').value,date:new Date().toISOString().slice(0,10),status:'active'});
  renderUsers();
  showToast('Utilisateur créé !','success');
  closeModal('modalAddUser');
}

/* ═══════════════════════════════════════════
   DASHBOARD
═══════════════════════════════════════════ */
function updateDashboard(){
  const unread=MESSAGES.filter(x=>!x.read).length;
  const el=document.getElementById('dashMsgCount');
  if(el) el.textContent=MESSAGES.length;
  const ch=document.getElementById('dashUnreadChange');
  if(ch) ch.innerHTML=unread>0?`<i class="bi bi-envelope-exclamation"></i> ${unread} non lu(s)`:' Tout lu';
  if(ch) ch.className='stat-change '+(unread>0?'down':'up');
}

/* ═══════════════════════════════════════════
   INIT
═══════════════════════════════════════════ */
// Date
const d=new Date();
document.getElementById('currentDate').textContent=d.toLocaleDateString('fr-FR',{weekday:'long',year:'numeric',month:'long',day:'numeric'});

renderMessages();
updateDashboard();
