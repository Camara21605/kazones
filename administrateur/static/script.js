// Sidebar toggle
document.getElementById('toggleSidebar').onclick = ()=>{
    document.getElementById('sidebar').classList.toggle('collapsed');
    document.getElementById('main').classList.toggle('collapsed');
    document.getElementById('topbar').classList.toggle('collapsed');
};

// Theme toggle
document.getElementById('themeToggle').onclick = ()=>{
    document.body.classList.toggle('dark');
    const icon = document.body.classList.contains('dark') ? 'bi-sun-fill' : 'bi-moon-stars';
    document.getElementById('themeToggle').innerHTML = `<i class="bi ${icon}"></i>`;
};

// Image preview
document.getElementById('f_image').addEventListener('change', function(){
    const file = this.files[0];
    if(!file) return;
    const url = URL.createObjectURL(file);
    const img = document.getElementById('imgPreview');
    img.src = url;
    img.style.display = 'block';
});

// Submit (demo)
document.getElementById('jobForm').onsubmit = function(e){
    e.preventDefault();
    alert("Offre enregistrée !");
    document.getElementById('jobForm').reset();
    document.getElementById('imgPreview').style.display='none';
    bootstrap.Modal.getInstance(document.getElementById('addJob')).hide();
};