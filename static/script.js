const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const typingIndicator = document.getElementById('typing-indicator');

let currentResponseMode = localStorage.getItem('nlp_chat_response_mode') || 'compact';

document.addEventListener('DOMContentLoaded', () => {
  updateModeToggleUI();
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
