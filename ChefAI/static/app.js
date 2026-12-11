let activeChatId = null;
const $ = (id) => document.getElementById(id);
const messagesEl = $("messages");
const welcomeEl = $("welcome");
const input = $("messageInput");

function addMessage(role, content) {
  welcomeEl.style.display = "none";
  const wrap = document.createElement("div");
  wrap.className = `message ${role}`;
  const icon = document.createElement("div");
  icon.className = "message-icon";
  icon.textContent = role === "user" ? "🙂" : "👨‍🍳";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;
  wrap.append(icon, bubble);
  messagesEl.appendChild(wrap);
  $("conversation").scrollTop = $("conversation").scrollHeight;
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    headers: {"Content-Type": "application/json"},
    ...options
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "خطایی رخ داد.");
  return data;
}

async function loadChats() {
  try {
    const chats = await request("/api/chats");
    $("chatList").replaceChildren();
    chats.forEach(chat => {
      const button = document.createElement("button");
      button.className = "chat-item" + (chat.id === activeChatId ? " active" : "");
      button.textContent = chat.title;
      button.onclick = () => openChat(chat.id);
      $("chatList").appendChild(button);
    });
  } catch (e) { console.error(e); }
}

async function openChat(id) {
  try {
    const chat = await request(`/api/chats/${id}`);
    activeChatId = id;
    messagesEl.replaceChildren();
    welcomeEl.style.display = chat.messages.length ? "none" : "block";
    chat.messages.forEach(m => addMessage(m.role === "user" ? "user" : "assistant", m.content));
    await loadChats();
  } catch (e) { alert(e.message); }
}

async function sendMessage(message) {
  const clean = message.trim();
  if (!clean) return;
  addMessage("user", clean);
  input.value = "";
  input.style.height = "auto";
  $("sendButton").disabled = true;
  const typing = document.createElement("div");
  typing.className = "typing";
  typing.textContent = "ChefAI در حال فکر کردن است…";
  messagesEl.appendChild(typing);
  try {
    const data = await request("/api/chat", {
      method: "POST",
      body: JSON.stringify({message: clean, chat_id: activeChatId})
    });
    activeChatId = data.chat_id;
    typing.remove();
    addMessage("assistant", data.answer);
    await loadChats();
  } catch (e) {
    typing.remove();
    addMessage("assistant", `خطا: ${e.message}`);
  } finally {
    $("sendButton").disabled = false;
    input.focus();
  }
}

$("chatForm").addEventListener("submit", e => {
  e.preventDefault();
  sendMessage(input.value);
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 130) + "px";
});
$("newChat").onclick = async () => {
  activeChatId = null;
  messagesEl.replaceChildren();
  welcomeEl.style.display = "block";
  await loadChats();
  input.focus();
};
document.querySelectorAll("[data-prompt]").forEach(button => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});

$("openSettings").onclick = async () => {
  try {
    const prefs = await request("/api/preferences");
    const form = $("preferencesForm");
    Object.entries(prefs).forEach(([key, value]) => {
      if (form.elements[key]) form.elements[key].value = value;
    });
    $("settingsModal").classList.add("open");
  } catch (e) { alert(e.message); }
};
$("closeSettings").onclick = () => $("settingsModal").classList.remove("open");
$("settingsModal").addEventListener("click", e => {
  if (e.target === $("settingsModal")) $("settingsModal").classList.remove("open");
});
$("preferencesForm").addEventListener("submit", async e => {
  e.preventDefault();
  const form = new FormData(e.target);
  const values = Object.fromEntries(form.entries());
  try {
    await request("/api/preferences", {method: "PUT", body: JSON.stringify(values)});
    $("saveStatus").textContent = "ترجیحات با موفقیت ذخیره شد.";
    setTimeout(() => $("settingsModal").classList.remove("open"), 900);
  } catch (err) { $("saveStatus").textContent = err.message; }
});

loadChats();
