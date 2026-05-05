// ============================================================
// PCM capture worklet (replaces deprecated ScriptProcessorNode)
// ============================================================
const WORKLET_CODE = `
class RecorderProcessor extends AudioWorkletProcessor {
  process(inputs) {
    const input = inputs[0];
    if (!input || !input[0]) {
      return true;
    }
    const channel = input[0];
    const int16 = new Int16Array(channel.length);
    for (let i = 0; i < channel.length; i++) {
      int16[i] = Math.max(-32768, Math.min(32767, Math.round(channel[i] * 32768)));
    }
    this.port.postMessage(int16.buffer.slice(0));
    return true;
  }
}
registerProcessor('recorder-processor', RecorderProcessor);
`;

// ============================================================
// Internationalization
// ============================================================
const I18N = {
  en: {
    page_title: "English Practice",
    app_title: "English Practice",
    library_title: "Sentence Library",
    practice_title: "Practice",
    select_sentence: "Select a sentence from the library to start practicing",
    reference_label: "Reference:",
    transcription_label: "Your Speech:",
    waiting_speech: 'Click "Start Speaking" and read the sentence aloud...',
    start_speaking: "Start Speaking",
    stop: "Stop",
    check: "Check Pronunciation",
    feedback_label: "Pronunciation Feedback:",
    listen: "Listen",
    level_beginner: "Beginner",
    level_intermediate: "Intermediate",
    level_advanced: "Advanced",
    score_of: "Score",
    lang_button: "FR",
    tts_error: "Could not play reference audio. Please try again.",
  },
  fr: {
    page_title: "Pratique d'Anglais",
    app_title: "Pratique d'Anglais",
    library_title: "Bibliothèque de Phrases",
    practice_title: "Pratique",
    select_sentence: "Sélectionnez une phrase dans la bibliothèque pour commencer à pratiquer",
    reference_label: "Référence :",
    transcription_label: "Votre Parole :",
    waiting_speech: 'Cliquez sur "Commencer à Parler" et lisez la phrase à haute voix...',
    start_speaking: "Commencer à Parler",
    stop: "Arrêter",
    check: "Vérifier la Prononciation",
    feedback_label: "Retour sur la Prononciation :",
    listen: "Écouter",
    level_beginner: "Débutant",
    level_intermediate: "Intermédiaire",
    level_advanced: "Avancé",
    score_of: "Score",
    lang_button: "EN",
    tts_error: "Impossible de lire l'audio de référence. Veuillez réessayer.",
  },
};

let currentLang = "en";

function t(key) {
  return I18N[currentLang][key] || I18N.en[key] || key;
}

function applyLanguage() {
  document.getElementById("page-title").textContent = t("page_title");
  document.getElementById("app-title").textContent = t("app_title");
  document.getElementById("lang-toggle").textContent = t("lang_button");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    el.textContent = t(key);
  });
}

// ============================================================
// State
// ============================================================
let currentSentence = "";
let currentLevel = "beginner";
let ws = null;
let mediaStream = null;
let audioContext = null;
let workletNode = null;
let muteGain = null;
let transcribedWords = [];
let isRecording = false;

// ============================================================
// DOM References
// ============================================================
const sentenceList = document.getElementById("sentence-list");
const noSentence = document.getElementById("no-sentence");
const practiceContent = document.getElementById("practice-content");
const referenceText = document.getElementById("reference-text");
const transcriptionDisplay = document.getElementById("transcription-display");
const speakBtn = document.getElementById("speak-btn");
const stopBtn = document.getElementById("stop-btn");
const checkBtn = document.getElementById("check-btn");
const listenBtn = document.getElementById("listen-btn");
const feedbackSection = document.getElementById("feedback-section");
const feedbackWords = document.getElementById("feedback-words");
const scoreDisplay = document.getElementById("score-display");
const accentSelect = document.getElementById("accent-select");
const langToggle = document.getElementById("lang-toggle");

// ============================================================
// Sentence Library
// ============================================================
async function loadSentences(level) {
  try {
    const resp = await fetch(`/api/sentences?level=${level}`);
    const data = await resp.json();
    renderSentenceList(data.sentences);
  } catch (e) {
    console.error("Failed to load sentences:", e);
  }
}

function renderSentenceList(sentences) {
  sentenceList.innerHTML = "";
  sentences.forEach((sentence) => {
    const li = document.createElement("li");
    li.textContent = sentence;
    li.addEventListener("click", () => selectSentence(sentence, li));
    sentenceList.appendChild(li);
  });
}

function selectSentence(sentence, element) {
  currentSentence = sentence;
  document.querySelectorAll("#sentence-list li").forEach((li) => li.classList.remove("selected"));
  element.classList.add("selected");

  noSentence.classList.add("hidden");
  practiceContent.classList.remove("hidden");
  referenceText.textContent = sentence;
  transcriptionDisplay.innerHTML = `<span class="placeholder">${t("waiting_speech")}</span>`;
  feedbackSection.classList.add("hidden");
  checkBtn.classList.add("hidden");
  transcribedWords = [];
}

// Level tabs
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    currentLevel = tab.dataset.level;
    loadSentences(currentLevel);
  });
});

// ============================================================
// Microphone & WebSocket
// ============================================================
async function startRecording() {
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({
      audio: {
        sampleRate: 16000,
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
      },
    });

    audioContext = new AudioContext({ sampleRate: 16000 });
    await audioContext.resume();

    const workletBlob = new Blob([WORKLET_CODE], { type: "application/javascript" });
    const workletUrl = URL.createObjectURL(workletBlob);
    await audioContext.audioWorklet.addModule(workletUrl);
    URL.revokeObjectURL(workletUrl);

    const source = audioContext.createMediaStreamSource(mediaStream);

    workletNode = new AudioWorkletNode(audioContext, "recorder-processor");
    muteGain = audioContext.createGain();
    muteGain.gain.value = 0;

    workletNode.port.onmessage = (event) => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(event.data);
      }
    };

    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    ws = new WebSocket(`${protocol}://${window.location.host}/ws/transcribe`);

    ws.onmessage = (event) => {
      if (typeof event.data === "string") {
        const data = JSON.parse(event.data);
        updateTranscription(data);
      }
    };

    ws.onclose = () => {
      console.log("WebSocket closed");
    };

    await new Promise((resolve, reject) => {
      ws.onopen = resolve;
      ws.onerror = () => reject(new Error("WebSocket connection failed"));
    });

    source.connect(workletNode);
    workletNode.connect(muteGain);
    muteGain.connect(audioContext.destination);

    isRecording = true;
    transcribedWords = [];
    speakBtn.classList.add("hidden");
    stopBtn.classList.remove("hidden");
    transcriptionDisplay.innerHTML = "";
  } catch (err) {
    console.error("Microphone error:", err);
    alert(
      currentLang === "fr"
        ? "Erreur d'accès au microphone. Veuillez autoriser l'accès."
        : "Microphone access denied. Please allow microphone access."
    );
  }
}

function stopRecording() {
  isRecording = false;

  if (workletNode) {
    workletNode.port.onmessage = null;
    workletNode.disconnect();
    workletNode = null;
  }
  if (muteGain) {
    muteGain.disconnect();
    muteGain = null;
  }
  if (audioContext) {
    audioContext.close();
    audioContext = null;
  }
  if (mediaStream) {
    mediaStream.getTracks().forEach((track) => track.stop());
    mediaStream = null;
  }
  if (ws) {
    ws.close();
    ws = null;
  }

  speakBtn.classList.remove("hidden");
  stopBtn.classList.add("hidden");

  if (transcribedWords.length > 0) {
    checkBtn.classList.remove("hidden");
  }
}

function updateTranscription(data) {
  if (data.final) {
    transcribedWords = data.words || [];
    if (data.text !== undefined && data.text !== null) {
      transcriptionDisplay.textContent = data.text;
    }
    return;
  }
  if (data.words && data.words.length) {
    transcribedWords = transcribedWords.concat(data.words);
  }
  if (data.text) {
    const cur = transcriptionDisplay.textContent || "";
    transcriptionDisplay.textContent = cur ? `${cur} ${data.text}` : data.text;
  }
}

// ============================================================
// Pronunciation Feedback
// ============================================================
async function checkPronunciation() {
  try {
    const resp = await fetch("/api/pronunciation", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        reference_text: currentSentence,
        transcribed_words: transcribedWords,
      }),
    });
    const data = await resp.json();
    displayFeedback(data);
  } catch (e) {
    console.error("Pronunciation check failed:", e);
  }
}

function displayFeedback(data) {
  feedbackSection.classList.remove("hidden");
  checkBtn.classList.add("hidden");

  // Score
  const score = data.overall_score;
  const percentage = Math.round(score * 100);
  scoreDisplay.textContent = `${t("score_of")}: ${percentage}%`;
  scoreDisplay.className = "score-display";
  if (percentage >= 80) {
    scoreDisplay.classList.add("score-high");
  } else if (percentage >= 50) {
    scoreDisplay.classList.add("score-medium");
  } else {
    scoreDisplay.classList.add("score-low");
  }

  // Word-level feedback
  feedbackWords.innerHTML = "";
  data.feedback.forEach((item) => {
    const span = document.createElement("span");
    span.className = `feedback-word ${item.status}`;
    span.textContent = item.word;
    if (item.status === "mispronounced" && item.transcribed) {
      span.title = `Heard: "${item.transcribed}" (${Math.round(item.confidence * 100)}%)`;
    }
    feedbackWords.appendChild(span);
  });
}

// ============================================================
// TTS Reference Audio
// ============================================================
async function playReferenceAudio() {
  if (!currentSentence) return;

  listenBtn.disabled = true;
  try {
    const resp = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: currentSentence,
        accent: accentSelect.value,
      }),
    });

    if (!resp.ok) {
      let detail = t("tts_error");
      try {
        const errBody = await resp.json();
        if (errBody && typeof errBody.detail === "string") {
          detail = errBody.detail;
        }
      } catch {
        /* ignore */
      }
      alert(detail);
      return;
    }

    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const audio = new Audio(url);
    audio.play();
    audio.onended = () => URL.revokeObjectURL(url);
  } catch (e) {
    console.error("TTS failed:", e);
    alert(t("tts_error"));
  } finally {
    listenBtn.disabled = false;
  }
}

// ============================================================
// Event Listeners
// ============================================================
speakBtn.addEventListener("click", startRecording);
stopBtn.addEventListener("click", stopRecording);
checkBtn.addEventListener("click", checkPronunciation);
listenBtn.addEventListener("click", playReferenceAudio);
langToggle.addEventListener("click", () => {
  currentLang = currentLang === "en" ? "fr" : "en";
  applyLanguage();
});

// ============================================================
// Init
// ============================================================
loadSentences(currentLevel);
applyLanguage();
