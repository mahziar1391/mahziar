const socket = io();
const loginPanel = document.getElementById('loginPanel');
const chatPanel = document.getElementById('chatPanel');
const usernameInput = document.getElementById('usernameInput');
const joinBtn = document.getElementById('joinBtn');
const messageForm = document.getElementById('messageForm');
const messageInput = document.getElementById('messageInput');
const messages = document.getElementById('messages');
const welcomeText = document.getElementById('welcomeText');
const leaveBtn = document.getElementById('leaveBtn');
const typingIndicator = document.getElementById('typingIndicator');
const userList = document.getElementById('userList');
const onlineCount = document.getElementById('onlineCount');
const shareUrl = document.getElementById('shareUrl');
const copyLinkBtn = document.getElementById('copyLinkBtn');

let username = '';
let typingTimeout = null;
const activeTypers = new Set();

function createMessageNode(msg) {
    const node = document.createElement('article');
    node.className = 'message';
    if (msg.username === username) {
        node.classList.add('self');
    }

    const author = document.createElement('strong');
    author.textContent = msg.username;

    const content = document.createElement('div');
    content.textContent = msg.text;

    const timestamp = document.createElement('time');
    timestamp.textContent = msg.timestamp;

    node.append(author, content, timestamp);
    return node;
}

function addMessage(element) {
    messages.appendChild(element);
    messages.scrollTop = messages.scrollHeight;
}

function addSystemMessage(text) {
    const system = document.createElement('div');
    system.className = 'message';
    system.style.background = 'rgba(104, 184, 255, 0.08)';

    const content = document.createElement('div');
    content.textContent = text;
    content.style.color = '#a7d8ff';

    system.append(content);
    addMessage(system);
}

function updateUserList(users) {
    userList.innerHTML = '';
    users.forEach((name) => {
        const item = document.createElement('li');
        item.textContent = name;
        userList.appendChild(item);
    });
    onlineCount.textContent = users.length;
}

function setTypingIndicator() {
    if (activeTypers.size === 0) {
        typingIndicator.classList.add('hidden');
        return;
    }

    typingIndicator.textContent = `${Array.from(activeTypers).join(', ')} typing...`;
    typingIndicator.classList.remove('hidden');
}

function resetTypingState() {
    if (typingTimeout) {
        clearTimeout(typingTimeout);
    }
    typingTimeout = setTimeout(() => {
        activeTypers.clear();
        setTypingIndicator();
    }, 1200);
}

function enableChat() {
    loginPanel.classList.add('hidden');
    chatPanel.classList.remove('hidden');
    welcomeText.textContent = `Welcome, ${username}`;
    usernameInput.value = username;
    localStorage.setItem('chatUsername', username);
    messageInput.focus();
}

function showError(message) {
    addSystemMessage(message);
}

async function initShareLink() {
    try {
        const response = await fetch('/api/local_address');
        if (!response.ok) {
            throw new Error('Unable to fetch local address');
        }
        const data = await response.json();
        shareUrl.textContent = data.local_url;
        copyLinkBtn.addEventListener('click', async () => {
            try {
                await navigator.clipboard.writeText(data.local_url);
                copyLinkBtn.textContent = 'Copied';
                setTimeout(() => {
                    copyLinkBtn.textContent = 'Copy';
                }, 1200);
            } catch (err) {
                showError('Unable to copy link to clipboard.');
            }
        });
    } catch (err) {
        shareUrl.textContent = 'Local share unavailable';
        copyLinkBtn.disabled = true;
    }
}

initShareLink();

joinBtn.addEventListener('click', () => {
    const value = usernameInput.value.trim();
    if (!value) {
        showError('Please enter a username.');
        return;
    }
    username = value;
    socket.emit('join', { username });
});

usernameInput.addEventListener('keypress', (event) => {
    if (event.key === 'Enter') {
        joinBtn.click();
    }
});

messageForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const text = messageInput.value.trim();
    if (!text) {
        return;
    }
    socket.emit('send_message', { username, text });
    messageInput.value = '';
});

messageInput.addEventListener('input', () => {
    if (!username) return;
    socket.emit('typing', { username });
});

leaveBtn.addEventListener('click', () => {
    socket.emit('leave');
    localStorage.removeItem('chatUsername');
    window.location.reload();
});

socket.on('system_message', (data) => {
    addSystemMessage(data.text);
});

socket.on('error_message', (data) => {
    showError(data.text);
});

socket.on('user_joined', (data) => {
    addSystemMessage(`${data.username} joined the chat.`);
});

socket.on('user_left', (data) => {
    addSystemMessage(`${data.username} left the chat.`);
});

socket.on('user_update', (data) => {
    updateUserList(data.users);
});

socket.on('typing', (data) => {
    if (!data.username || data.username === username) return;
    activeTypers.add(data.username);
    setTypingIndicator();
    resetTypingState();
});

socket.on('chat_history', (data) => {
    messages.innerHTML = '';
    data.messages.forEach((msg) => addMessage(createMessageNode(msg)));
    if (username) {
        enableChat();
    }
});

socket.on('new_message', (msg) => {
    addMessage(createMessageNode(msg));
});

socket.on('connect', () => {
    const stored = localStorage.getItem('chatUsername');
    if (stored) {
        username = stored;
        socket.emit('join', { username });
    }
});
