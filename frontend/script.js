// API Configuration - Render URL
const API_BASE = 'https://autonomous-agent-qtfl.onrender.com/api';

let currentMemory = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStatistics();
    loadMemory();
    
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('userInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    document.getElementById('clearBtn').addEventListener('click', clearMemory);
});

async function sendMessage() {
    const input = document.getElementById('userInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    addMessage('user', message);
    input.value = '';
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ message })
        });
        
        const data = await response.json();
        addMessage('agent', data.message, data.action);
        
        loadStatistics();
        loadMemory();
    } catch (error) {
        addMessage('agent', 'Error: Failed to fetch', 'error');
    }
}

function addMessage(role, content, action = null) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);
    
    if (action) {
        const badge = document.createElement('span');
        badge.className = 'action-badge';
        badge.textContent = `📌 ${action}`;
        contentDiv.appendChild(badge);
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE}/statistics`);
        const data = await response.json();
        
        const statsDiv = document.getElementById('storageStats');
        statsDiv.innerHTML = '';
        
        if (data.topics) {
            Object.entries(data.topics).forEach(([topic, info]) => {
                const statItem = document.createElement('div');
                statItem.className = 'stat-item';
                statItem.innerHTML = `
                    <span>${topic.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</span>
                    <span class="stat-value">${info.count}</span>
                `;
                statsDiv.appendChild(statItem);
            });
            
            const total = document.createElement('div');
            total.className = 'stat-item';
            total.innerHTML = `
                <span><strong>Total</strong></span>
                <span class="stat-value"><strong>${data.total_objects}</strong></span>
            `;
            statsDiv.appendChild(total);
        } else {
            statsDiv.innerHTML = '<p style="color: #888;">Failed to load stats</p>';
        }
    } catch (error) {
        document.getElementById('storageStats').innerHTML = '<p style="color: #888;">Failed to load stats</p>';
    }
}

async function loadMemory() {
    try {
        const response = await fetch(`${API_BASE}/memory`, {
            credentials: 'include'
        });
        const data = await response.json();
        currentMemory = data;
        
        document.getElementById('interactionCount').textContent = data.interaction_count || 0;
        document.getElementById('contextStatus').textContent = 
            data.interaction_count > 0 ? 'Active' : 'Empty';
    } catch (error) {
        console.error('Memory load error:', error);
    }
}

async function clearMemory() {
    if (!confirm('Clear all conversation memory?')) return;
    
    try {
        await fetch(`${API_BASE}/clear`, {
            method: 'POST',
            credentials: 'include'
        });
        
        document.getElementById('chatMessages').innerHTML = '';
        loadMemory();
        addMessage('agent', 'Memory cleared. Starting fresh!');
    } catch (error) {
        console.error('Clear error:', error);
    }
}
