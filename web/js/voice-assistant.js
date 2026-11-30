/**
 * BoloBharat - Universal Voice Assistant Core Engine
 * Integrates Web Speech API, MediaRecorder, Server TTS, and Backend Multi-turn Agent.
 */

class UniversalVoiceEngine {
  constructor(options = {}) {
    this.userId = options.userId || 1;
    this.currentLanguage = options.language || 'hi-IN';
    this.state = 'IDLE'; // IDLE, LISTENING, PROCESSING, SPEAKING, ERROR
    this.recognition = null;
    this.isListening = false;
    this.currentAudio = null;
    this.lastResponse = null;
    
    // Callbacks
    this.onStateChange = options.onStateChange || (() => {});
    this.onTranscript = options.onTranscript || (() => {});
    this.onMessage = options.onMessage || (() => {});
    this.onError = options.onError || (() => {});

    this.initRecognition();
  }

  setLanguage(langCode) {
    this.currentLanguage = langCode;
    if (this.recognition) {
      this.recognition.lang = langCode;
    }
  }

  setState(newState, statusText = '') {
    this.state = newState;
    this.onStateChange(this.state, statusText);
  }

  initRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn('Web Speech API is not supported in this browser.');
      return;
    }

    this.recognition = new SpeechRecognition();
    this.recognition.continuous = false;
    this.recognition.interimResults = false;
    this.recognition.lang = this.currentLanguage;

    this.recognition.onstart = () => {
      this.isListening = true;
      this.stopSpeech();
      this.setState('LISTENING', "I'm listening...");
    };

    this.recognition.onresult = (evt) => {
      const transcript = evt.results[0][0].transcript;
      this.onTranscript(transcript);
      this.sendTextTurn(transcript);
    };

    this.recognition.onerror = (evt) => {
      console.warn('Speech recognition error:', evt.error);
      this.isListening = false;
      if (evt.error !== 'no-speech') {
        this.setState('ERROR', 'Something went wrong. Please try again.');
        this.onError(evt.error);
      } else {
        this.setState('IDLE', 'How can I help you today?');
      }
    };

    this.recognition.onend = () => {
      this.isListening = false;
      if (this.state === 'LISTENING') {
        this.setState('IDLE', 'How can I help you today?');
      }
    };
  }

  toggleListening() {
    if (this.isListening) {
      this.stopListening();
    } else {
      this.startListening();
    }
  }

  startListening() {
    this.stopSpeech();
    if (!this.recognition) {
      this.initRecognition();
    }
    if (this.recognition) {
      try {
        this.recognition.lang = this.currentLanguage;
        this.recognition.start();
      } catch (err) {
        console.error('Recognition start error:', err);
      }
    } else {
      alert('Speech recognition is not supported in your browser. Please use text input.');
    }
  }

  stopListening() {
    if (this.recognition && this.isListening) {
      try {
        this.recognition.stop();
      } catch (e) {}
    }
    this.isListening = false;
    this.setState('IDLE', 'How can I help you today?');
  }

  stopSpeech() {
    if (this.currentAudio) {
      this.currentAudio.pause();
      this.currentAudio = null;
    }
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
    if (this.state === 'SPEAKING') {
      this.setState('IDLE', 'How can I help you today?');
    }
  }

  replayLastResponse() {
    if (!this.lastResponse) return;
    this.playSpokenReply(this.lastResponse.reply, this.lastResponse.audio_b64);
  }

  async sendTextTurn(text) {
    if (!text || !text.trim()) return;
    
    this.stopSpeech();
    this.setState('PROCESSING', 'Understanding your request...');
    
    // Notify chat UI of user message
    this.onMessage({
      role: 'user',
      text: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    });

    try {
      const res = await fetch('/text/turn', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: this.userId,
          text: text.trim(),
          language: this.currentLanguage
        })
      });

      if (!res.ok) {
        throw new Error(`Server returned ${res.status}`);
      }

      const data = await res.json();
      this.lastResponse = data;

      // Notify chat UI of AI message
      this.onMessage({
        role: 'ai',
        text: data.reply,
        intent: data.intent,
        state: data.state,
        payload: data.payload,
        language: data.language,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      });

      // Speak reply
      this.playSpokenReply(data.reply, data.audio_b64);

    } catch (err) {
      console.error('Turn error:', err);
      this.setState('ERROR', 'Something went wrong. Please try again.');
      this.onMessage({
        role: 'ai',
        text: 'Sorry, I encountered an issue processing that. Please try again.',
        isError: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      });
    }
  }

  playSpokenReply(replyText, audioB64) {
    if (!replyText) {
      this.setState('IDLE', 'How can I help you today?');
      return;
    }

    this.stopSpeech();
    this.setState('SPEAKING', 'Your assistant is responding...');

    if (audioB64) {
      try {
        const mime = audioB64.startsWith('UklGR') ? 'data:audio/wav;base64,' : 'data:audio/mp3;base64,';
        const audio = new Audio(mime + audioB64);
        this.currentAudio = audio;
        audio.onended = () => {
          this.currentAudio = null;
          this.setState('IDLE', 'How can I help you today?');
        };
        audio.onerror = () => {
          console.warn('Base64 audio failed, falling back to Web Speech API');
          this.fallbackSpeechSynthesis(replyText);
        };
        audio.play().catch(e => {
          console.warn('Autoplay blocked or failed:', e);
          this.fallbackSpeechSynthesis(replyText);
        });
        return;
      } catch (err) {
        console.warn('Audio element error:', err);
      }
    }

    this.fallbackSpeechSynthesis(replyText);
  }

  fallbackSpeechSynthesis(text) {
    if (!window.speechSynthesis) {
      this.setState('IDLE', 'How can I help you today?');
      return;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = this.currentLanguage || 'hi-IN';
    utterance.onend = () => {
      this.setState('IDLE', 'How can I help you today?');
    };
    utterance.onerror = () => {
      this.setState('IDLE', 'How can I help you today?');
    };
    window.speechSynthesis.speak(utterance);
  }

  async resetSession() {
    this.stopSpeech();
    try {
      await fetch(`/session/reset?user_id=${this.userId}`, { method: 'POST' });
      this.lastResponse = null;
      this.setState('IDLE', 'How can I help you today?');
      return true;
    } catch (err) {
      console.error('Session reset failed:', err);
      return false;
    }
  }
}

// Global helper for toast notifications
function showToast(message, type = 'info') {
  let toastContainer = document.getElementById('toastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'toastContainer';
    toastContainer.style.cssText = `
      position: fixed;
      top: 24px;
      right: 24px;
      z-index: 9999;
      display: flex;
      flex-direction: column;
      gap: 10px;
      pointer-events: none;
    `;
    document.body.appendChild(toastContainer);
  }

  const toast = document.createElement('div');
  const bg = type === 'success' ? '#27845B' : type === 'danger' ? '#C84B4B' : type === 'warning' ? '#D69B36' : '#23449B';
  toast.style.cssText = `
    background: ${bg};
    color: #FFFFFF;
    padding: 12px 20px;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 600;
    box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    display: flex;
    align-items: center;
    gap: 8px;
    opacity: 0;
    transform: translateY(-10px);
    transition: all 0.3s ease;
    pointer-events: auto;
  `;
  toast.textContent = message;
  toastContainer.appendChild(toast);

  requestAnimationFrame(() => {
    toast.style.opacity = '1';
    toast.style.transform = 'translateY(0)';
  });

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(-10px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Global cart count updater
async function updateGlobalCartBadge() {
  try {
    const res = await fetch('/api/cart?user_id=1');
    if (res.ok) {
      const data = await res.json();
      const count = data.item_count || 0;
      document.querySelectorAll('.cart-badge-count').forEach(el => {
        el.textContent = count;
        el.style.display = count > 0 ? 'inline-flex' : 'none';
      });
    }
  } catch (e) {}
}

document.addEventListener('DOMContentLoaded', updateGlobalCartBadge);
