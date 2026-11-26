/**
 * VoiceCraft TTS Studio JavaScript Engine
 */

document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements
  const textInput = document.getElementById("text-input");
  const charCount = document.getElementById("char-count");
  const wordCount = document.getElementById("word-count");
  const estTime = document.getElementById("est-time");

  const voiceSelect = document.getElementById("voice-select");
  const rateSlider = document.getElementById("rate-slider");
  const rateValue = document.getElementById("rate-value");
  const pitchSlider = document.getElementById("pitch-slider");
  const pitchValue = document.getElementById("pitch-value");
  const volumeSlider = document.getElementById("volume-slider");
  const volumeValue = document.getElementById("volume-value");

  const btnPlay = document.getElementById("btn-play");
  const playText = document.getElementById("play-text");
  const btnPause = document.getElementById("btn-pause");
  const btnStop = document.getElementById("btn-stop");
  const btnDownload = document.getElementById("btn-download");
  const btnClear = document.getElementById("btn-clear");
  const btnSample = document.getElementById("btn-sample");
  const fileInput = document.getElementById("file-input");

  const visualizer = document.getElementById("visualizer");
  const audioContainer = document.getElementById("audio-container");
  const audioPlayer = document.getElementById("audio-player");
  const backendStatus = document.getElementById("backend-status");

  const engineBrowserBtn = document.getElementById("engine-browser");
  const engineNeuralBtn = document.getElementById("engine-neural");

  // State
  let currentEngine = "neural"; // 'browser' or 'neural'
  let synth = window.speechSynthesis;
  let browserVoices = [];
  let isSpeaking = false;
  let isPaused = false;
  let backendOnline = false;

  const neuralVoiceCategories = [
    {
      group: "🎬 YouTube Documentaries & Video Essays",
      voices: [
        { id: "en-US-ChristopherNeural", name: "Christopher (US) — Deep Documentary & Storyteller (Vox/SunnyV2 Style)" },
        { id: "en-US-GuyNeural", name: "Guy (US) — Authoritative Tech & Science Narrator" },
        { id: "en-US-BrianNeural", name: "Brian (US) — Deep Business, Finance & Case Study" },
        { id: "en-US-RogerNeural", name: "Roger (US) — Dramatic & High-Stakes Storytelling" },
        { id: "en-GB-RyanNeural", name: "Ryan (UK) — Classic BBC/History Nature Narrator" },
        { id: "en-GB-ThomasNeural", name: "Thomas (UK) — Authoritative British Documentarian" }
      ]
    },
    {
      group: "🌟 Engaging Explainer & Storytelling (Female)",
      voices: [
        { id: "en-US-AriaNeural", name: "Aria (US) — Expressive & Dramatic Narrative Host" },
        { id: "en-US-AvaNeural", name: "Ava (US) — Contemporary, Crisp Video Essayist" },
        { id: "en-US-JennyNeural", name: "Jenny (US) — Professional Tutorial & Guide" },
        { id: "en-US-MichelleNeural", name: "Michelle (US) — Energetic Top 10 & Listicle Host" },
        { id: "en-GB-SoniaNeural", name: "Sonia (UK) — Elegant British Educational Presenter" }
      ]
    },
    {
      group: "🎙️ Podcasts, Casual & High-Energy Explainer",
      voices: [
        { id: "en-US-EricNeural", name: "Eric (US) — Warm Podcast Host & Deep-Dive Explainer" },
        { id: "en-US-AndrewNeural", name: "Andrew (US) — Conversational & Natural Educator" },
        { id: "en-US-SteffanNeural", name: "Steffan (US) — Upbeat, Fast-Paced YouTube Creator" },
        { id: "en-AU-WilliamMultilingualNeural", name: "William (Australia) — Adventurous Geography/Wildlife" }
      ]
    },
    {
      group: "🇮🇳 Indian English & Hindi YouTube Creators",
      voices: [
        { id: "en-IN-PrabhatNeural", name: "Prabhat (India) — Professional Tech & Coding Tutorial" },
        { id: "en-IN-NeerjaNeural", name: "Neerja (India) — Standard Indian English Voice" },
        { id: "en-IN-NeerjaExpressiveNeural", name: "Neerja Expressive (India) — Expressive Indian English Educator" },
        { id: "hi-IN-MadhurNeural", name: "Madhur (Hindi) — Deep Hindi YouTube Explainer Male" },
        { id: "hi-IN-SwaraNeural", name: "Swara (Hindi) — Smooth Hindi YouTube Explainer Female" }
      ]
    },
    {
      group: "🌐 International & Multilingual Default Voices",
      voices: [
        { id: "es-ES-ElviraNeural", name: "Elvira (Spanish - Spain)" },
        { id: "es-MX-DaliaNeural", name: "Dalia (Spanish - Mexico)" },
        { id: "fr-FR-DeniseNeural", name: "Denise (French - France)" },
        { id: "fr-FR-HenriNeural", name: "Henri (French - France)" },
        { id: "de-DE-KatjaNeural", name: "Katja (German - Germany)" },
        { id: "de-DE-ConradNeural", name: "Conrad (German - Germany)" },
        { id: "it-IT-ElsaNeural", name: "Elsa (Italian - Italy)" },
        { id: "pt-BR-FranciscaNeural", name: "Francisca (Portuguese - Brazil)" },
        { id: "ja-JP-NanamiNeural", name: "Nanami (Japanese - Japan)" },
        { id: "ko-KR-SunHiNeural", name: "Sun-Hi (Korean - Korea)" },
        { id: "zh-CN-XiaoxiaoNeural", name: "Xiaoxiao (Chinese - Mandarin)" }
      ]
    }
  ];

  // Samples
  const sampleTexts = [
    "Welcome to another deep dive! In this video, we uncover the fascinating untold story of how one groundbreaking invention changed the course of modern history forever. Stick around to the very end as things get really interesting.",
    "Artificial intelligence is no longer science fiction. Across medical labs, creative studios, and engineering hubs, algorithms are learning to compose, compute, and solve problems once thought impossible.",
    "Why do big empires eventually collapse? Throughout world history, economic stagnation, overexpansion, and resource exhaustion have repeatedly brought down even the mightiest civilizations. Here is what we can learn."
  ];

  // 1. Check Backend Connectivity
  async function checkBackend() {
    try {
      const res = await fetch("/api/health", { method: "GET" });
      if (res.ok) {
        backendOnline = true;
        backendStatus.className = "status-indicator";
        backendStatus.innerHTML = `<span class="status-dot"></span><span class="status-text">Studio Backend Connected</span>`;
        return;
      }
    } catch (e) {
      // Backend not running (opened static file)
    }
    backendOnline = false;
    backendStatus.className = "status-indicator offline";
    backendStatus.innerHTML = `<span class="status-dot" style="background:#f59e0b;box-shadow:0 0 10px #f59e0b;"></span><span class="status-text">Browser Engine Active</span>`;
  }

  checkBackend();

  // 2. Load Voices for Browser Engine
  function populateBrowserVoices() {
    if (!synth) return;
    browserVoices = synth.getVoices().sort((a, b) => a.name.localeCompare(b.name));
    if (currentEngine !== "browser") return;

    voiceSelect.innerHTML = "";
    if (browserVoices.length === 0) {
      voiceSelect.innerHTML = `<option value="">Default System Voice</option>`;
      return;
    }

    browserVoices.forEach((voice, index) => {
      const option = document.createElement("option");
      option.value = index;
      option.textContent = `${voice.name} (${voice.lang})${voice.default ? " — Default" : ""}`;
      voiceSelect.appendChild(option);
    });
  }

  function populateNeuralVoices() {
    voiceSelect.innerHTML = "";
    neuralVoiceCategories.forEach(cat => {
      const optgroup = document.createElement("optgroup");
      optgroup.label = cat.group;
      cat.voices.forEach(v => {
        const option = document.createElement("option");
        option.value = v.id;
        option.textContent = v.name;
        optgroup.appendChild(option);
      });
      voiceSelect.appendChild(optgroup);
    });
    // Default to Christopher (the iconic documentary narrator)
    voiceSelect.value = "en-US-ChristopherNeural";
  }

  function loadBrowserVoicesWithRetry() {
    if (!synth) return;
    const voices = synth.getVoices();
    if (voices && voices.length > 0) {
      browserVoices = voices.sort((a, b) => a.name.localeCompare(b.name));
      if (currentEngine === "browser") {
        populateBrowserVoices();
      }
    }
  }

  if (window.speechSynthesis) {
    window.speechSynthesis.addEventListener("voiceschanged", loadBrowserVoicesWithRetry);
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = loadBrowserVoicesWithRetry;
    }
    // Chrome asynchronous voice loading fix
    let pollCount = 0;
    const pollInterval = setInterval(() => {
      pollCount++;
      loadBrowserVoicesWithRetry();
      if ((browserVoices && browserVoices.length > 0) || pollCount > 15) {
        clearInterval(pollInterval);
      }
    }, 250);
  }

  // Populate Neural Voices on initial load
  populateNeuralVoices();

  // Audio Player Event Listeners for Neural TTS
  audioPlayer.onplay = () => {
    isSpeaking = true;
    isPaused = false;
    visualizer.classList.remove("hidden");
    btnPause.disabled = false;
    btnStop.disabled = false;
    btnPause.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="4" height="16"></rect><rect x="14" y="4" width="4" height="16"></rect></svg> Pause`;
  };

  audioPlayer.onpause = () => {
    if (!audioPlayer.ended) {
      isPaused = true;
      visualizer.classList.add("hidden");
      btnPause.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"></polygon></svg> Resume`;
    }
  };

  audioPlayer.onended = () => {
    stopSpeaking();
  };

  audioPlayer.onerror = () => {
    stopSpeaking();
  };

  // 3. Engine Switching
  engineBrowserBtn.addEventListener("click", () => {
    currentEngine = "browser";
    engineBrowserBtn.classList.add("active");
    engineNeuralBtn.classList.remove("active");
    document.getElementById("pitch-container").style.display = "flex";
    playText.textContent = "Speak Now";
    populateBrowserVoices();
  });

  engineNeuralBtn.addEventListener("click", () => {
    currentEngine = "neural";
    engineNeuralBtn.classList.add("active");
    engineBrowserBtn.classList.remove("active");
    document.getElementById("pitch-container").style.display = "none";
    playText.textContent = "Generate & Play Audio";
    populateNeuralVoices();
  });

  // 4. Sliders Live Feedback
  rateSlider.addEventListener("input", (e) => {
    rateValue.textContent = `${parseFloat(e.target.value).toFixed(1)}x`;
    audioPlayer.playbackRate = parseFloat(e.target.value);
    updateStats();
  });

  pitchSlider.addEventListener("input", (e) => {
    pitchValue.textContent = parseFloat(e.target.value).toFixed(1);
  });

  volumeSlider.addEventListener("input", (e) => {
    const vol = parseFloat(e.target.value);
    volumeValue.textContent = `${Math.round(vol * 100)}%`;
    audioPlayer.volume = vol;
  });

  // 5. Text Statistics
  function updateStats() {
    const text = textInput.value.trim();
    const chars = text.length;
    const words = text ? text.split(/\s+/).length : 0;
    const rate = parseFloat(rateSlider.value) || 1.0;
    // Average 150 words per minute at 1.0x rate
    const seconds = words > 0 ? Math.ceil((words / (150 * rate)) * 60) : 0;

    charCount.textContent = `${chars.toLocaleString()} characters`;
    wordCount.textContent = `${words.toLocaleString()} words`;
    estTime.textContent = seconds < 60 ? `Est. ${seconds}s` : `Est. ${Math.floor(seconds / 60)}m ${seconds % 60}s`;
  }

  textInput.addEventListener("input", updateStats);

  // 6. Quick Tool Buttons
  btnClear.addEventListener("click", () => {
    textInput.value = "";
    updateStats();
    stopSpeaking();
  });

  let sampleIdx = 0;
  btnSample.addEventListener("click", () => {
    textInput.value = sampleTexts[sampleIdx % sampleTexts.length];
    sampleIdx++;
    updateStats();
  });

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (event) => {
      textInput.value = event.target.result;
      updateStats();
    };
    reader.readAsText(file);
  });

  // 7. Speech Control: Browser Synthesis
  function speakBrowser(text) {
    if (!synth) {
      alert("Speech synthesis is not supported in this browser.");
      return;
    }

    synth.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    const selectedVoiceIndex = voiceSelect.value;
    if (browserVoices[selectedVoiceIndex]) {
      utterance.voice = browserVoices[selectedVoiceIndex];
    }

    utterance.rate = parseFloat(rateSlider.value);
    utterance.pitch = parseFloat(pitchSlider.value);
    utterance.volume = parseFloat(volumeSlider.value);

    utterance.onstart = () => {
      isSpeaking = true;
      isPaused = false;
      visualizer.classList.remove("hidden");
      btnPlay.disabled = true;
      btnPause.disabled = false;
      btnStop.disabled = false;
    };

    utterance.onend = () => {
      stopSpeaking();
    };

    utterance.onerror = (e) => {
      console.error("SpeechSynthesis error:", e);
      stopSpeaking();
    };

    synth.speak(utterance);
  }

  // 8. Speech Control: Neural Backend Synthesis
  async function generateNeuralAudio(text, autoPlay = true) {
    visualizer.classList.remove("hidden");
    btnPlay.disabled = true;
    btnDownload.disabled = true;

    const voice = voiceSelect.value || "en-US-JennyNeural";
    const rateOffset = Math.round((parseFloat(rateSlider.value) - 1.0) * 100);
    const rateStr = rateOffset >= 0 ? `+${rateOffset}%` : `${rateOffset}%`;

    try {
      const response = await fetch("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: text,
          engine: "edge",
          voice: voice,
          rate: rateStr
        })
      });

      if (!response.ok) {
        throw new Error(await response.text() || "Failed to generate audio from backend");
      }

      const blob = await response.blob();
      const audioUrl = URL.createObjectURL(blob);

      audioPlayer.src = audioUrl;
      audioContainer.classList.remove("hidden");

      if (autoPlay) {
        audioPlayer.play();
      }

      // Prepare download
      btnDownload.onclick = () => {
        const a = document.createElement("a");
        a.href = audioUrl;
        a.download = `voicecraft_${Date.now()}.mp3`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
      };
    } catch (err) {
      console.warn("Backend unavailable or failed. Falling back to browser speech:", err);
      // Fallback to browser synthesis
      speakBrowser(text);
    } finally {
      btnPlay.disabled = false;
      btnDownload.disabled = false;
      if (audioPlayer.paused) {
        visualizer.classList.add("hidden");
      }
    }
  }

  function stopSpeaking() {
    if (synth) synth.cancel();
    if (audioPlayer) {
      audioPlayer.pause();
      audioPlayer.currentTime = 0;
    }
    isSpeaking = false;
    isPaused = false;
    visualizer.classList.add("hidden");
    btnPlay.disabled = false;
    btnPause.disabled = true;
    btnStop.disabled = true;
    btnPause.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="4" height="16"></rect><rect x="14" y="4" width="4" height="16"></rect></svg> Pause`;
  }

  // 9. Main Action Handlers
  btnPlay.addEventListener("click", () => {
    const text = textInput.value.trim();
    if (!text) {
      alert("Please enter some text to speak.");
      textInput.focus();
      return;
    }

    if (currentEngine === "neural" && backendOnline) {
      generateNeuralAudio(text, true);
    } else {
      speakBrowser(text);
    }
  });

  btnPause.addEventListener("click", () => {
    // 1. If Neural audio is active
    if (audioPlayer.src && !audioPlayer.ended && audioPlayer.duration > 0) {
      if (!audioPlayer.paused) {
        audioPlayer.pause();
      } else {
        audioPlayer.play();
      }
      return;
    }

    // 2. If Browser Speech is active
    if (!synth) return;
    if (isSpeaking && !isPaused) {
      synth.pause();
      isPaused = true;
      btnPause.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"></polygon></svg> Resume`;
      visualizer.classList.add("hidden");
    } else if (isPaused) {
      synth.resume();
      isPaused = false;
      btnPause.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="6" y="4" width="4" height="16"></rect><rect x="14" y="4" width="4" height="16"></rect></svg> Pause`;
      visualizer.classList.remove("hidden");
    }
  });

  btnStop.addEventListener("click", stopSpeaking);

  btnDownload.addEventListener("click", () => {
    const text = textInput.value.trim();
    if (!text) {
      alert("Please enter some text first.");
      return;
    }
    generateNeuralAudio(text, false);
  });

  // 10. Keyboard Shortcuts
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      btnPlay.click();
    } else if (e.key === "Escape") {
      stopSpeaking();
    }
  });

  // 11. Authentication & Saved Scripts System
  const btnOpenLogin = document.getElementById("btn-open-login");
  const userProfileBadge = document.getElementById("user-profile-badge");
  const userAvatarChar = document.getElementById("user-avatar-char");
  const userEmailText = document.getElementById("user-email-text");
  const btnLogout = document.getElementById("btn-logout");
  const btnSaveScript = document.getElementById("btn-save-script");
  const btnOpenLibrary = document.getElementById("btn-open-library");

  const authModal = document.getElementById("auth-modal");
  const btnCloseModal = document.getElementById("btn-close-modal");
  const modalTitle = document.getElementById("modal-title");
  const tabLogin = document.getElementById("tab-login");
  const tabRegister = document.getElementById("tab-register");
  const authForm = document.getElementById("auth-form");
  const authEmail = document.getElementById("auth-email");
  const authPassword = document.getElementById("auth-password");
  const authErrorMsg = document.getElementById("auth-error-msg");
  const btnAuthSubmit = document.getElementById("btn-auth-submit");

  const libraryModal = document.getElementById("library-modal");
  const btnCloseLibrary = document.getElementById("btn-close-library");
  const scriptsList = document.getElementById("scripts-list");

  let authMode = "login"; // 'login' or 'register'
  let currentUser = null;
  let authToken = localStorage.getItem("voicecraft_auth_token") || null;

  function updateAuthUI() {
    if (currentUser) {
      btnOpenLogin.classList.add("hidden");
      userProfileBadge.classList.remove("hidden");
      userEmailText.textContent = currentUser.email;
      userAvatarChar.textContent = currentUser.email.charAt(0).toUpperCase();
    } else {
      btnOpenLogin.classList.remove("hidden");
      userProfileBadge.classList.add("hidden");
    }
  }

  async function checkUserSession() {
    if (!authToken) {
      updateAuthUI();
      return;
    }
    try {
      const res = await fetch("/api/auth/me", {
        headers: { "Authorization": `Bearer ${authToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        currentUser = data.user;
      } else {
        authToken = null;
        localStorage.removeItem("voicecraft_auth_token");
      }
    } catch (e) {
      console.warn("Session check offline:", e);
    }
    updateAuthUI();
  }

  checkUserSession();

  // Modal Open / Close
  function openAuthModal(mode = "login") {
    authMode = mode;
    authErrorMsg.classList.add("hidden");
    authEmail.value = "";
    authPassword.value = "";
    if (mode === "login") {
      tabLogin.classList.add("active");
      tabRegister.classList.remove("active");
      modalTitle.textContent = "Sign In to VoiceCraft";
      btnAuthSubmit.textContent = "Sign In";
    } else {
      tabRegister.classList.add("active");
      tabLogin.classList.remove("active");
      modalTitle.textContent = "Create an Account";
      btnAuthSubmit.textContent = "Create Account";
    }
    authModal.classList.remove("hidden");
    authEmail.focus();
  }

  function closeAuthModal() {
    authModal.classList.add("hidden");
  }

  btnOpenLogin.addEventListener("click", () => openAuthModal("login"));
  btnCloseModal.addEventListener("click", closeAuthModal);
  authModal.addEventListener("click", (e) => {
    if (e.target === authModal) closeAuthModal();
  });

  tabLogin.addEventListener("click", () => openAuthModal("login"));
  tabRegister.addEventListener("click", () => openAuthModal("register"));

  // Form Submit
  authForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    authErrorMsg.classList.add("hidden");
    btnAuthSubmit.disabled = true;

    const endpoint = authMode === "login" ? "/api/auth/login" : "/api/auth/register";
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: authEmail.value.trim(),
          password: authPassword.value
        })
      });

      const data = await res.json();
      if (!res.ok || data.error) {
        authErrorMsg.textContent = data.error || "Authentication failed.";
        authErrorMsg.classList.remove("hidden");
      } else {
        authToken = data.token;
        currentUser = data.user;
        localStorage.setItem("voicecraft_auth_token", authToken);
        updateAuthUI();
        closeAuthModal();
      }
    } catch (err) {
      authErrorMsg.textContent = "Could not connect to server. Please ensure server is running.";
      authErrorMsg.classList.remove("hidden");
    } finally {
      btnAuthSubmit.disabled = false;
    }
  });

  // Logout
  btnLogout.addEventListener("click", async () => {
    if (authToken) {
      try {
        await fetch("/api/auth/logout", {
          method: "POST",
          headers: { "Authorization": `Bearer ${authToken}` }
        });
      } catch (e) {}
    }
    authToken = null;
    currentUser = null;
    localStorage.removeItem("voicecraft_auth_token");
    updateAuthUI();
  });

  // Save Script
  btnSaveScript.addEventListener("click", async () => {
    const text = textInput.value.trim();
    if (!text) {
      alert("Please write or paste a script first before saving!");
      return;
    }

    if (!currentUser) {
      openAuthModal("register");
      authErrorMsg.textContent = "Sign in or create a free account to save your scripts!";
      authErrorMsg.classList.remove("hidden");
      return;
    }

    const defaultTitle = text.slice(0, 30).split("\n")[0] + "...";
    const title = prompt("Enter a title for this script:", defaultTitle);
    if (title === null) return; // User cancelled

    try {
      const res = await fetch("/api/scripts", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${authToken}`
        },
        body: JSON.stringify({
          title: title || defaultTitle,
          content: text,
          voice: voiceSelect.value || ""
        })
      });

      const data = await res.json();
      if (res.ok) {
        alert("✔ Script saved successfully to your Library!");
      } else {
        alert("Error saving script: " + (data.error || "Unknown error"));
      }
    } catch (e) {
      alert("Error saving script. Is the server running?");
    }
  });

  // Library & Saved Scripts Modal
  async function loadLibrary() {
    libraryModal.classList.remove("hidden");
    scriptsList.innerHTML = `<div class="empty-state">Loading your saved scripts...</div>`;

    try {
      const res = await fetch("/api/scripts", {
        headers: { "Authorization": `Bearer ${authToken}` }
      });
      const data = await res.json();
      if (!res.ok || !data.scripts || data.scripts.length === 0) {
        scriptsList.innerHTML = `<div class="empty-state">No saved scripts yet. Click "Save Script" on the editor to save your work!</div>`;
        return;
      }

      scriptsList.innerHTML = "";
      data.scripts.forEach(script => {
        const item = document.createElement("div");
        item.className = "script-item";
        const dateStr = new Date(script.created_at * 1000).toLocaleDateString();

        item.innerHTML = `
          <div class="script-info">
            <span class="script-title">${escapeHtml(script.title)}</span>
            <span class="script-snippet">${escapeHtml(script.content.slice(0, 80))}...</span>
            <span class="script-meta">Saved on ${dateStr} • Voice: ${escapeHtml(script.voice || "Default")}</span>
          </div>
          <div class="script-actions">
            <button class="btn-tool highlight btn-load-script" title="Load script into editor">Load</button>
            <button class="btn-tool danger btn-delete-script" title="Delete script">Delete</button>
          </div>
        `;

        item.querySelector(".btn-load-script").addEventListener("click", () => {
          textInput.value = script.content;
          if (script.voice) {
            voiceSelect.value = script.voice;
          }
          updateStats();
          libraryModal.classList.add("hidden");
        });

        item.querySelector(".btn-delete-script").addEventListener("click", async () => {
          if (!confirm(`Delete "${script.title}"?`)) return;
          try {
            await fetch(`/api/scripts/delete/${script.id}`, {
              method: "POST",
              headers: { "Authorization": `Bearer ${authToken}` }
            });
            loadLibrary();
          } catch (e) {
            alert("Failed to delete script.");
          }
        });

        scriptsList.appendChild(item);
      });
    } catch (e) {
      scriptsList.innerHTML = `<div class="empty-state">Could not load library. Please check server connection.</div>`;
    }
  }

  function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  btnOpenLibrary.addEventListener("click", loadLibrary);
  btnCloseLibrary.addEventListener("click", () => libraryModal.classList.add("hidden"));
  libraryModal.addEventListener("click", (e) => {
    if (e.target === libraryModal) libraryModal.classList.add("hidden");
  });

  // Default sample
  btnSample.click();
});
