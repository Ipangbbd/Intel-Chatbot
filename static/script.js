const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const typingIndicator = document.getElementById('typing-indicator');

let currentResponseMode = localStorage.getItem('nlp_chat_response_mode') || 'compact';
let imageGenerationEnabled = false;
let currentInputMode = 'text';
let chatHistory = [];

document.addEventListener('DOMContentLoaded', () => {
  updateModeToggleUI();
  checkImageStatus();
  loadContextList();
});

function formatMarkdownToHTML(rawText) {
  if (!rawText) return '';

  let escapedText = rawText
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  escapedText = escapedText.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  escapedText = escapedText.replace(/\*(.*?)\*/g, '<em>$1</em>');
  escapedText = escapedText.replace(/`(.*?)`/g, '<code>$1</code>');

  const paragraphs = escapedText.split(/\n\n+/);

  const formattedHTML = paragraphs
    .map(p => {
      const lineBreaks = p.trim().replace(/\n/g, '<br />');
      return `<p class="formatted-paragraph">${lineBreaks}</p>`;
    })
    .join('');

  return formattedHTML;
}

function updateModeToggleUI() {
  const btnCompact = document.getElementById('btn-mode-compact');
  const btnFull = document.getElementById('btn-mode-full');

  if (btnCompact && btnFull) {
    btnCompact.classList.remove('active');
    btnFull.classList.remove('active');

    if (currentResponseMode === 'compact') {
      btnCompact.classList.add('active');
    } else {
      btnFull.classList.add('active');
    }
  }
}

function setResponseMode(mode) {
  currentResponseMode = mode;
  localStorage.setItem('nlp_chat_response_mode', mode);
  updateModeToggleUI();
}

function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function appendMessage(sender, text, metaInfo = null, sourceTag = null) {
  const messageDiv = document.createElement('div');
  messageDiv.classList.add('message', `${sender}-message`);

  const contentDiv = document.createElement('div');
  contentDiv.classList.add('message-content');

  if (sourceTag) {
    const sourceBadge = document.createElement('span');
    sourceBadge.classList.add('source-badge');
    if (sourceTag.includes('Gemini')) {
      sourceBadge.classList.add('source-gemini');
    } else {
      sourceBadge.classList.add('source-local');
    }
    sourceBadge.textContent = sourceTag;
    contentDiv.appendChild(sourceBadge);
  }

  if (sender === 'bot') {
    if (currentResponseMode === 'compact' && text.length > 180) {
      const shortRawText = text.substring(0, 160).trim() + '...';

      const shortContainer = document.createElement('div');
      shortContainer.classList.add('text-compact-container');
      shortContainer.innerHTML = formatMarkdownToHTML(shortRawText);

      const fullContainer = document.createElement('div');
      fullContainer.classList.add('text-full-container');
      fullContainer.innerHTML = formatMarkdownToHTML(text);
      fullContainer.style.display = 'none';

      const expandBtn = document.createElement('button');
      expandBtn.classList.add('expand-btn');
      expandBtn.textContent = 'Tampilkan Selengkapnya ▾';

      expandBtn.onclick = () => {
        if (fullContainer.style.display === 'none') {
          fullContainer.style.display = 'block';
          shortContainer.style.display = 'none';
          expandBtn.textContent = 'Sembunyikan ▴';
        } else {
          fullContainer.style.display = 'none';
          shortContainer.style.display = 'block';
          expandBtn.textContent = 'Tampilkan Selengkapnya ▾';
        }
        scrollToBottom();
      };

      contentDiv.appendChild(shortContainer);
      contentDiv.appendChild(fullContainer);
      contentDiv.appendChild(expandBtn);
    } else {
      const fullContainer = document.createElement('div');
      fullContainer.classList.add('text-full-container');
      fullContainer.innerHTML = formatMarkdownToHTML(text);
      contentDiv.appendChild(fullContainer);
    }
  } else {
    const userPara = document.createElement('p');
    userPara.textContent = text;
    contentDiv.appendChild(userPara);
  }

  if (metaInfo) {
    const metaSpan = document.createElement('span');
    metaSpan.classList.add('message-meta');
    metaSpan.textContent = metaInfo;
    contentDiv.appendChild(metaSpan);
  }

  messageDiv.appendChild(contentDiv);
  chatMessages.insertBefore(messageDiv, typingIndicator);

  chatHistory.push({
    sender: sender,
    text: text,
    meta: metaInfo,
    source: sourceTag
  });

  scrollToBottom();
}

function showTypingIndicator() {
  typingIndicator.style.display = 'flex';
  scrollToBottom();
}

function hideTypingIndicator() {
  typingIndicator.style.display = 'none';
}

async function handleSendMessage(event) {
  event.preventDefault();

  const messageText = userInput.value.trim();
  if (!messageText) return;

  appendMessage('user', messageText);
  userInput.value = '';

  if (currentInputMode === 'image' && imageGenerationEnabled) {
    await generateImage(messageText);
    return;
  }

  showTypingIndicator();

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ message: messageText })
    });

    const data = await response.json();
    hideTypingIndicator();

    if (response.ok) {
      const metaText = `Tag: ${data.intent} • Skor Kemiripan: ${data.score}%`;
      appendMessage('bot', data.response, metaText, data.source);
    } else {
      appendMessage('bot', data.error || 'Terjadi kesalahan pada sistem.');
    }
  } catch (error) {
    hideTypingIndicator();
    appendMessage('bot', 'Gagal terhubung ke server Flask. Pastikan app.py sedang berjalan!');
  }
}

function sendSuggestion(text) {
  userInput.value = text;
  const event = new Event('submit', { cancelable: true });
  handleSendMessage(event);
}

async function checkImageStatus() {
  try {
    const response = await fetch('/api/image/status');
    const data = await response.json();
    imageGenerationEnabled = data.enabled;
    updateImageUI();
  } catch (error) {
    console.error('Failed to check image status:', error);
  }
}

function toggleImageSettings() {
  const panel = document.getElementById('image-settings-panel');
  panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
}

function toggleImageMode() {
  const checkbox = document.getElementById('image-mode-toggle');
  const apiKeySection = document.getElementById('api-key-section');
  
  if (checkbox.checked) {
    apiKeySection.style.display = 'block';
  } else {
    apiKeySection.style.display = 'none';
    saveImageSettings();
  }
}

async function saveImageSettings() {
  const checkbox = document.getElementById('image-mode-toggle');
  const provider = document.getElementById('image-provider').value;
  
  let apiKey = '';
  let customConfig = null;
  
  if (provider === 'custom') {
    customConfig = {
      url: document.getElementById('custom-url').value.trim(),
      model: document.getElementById('custom-model').value.trim(),
      temperature: parseFloat(document.getElementById('custom-temperature').value) || 0.7,
      api_key: document.getElementById('custom-api-key').value.trim()
    };
    
    if (!customConfig.url || !customConfig.model || !customConfig.api_key) {
      alert('Please fill all custom API fields');
      return;
    }
  } else {
    apiKey = document.getElementById('image-api-key').value.trim();
  }
  
  try {
    const response = await fetch('/api/image/toggle', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        enabled: checkbox.checked,
        api_key: apiKey,
        provider: provider,
        custom_config: customConfig
      })
    });
    
    const data = await response.json();
    
    if (response.ok) {
      imageGenerationEnabled = data.enabled;
      updateImageUI();
      toggleImageSettings();
    } else {
      alert(data.error || 'Failed to update settings');
      checkbox.checked = false;
    }
  } catch (error) {
    alert('Failed to connect to server');
    checkbox.checked = false;
  }
}

document.getElementById('image-provider')?.addEventListener('change', function() {
  const provider = this.value;
  const label = document.getElementById('api-key-label');
  const input = document.getElementById('image-api-key');
  const help = document.getElementById('provider-help');
  const standardConfig = document.getElementById('standard-config');
  const customConfig = document.getElementById('custom-config');
  
  if (provider === 'custom') {
    standardConfig.style.display = 'none';
    customConfig.style.display = 'block';
    help.innerHTML = 'Enter your custom API endpoint details';
  } else {
    standardConfig.style.display = 'block';
    customConfig.style.display = 'none';
    
    if (provider === 'replicate') {
      label.textContent = 'Replicate API Key (optional if set in .env):';
      input.placeholder = 'r8_...';
      help.innerHTML = 'Get API key: <a href="https://replicate.com/account/api-tokens" target="_blank">replicate.com</a> (Free $5 credit)';
    } else if (provider === 'gemini') {
      label.textContent = 'Gemini API Key (optional if set in .env):';
      input.placeholder = 'AIza...';
      help.innerHTML = 'Get API key: <a href="https://aistudio.google.com/apikey" target="_blank">aistudio.google.com</a> (Same as chat)';
    } else {
      label.textContent = 'Stability AI API Key (optional if set in .env):';
      input.placeholder = 'sk-...';
      help.innerHTML = 'Get API key: <a href="https://platform.stability.ai/" target="_blank">platform.stability.ai</a>';
    }
  }
});

function updateImageUI() {
  const statusText = document.getElementById('image-status');
  const modeBtn = document.getElementById('btn-image-mode');
  const checkbox = document.getElementById('image-mode-toggle');
  
  if (imageGenerationEnabled) {
    statusText.textContent = 'Enabled';
    statusText.style.color = '#111111';
    modeBtn.style.display = 'flex';
    checkbox.checked = true;
  } else {
    statusText.textContent = 'Disabled';
    statusText.style.color = '#999999';
    modeBtn.style.display = 'none';
    checkbox.checked = false;
  }
}

function toggleInputMode() {
  currentInputMode = currentInputMode === 'text' ? 'image' : 'text';
  const modeText = document.getElementById('input-mode-text');
  const inputPlaceholder = document.getElementById('user-input');
  
  if (currentInputMode === 'image') {
    modeText.textContent = 'Image';
    inputPlaceholder.placeholder = 'Describe the image you want to generate...';
  } else {
    modeText.textContent = 'Text';
    inputPlaceholder.placeholder = 'Tulis pertanyaanmu di sini...';
  }
}

async function generateImage(prompt) {
  showTypingIndicator();
  
  try {
    const response = await fetch('/api/image/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ prompt: prompt })
    });
    
    const data = await response.json();
    hideTypingIndicator();
    
    if (response.ok && data.success) {
      appendImageMessage(data.image);
    } else {
      appendMessage('bot', data.error || 'Failed to generate image');
    }
  } catch (error) {
    hideTypingIndicator();
    appendMessage('bot', 'Failed to connect to image generation service');
  }
}

function appendImageMessage(imageData) {
  const messageDiv = document.createElement('div');
  messageDiv.classList.add('message', 'bot-message');

  const contentDiv = document.createElement('div');
  contentDiv.classList.add('message-content', 'image-message');

  const img = document.createElement('img');
  img.src = imageData.url;
  img.alt = imageData.prompt;
  img.classList.add('generated-image');
  
  const caption = document.createElement('p');
  caption.classList.add('image-caption');
  caption.textContent = `Prompt: ${imageData.prompt}`;
  
  contentDiv.appendChild(img);
  contentDiv.appendChild(caption);
  
  messageDiv.appendChild(contentDiv);
  chatMessages.insertBefore(messageDiv, typingIndicator);
  
  chatHistory.push({
    sender: 'bot',
    type: 'image',
    imageData: imageData
  });
  
  scrollToBottom();
}


function toggleContextManager() {
  const panel = document.getElementById('context-manager-panel');
  panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
  if (panel.style.display === 'block') {
    loadContextList();
  }
}

async function loadContextList() {
  try {
    const response = await fetch('/api/context/list');
    const data = await response.json();
    
    const listContainer = document.getElementById('context-list');
    
    if (data.contexts.length === 0) {
      listContainer.innerHTML = '<p class="empty-state">No saved contexts yet</p>';
      return;
    }
    
    listContainer.innerHTML = '';
    data.contexts.forEach(context => {
      const item = document.createElement('div');
      item.classList.add('context-item');
      
      const date = new Date(context.created_at).toLocaleString();
      
      item.innerHTML = `
        <div class="context-info">
          <h4>${context.name}</h4>
          <p class="context-meta">${date} • ${context.message_count} messages</p>
        </div>
        <div class="context-actions">
          <button onclick="loadSavedContext('${context.id}')" class="mini-btn" title="Load">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="3 8 7 12 11 8"></polyline>
              <path d="M7 12v9a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-9"></path>
              <path d="M21 12V6a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v6"></path>
            </svg>
          </button>
          <button onclick="deleteContext('${context.id}')" class="mini-btn danger" title="Delete">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="3 6 5 6 21 6"></polyline>
              <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
            </svg>
          </button>
        </div>
      `;
      
      listContainer.appendChild(item);
    });
  } catch (error) {
    console.error('Failed to load contexts:', error);
  }
}

async function saveCurrentContext() {
  if (chatHistory.length === 0) {
    alert('No messages to save');
    return;
  }
  
  const name = prompt('Enter a name for this context:');
  if (!name) return;
  
  try {
    const response = await fetch('/api/context/save', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        name: name,
        messages: chatHistory
      })
    });
    
    const data = await response.json();
    
    if (response.ok) {
      alert('Context saved successfully!');
      loadContextList();
    } else {
      alert(data.error || 'Failed to save context');
    }
  } catch (error) {
    alert('Failed to connect to server');
  }
}

async function loadSavedContext(contextId) {
  try {
    const response = await fetch(`/api/context/load/${contextId}`);
    const data = await response.json();
    
    if (response.ok) {
      chatMessages.innerHTML = '';
      chatMessages.appendChild(typingIndicator);
      chatHistory = [];
      
      data.messages.forEach(msg => {
        if (msg.type === 'image') {
          appendImageMessage(msg.imageData);
        } else {
          appendMessage(msg.sender, msg.text, msg.meta, msg.source);
        }
      });
      
      toggleContextManager();
    } else {
      alert(data.error || 'Failed to load context');
    }
  } catch (error) {
    alert('Failed to connect to server');
  }
}

async function deleteContext(contextId) {
  if (!confirm('Are you sure you want to delete this context?')) {
    return;
  }
  
  try {
    const response = await fetch(`/api/context/delete/${contextId}`, {
      method: 'DELETE'
    });
    
    if (response.ok) {
      loadContextList();
    } else {
      alert('Failed to delete context');
    }
  } catch (error) {
    alert('Failed to connect to server');
  }
}


let isResizing = false;
let currentHandle = null;

document.querySelectorAll('.resize-handle').forEach(handle => {
  handle.addEventListener('mousedown', (e) => {
    isResizing = true;
    currentHandle = handle;
    document.body.style.cursor = 'ew-resize';
    e.preventDefault();
  });
});

document.addEventListener('mousemove', (e) => {
  if (!isResizing) return;

  const container = document.getElementById('chat-container');
  const centerX = window.innerWidth / 2;
  
  let newWidth;
  if (currentHandle.classList.contains('resize-left')) {
    newWidth = (centerX - e.clientX) * 2;
  } else {
    newWidth = (e.clientX - centerX) * 2;
  }

  newWidth = Math.max(320, Math.min(newWidth, window.innerWidth - 40));
  
  container.style.maxWidth = `${newWidth}px`;
  
  const handleOffset = newWidth / 2 + 10;
  document.querySelector('.resize-left').style.left = `calc(50% - ${handleOffset}px)`;
  document.querySelector('.resize-right').style.right = `calc(50% - ${handleOffset}px)`;
});

document.addEventListener('mouseup', () => {
  if (isResizing) {
    isResizing = false;
    currentHandle = null;
    document.body.style.cursor = '';
  }
});
