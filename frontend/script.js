// 1. CONFIGURAÇÕES E SELETORES
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const chatWindow = document.getElementById('chat-window');
const sendBtn = document.getElementById('send-btn');
const sessionsList = document.getElementById('sessions-list');
const newChatBtn = document.getElementById('new-chat-btn');
const menuToggle = document.getElementById('menu-toggle');
const sidebar = document.getElementById('sidebar');
const overlay = document.getElementById('overlay'); 


const API_BASE = ''; 

if (typeof marked !== 'undefined') {
    marked.setOptions({
        breaks: true, 
        gfm: true    
    });
} else {
    console.error("Biblioteca 'marked' não encontrada. Verifique o index.html");
}

// 2. GERENCIAMENTO DE SESSÃO

function generateSessionId() {
    return 'sess_' + Math.random().toString(36).substr(2, 9);
}

// Recupera a última sessão ou cria uma nova
let current_session_id = localStorage.getItem('current_session_id');

if (!current_session_id) {
    current_session_id = generateSessionId();
    localStorage.setItem('current_session_id', current_session_id);
}

// 3. FUNÇÕES DE INTERFACE (UI)

function addMessage(text, sender) {
    const div = document.createElement('div');
    div.classList.add('message', sender === 'user' ? 'user-message' : 'ai-message');
    
    const icon = sender === 'user' ? 'fa-user' : 'fa-robot';
    
    let content;
    if (sender === 'ai') {
        try {
            content = marked.parse(text);
        } catch (e) {
            content = text; 
        }
    } else {
        content = text.replace(/\n/g, '<br>');
    }

    div.innerHTML = `
        <div class="avatar"><i class="fa-solid ${icon}"></i></div>
        <div class="bubble">${content}</div>
    `;
    
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight; 
}

function showLoading() {
    const div = document.createElement('div');
    div.classList.add('message', 'ai-message');
    div.id = 'loading-msg';
    div.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="bubble">
            <div class="typing-indicator" style="display:flex; gap:4px; padding:5px;">
                <span class="dot" style="background:#00d26a; width:6px; height:6px; border-radius:50%; animation:jump 1s infinite;"></span>
                <span class="dot" style="background:#00d26a; width:6px; height:6px; border-radius:50%; animation:jump 1s infinite 0.2s;"></span>
                <span class="dot" style="background:#00d26a; width:6px; height:6px; border-radius:50%; animation:jump 1s infinite 0.4s;"></span>
            </div>
        </div>
    `;
    chatWindow.appendChild(div);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function removeLoading() {
    const loadingMsg = document.getElementById('loading-msg');
    if (loadingMsg) loadingMsg.remove();
}

function closeMobileMenu() {
    sidebar.classList.remove('open');
    if(overlay) overlay.classList.remove('active');
}

// 4. INTEGRAÇÃO COM A API (LÓGICA DO SISTEMA)

async function loadSessions() {
    try {
        const res = await fetch(`${API_BASE}/sessions`);
        if (!res.ok) throw new Error('Falha ao buscar sessões');
        
        const sessions = await res.json();
        
        sessionsList.innerHTML = '';
        
        sessions.forEach(sess => {
         
            const div = document.createElement('div');
            div.classList.add('session-item');
            
          
            if (sess.session_id === current_session_id) div.classList.add('active');
            
            div.onclick = () => switchSession(sess.session_id);


            const span = document.createElement('span');
            span.innerText = sess.title || "Nova Consulta";
            div.appendChild(span);

            const delBtn = document.createElement('button');
            delBtn.classList.add('delete-btn');
            delBtn.innerHTML = '<i class="fa-solid fa-trash"></i>';
            delBtn.title = "Excluir consulta";
            delBtn.onclick = (e) => {
                e.stopPropagation(); 
                if(confirm('Tem certeza que deseja excluir esta consulta?')) {
                    deleteSession(sess.session_id);
                }
            };
            
            div.appendChild(delBtn);
            sessionsList.appendChild(div);
        });
    } catch (e) { console.error("Erro ao carregar sessões", e); }
}

async function loadChatHistory(id) {
    chatWindow.innerHTML = ''; 
    try {
        const res = await fetch(`${API_BASE}/history/${id}`);
        if (!res.ok) throw new Error('Falha ao buscar histórico');
        
        const messages = await res.json();
        
        if (messages.length === 0) {
             chatWindow.innerHTML = `
                <div class="message ai-message">
                    <div class="avatar"><i class="fa-solid fa-robot"></i></div>
                    <div class="bubble">
                        Olá! Sou seu Nutricionista Esportivo IA. <br>
                        Posso montar dietas de Cutting, Bulking ou tirar dúvidas. Como posso ajudar hoje?
                    </div>
                </div>`;
        } else {
            messages.forEach(msg => addMessage(msg.content, msg.sender));
        }
    } catch (e) { console.error("Erro ao carregar histórico", e); }
}

async function switchSession(id) {
    current_session_id = id;
    localStorage.setItem('current_session_id', id);
    
    loadSessions(); 
    
    loadChatHistory(id);
    
    closeMobileMenu();
}

async function deleteSession(id) {
    try {
        const res = await fetch(`${API_BASE}/sessions/${id}`, { method: 'DELETE' });
        if (!res.ok) throw new Error('Falha ao excluir');
        if (id === current_session_id) {
            const newId = generateSessionId();
            switchSession(newId);
        } else {
            loadSessions();
        }
    } catch (e) {
        console.error("Erro ao excluir", e);
        alert("Erro ao excluir sessão. Tente novamente.");
    }
}

// 5. EVENT LISTENERS (INTERAÇÃO)

newChatBtn.onclick = () => {
    const newId = generateSessionId();
    switchSession(newId);
};

if (menuToggle) {
    menuToggle.onclick = () => {
        sidebar.classList.toggle('open');
        if(overlay) overlay.classList.toggle('active');
    };
}

if (overlay) {
    overlay.onclick = () => {
        closeMobileMenu();
    };
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = userInput.value.trim();
    if (!message) return;

    addMessage(message, 'user');
    userInput.value = '';
    sendBtn.disabled = true;

    showLoading();
    
    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, session_id: current_session_id })
        });
        
        if (!res.ok) throw new Error('Erro na resposta da API');
        const data = await res.json();
        
        removeLoading();
        addMessage(data.response, 'ai');
        loadSessions();
        
    } catch (error) {
        removeLoading();
        addMessage("⚠️ Erro de conexão com o servidor.", 'ai');
        console.error(error);
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
});

// 6. INICIALIZAÇÃO
document.addEventListener('DOMContentLoaded', () => {
    loadSessions();
    loadChatHistory(current_session_id);
});