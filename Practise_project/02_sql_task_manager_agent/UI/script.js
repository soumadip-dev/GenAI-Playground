const input = document.querySelector('#input');
const askBtn = document.querySelector('#ask-btn');
const clearBtn = document.querySelector('#clear-btn');
const chatContainer = document.querySelector('#chat-container');
const emptyState = document.querySelector('#empty-state');
const suggestionChips = document.querySelectorAll('.suggestion-chip');

// ========================================
// THREAD MANAGEMENT
// ========================================

function genThreadId() {
  return Date.now().toString(36) + Math.random().toString(36).substring(2, 8);
}

let threadId = genThreadId();
let isGenerating = false;

// ========================================
// INPUT HANDLING
// ========================================

// Auto-resize textarea
input.addEventListener('input', () => {
  input.style.height = 'auto';
  input.style.height = `${input.scrollHeight}px`;

  updateButtonState();
});

// Enable/disable send button
function updateButtonState() {
  askBtn.disabled = isGenerating || input.value.trim().length === 0;
}

// Send on Enter, Shift+Enter for new line
input.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();

    if (!askBtn.disabled) {
      submitMessage();
    }
  }
});

// Send on button click
askBtn.addEventListener('click', submitMessage);

// ========================================
// CLEAR CHAT
// ========================================

clearBtn.addEventListener('click', () => {
  if (isGenerating) return;

  threadId = genThreadId();

  chatContainer.innerHTML = '';
  emptyState.classList.remove('hidden');

  input.value = '';
  input.style.height = 'auto';

  updateButtonState();
  input.focus();
});

// ========================================
// SUGGESTION CHIPS
// ========================================

suggestionChips.forEach(chip => {
  chip.addEventListener('click', () => {
    if (isGenerating) return;

    input.value = chip.dataset.prompt;

    updateButtonState();
    submitMessage();
  });
});

// ========================================
// MARKDOWN RENDERING
// ========================================

function renderMarkdown(text) {
  if (typeof text !== 'string') {
    return 'Sorry, I received an invalid response from the server.';
  }

  // Check whether Markdown libraries are loaded
  if (typeof marked === 'undefined' || typeof DOMPurify === 'undefined') {
    console.error('Marked.js or DOMPurify is not loaded.');

    // Safe fallback: display plain text
    const fallback = document.createElement('div');
    fallback.textContent = text;
    return fallback.innerHTML;
  }

  // Convert Markdown into HTML
  const rawHTML = marked.parse(text, {
    gfm: true,
    breaks: true,
  });

  // Sanitize HTML before rendering
  return DOMPurify.sanitize(rawHTML);
}

// ========================================
// APPEND CHAT MESSAGE
// ========================================

function appendMessage(text, sender = 'user', isError = false) {
  emptyState.classList.add('hidden');

  const wrapper = document.createElement('div');

  wrapper.className =
    sender === 'user' ? 'flex w-full justify-end' : 'flex w-full items-start gap-3 justify-start';

  // Assistant avatar
  if (sender === 'assistant') {
    const avatar = document.createElement('div');

    avatar.className =
      'mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-neutral-800 bg-neutral-900 text-indigo-400';

    avatar.innerHTML = `
            <svg xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="currentColor"
                class="h-3.5 w-3.5">
                <path fill-rule="evenodd"
                    d="M9 4.5a.75.75 0 01.721.544l.813 2.846a3.75 3.75 0 002.576 2.576l2.846.813a.75.75 0 010 1.442l-2.846.813a3.75 3.75 0 00-2.576 2.576l-.813 2.846a.75.75 0 01-1.442 0l-.813-2.846a3.75 3.75 0 00-2.576-2.576l-2.846-.813a.75.75 0 010-1.442l2.846-.813A3.75 3.75 0 007.466 7.89l.813-2.846A.75.75 0 019 4.5z"
                    clip-rule="evenodd" />
            </svg>
        `;

    wrapper.appendChild(avatar);
  }

  // Message content
  const msg = document.createElement('div');

  if (sender === 'user') {
    msg.className =
      'max-w-[85%] sm:max-w-[75%] rounded-2xl rounded-br-sm bg-neutral-800 border border-neutral-700/60 px-4 py-2.5 text-sm sm:text-base leading-relaxed text-neutral-100 break-words whitespace-pre-wrap shadow-sm';

    // User messages remain plain text
    msg.textContent = text;
  } else if (isError) {
    msg.className =
      'max-w-[85%] sm:max-w-[80%] rounded-2xl rounded-tl-sm bg-red-950/40 border border-red-900/60 px-4 py-2.5 text-sm sm:text-base leading-relaxed text-red-300 break-words whitespace-pre-wrap';

    msg.textContent = text;
  } else {
    msg.className =
      'max-w-[85%] sm:max-w-[80%] rounded-2xl rounded-tl-sm bg-neutral-900/80 border border-neutral-800/90 px-4 py-3 text-sm sm:text-base leading-relaxed text-neutral-200 break-words markdown-content';

    // Convert and safely render assistant Markdown
    msg.innerHTML = renderMarkdown(text);
  }

  wrapper.appendChild(msg);
  chatContainer.appendChild(wrapper);

  scrollToBottom();
}

// ========================================
// TYPING INDICATOR
// ========================================

function showTypingIndicator() {
  removeTypingIndicator();

  const wrapper = document.createElement('div');

  wrapper.id = 'typing-indicator';

  wrapper.className = 'flex w-full items-start gap-3 justify-start';

  wrapper.innerHTML = `
        <div class="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-neutral-800 bg-neutral-900 text-indigo-400">
            <svg xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="currentColor"
                class="h-3.5 w-3.5">
                <path fill-rule="evenodd"
                    d="M9 4.5a.75.75 0 01.721.544l.813 2.846a3.75 3.75 0 002.576 2.576l2.846.813a.75.75 0 010 1.442l-2.846.813a3.75 3.75 0 00-2.576 2.576l-.813 2.846a.75.75 0 01-1.442 0l-.813-2.846a3.75 3.75 0 00-2.576-2.576l-2.846-.813a.75.75 0 010-1.442l2.846-.813A3.75 3.75 0 007.466 7.89l.813-2.846A.75.75 0 019 4.5z"
                    clip-rule="evenodd" />
            </svg>
        </div>

        <div class="flex items-center gap-1.5 rounded-2xl rounded-tl-sm border border-neutral-800/90 bg-neutral-900/80 px-4 py-3.5">
            <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-400 [animation-delay:-0.3s]"></span>
            <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-400 [animation-delay:-0.15s]"></span>
            <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-400"></span>
        </div>
    `;

  chatContainer.appendChild(wrapper);

  scrollToBottom();
}

function removeTypingIndicator() {
  const indicator = document.querySelector('#typing-indicator');

  if (indicator) {
    indicator.remove();
  }
}

// ========================================
// SCROLL
// ========================================

function scrollToBottom() {
  window.scrollTo({
    top: document.body.scrollHeight,
    behavior: 'smooth',
  });
}

// ========================================
// SUBMIT MESSAGE
// ========================================

async function submitMessage() {
  const text = input.value.trim();

  if (!text || isGenerating) return;

  input.value = '';
  input.style.height = 'auto';

  updateButtonState();

  await generate(text);
}

// ========================================
// GENERATE RESPONSE
// ========================================

async function generate(text) {
  isGenerating = true;

  updateButtonState();

  appendMessage(text, 'user');

  showTypingIndicator();

  try {
    const assistantMessage = await callServer(text);

    removeTypingIndicator();

    appendMessage(assistantMessage, 'assistant');
  } catch (err) {
    console.error('Chat error:', err);

    removeTypingIndicator();

    appendMessage(
      'Sorry, something went wrong while reaching the server. Please try again.',
      'assistant',
      true
    );
  } finally {
    isGenerating = false;

    updateButtonState();

    input.focus();
  }
}

// ========================================
// BACKEND API CALL
// ========================================

async function callServer(inputText) {
  const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify({
      message: inputText,
      thread_id: threadId,
    }),
  });

  if (!response.ok) {
    let errorMessage = 'Error generating the response.';

    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorData.message || errorMessage;
    } catch {
      // Keep fallback error message
    }

    throw new Error(`HTTP error ${response.status}: ${errorMessage}`);
  }

  const result = await response.json();

  if (typeof result.reply !== 'string') {
    throw new Error('Invalid response format from backend.');
  }

  return result.reply;
}

// ========================================
// INITIALIZATION
// ========================================

updateButtonState();
