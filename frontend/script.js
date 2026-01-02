// API Configuration
const API_BASE = 'http://localhost:8000/api';

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const sendBtnText = document.getElementById('sendBtnText');
const sendBtnLoader = document.getElementById('sendBtnLoader');
const clearMemoryBtn = document.getElementById('clearMemoryBtn');
const storageStats = document.getElementById('storageStats');
const interactionCount = document.getElementById('interactionCount');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadStatistics();
    updateMemoryInfo();
});

// Event Listeners
function setupEventListeners() {
    sendBtn.addEventListener('click', sendMessage);
    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    clearMemoryBtn.addEventListener('click', clearMemory);
}

// Send Message
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // Disable input
    sendBtn.disabled = true;
    sendBtnText.textContent = 'Thinking...';
    sendBtnLoader.classList.remove('hidden');
    
    // Add user message to chat
    addMessage('user', message);
    
    // Clear input
    messageInput.value = '';
    
    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ message })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Request failed');
        }
        
        // Add agent response
        addMessage('agent', data.message, data);
        
        // Update stats
        updateMemoryInfo();
        loadStatistics();
        
    } catch (error) {
        addMessage('agent', `Error: ${error.message}`, { action: 'error' });
    } finally {
        sendBtn.disabled = false;
        sendBtnText.textContent = 'Send';
        sendBtnLoader.classList.add('hidden');
        messageInput.focus();
    }
}

// Add Message to Chat
function addMessage(role, content, metadata = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🤖';
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    // Format message content
    const paragraphs = content.split('\n\n');
    paragraphs.forEach(para => {
        if (para.trim()) {
            const p = document.createElement('p');
            
            // Check for lists
            if (para.includes('\n•') || para.includes('\n-')) {
                const items = para.split('\n').filter(line => line.trim());
                const ul = document.createElement('ul');
                items.forEach(item => {
                    if (item.trim().startsWith('•') || item.trim().startsWith('-')) {
                        const li = document.createElement('li');
                        li.textContent = item.replace(/^[•\-]\s*/, '');
                        ul.appendChild(li);
                    } else {
                        p.textContent = item;
                        contentDiv.appendChild(p);
                    }
                });
                if (ul.children.length > 0) {
                    contentDiv.appendChild(ul);
                }
            } else {
                p.textContent = para;
                contentDiv.appendChild(p);
            }
        }
    });
    
    // Add metadata if present
    if (role === 'agent' && metadata.action) {
        const metadataDiv = document.createElement('div');
        metadataDiv.className = 'message-metadata';
        
        const badge = document.createElement('span');
        badge.className = `action-badge action-${metadata.action}`;
        badge.textContent = formatAction(metadata.action);
        
        metadataDiv.appendChild(badge);
        
        if (metadata.stored_items && metadata.stored_items.length > 0) {
            const span = document.createElement('span');
            span.textContent = `${metadata.stored_items.length} items stored`;
            metadataDiv.appendChild(span);
        }
        
        contentDiv.appendChild(metadataDiv);
    }
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(contentDiv);
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Format action name
function formatAction(action) {
    const actions = {
        'extraction': '📝 Extraction',
        'clarification': '❓ Clarification',
        'retrieval': '🔍 Retrieval',
        'conversation': '💬 Conversation',
        'error': '⚠️ Error'
    };
    return actions[action] || action;
}

// Load Statistics
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE}/statistics`);
        const stats = await response.json();
        
        if (stats.total_objects === 0) {
            storageStats.innerHTML = '<p class="loading-text">No data stored yet</p>';
            return;
        }
        
        let html = '';
        
        for (const [topic, data] of Object.entries(stats.topics)) {
            html += `
                <div class="stat-item">
                    <span class="stat-label">${formatTopic(topic)}</span>
                    <span class="stat-value">${data.count}</span>
                </div>
            `;
        }
        
        html += `
            <div class="stat-item" style="margin-top: 0.5rem; padding-top: 0.5rem; border-top: 1px solid var(--border);">
                <span class="stat-label"><strong>Total</strong></span>
                <span class="stat-value"><strong>${stats.total_objects}</strong></span>
            </div>
        `;
        
        storageStats.innerHTML = html;
        
    } catch (error) {
        storageStats.innerHTML = '<p class="loading-text">Failed to load stats</p>';
    }
}

// Update Memory Info
async function updateMemoryInfo() {
    try {
        const response = await fetch(`${API_BASE}/memory`, {
            credentials: 'include'
        });
        const memory = await response.json();
        
        interactionCount.textContent = memory.interaction_count || 0;
        
    } catch (error) {
        console.error('Failed to update memory info:', error);
    }
}

// Clear Memory
async function clearMemory() {
    if (!confirm('Are you sure you want to clear the conversation memory?')) {
        return;
    }
    
    try {
        await fetch(`${API_BASE}/clear`, {
            method: 'POST',
            credentials: 'include'
        });
        
        // Clear chat display
        chatMessages.innerHTML = '';
        
        // Add welcome message
        addMessage('agent', "Memory cleared! I'm ready for a fresh start. How can I help you?");
        
        // Update stats
        updateMemoryInfo();
        
    } catch (error) {
        alert('Failed to clear memory: ' + error.message);
    }
}

// Format topic name
function formatTopic(topic) {
    return topic
        .split('_')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
}