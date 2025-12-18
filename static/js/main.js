async function adicionarAoCarrinho(pratoId) {
    try {
        const response = await fetch('/carrinho/adicionar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: pratoId })
        });

        const data = await response.json();

        if (response.ok) {
            // Atualiza o número na Navbar dinamicamente
            const contador = document.getElementById('cart-count');
            if (contador) {
                contador.innerText = data.total_itens;
            }
            alert("Item adicionado ao carrinho!");
        } else {
            alert(data.erro || "Erro ao adicionar.");
        }
    } catch (error) {
        console.error("Erro:", error);
    }
}

function toggleDropdown() {
    const menu = document.getElementById('userMenu');
    menu.classList.toggle('show');
}

// Fecha o dropdown se o usuário clicar fora dele
window.onclick = function(event) {
    if (!event.target.closest('.user-dropdown')) {
        const dropdowns = document.getElementsByClassName("dropdown-menu");
        for (let i = 0; i < dropdowns.length; i++) {
            let openDropdown = dropdowns[i];
            if (openDropdown.classList.contains('show')) {
                openDropdown.classList.remove('show');
            }
        }
    }
}

// modal 

const modal = document.getElementById("modalFoto");
const inputFoto = document.getElementById("inputFoto");
const imgPreview = document.getElementById("imgPreview");
const btnSalvar = document.getElementById("btnSalvarFoto");

function abrirModal() { modal.style.display = "block"; }
function fecharModal() { modal.style.display = "none"; }

// Preview da imagem selecionada
inputFoto.addEventListener("change", function() {
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            imgPreview.src = e.target.result;
            imgPreview.style.display = "inline-block";
            btnSalvar.disabled = false;
        }
        reader.readAsDataURL(file);
    }
});

async function enviarFoto() {
    const base64String = imgPreview.src;
    
    btnSalvar.innerText = "Enviando...";
    btnSalvar.disabled = true;

    try {
        const response = await fetch('/auth/atualizar-foto', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ imagem: base64String })
        });

        const data = await response.json();
        if (response.ok) {
            alert("Foto atualizada com sucesso!");
            location.reload();
        } else {
            alert("Erro: " + data.erro);
        }
    } catch (error) {
        console.error("Erro na requisição:", error);
    }
}




