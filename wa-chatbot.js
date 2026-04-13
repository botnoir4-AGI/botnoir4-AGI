/**
UMBRA WA GATEWAY v2.1 — FIXED CHROME DETECTION
Pure endpoint — semua lewat Server Hub (port 8000)
Memory, context, skill, eksekusi — semua dihandle Server via /inject
*/
const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const axios  = require('axios');
const fs     = require('fs');
const path   = require('path');
const mime   = require('mime-types');
const pdfParse = require('pdf-parse');

// ==========================================
// KONFIGURASI
// ==========================================
const OWNER_NUMBERS = [
  "6282219173977@c.us",
  "6282219173977@lid",
  "142391151431814@c.us",
  "142391151431814@lid"
];

const SERVER_URL = "http://localhost:8000";
const TEMP_DIR = path.join("C:", "UMBRA_CORE", "TEMP_INBOX");
if (!fs.existsSync(TEMP_DIR)) fs.mkdirSync(TEMP_DIR, { recursive: true });

// ==========================================
// AUTO-DETECT CHROME PATH (WINDOWS)
// ==========================================
function findChromePath() {
  const possiblePaths = [
    // Chrome stable
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    process.env.LOCALAPPDATA + "\\Google\\Chrome\\Application\\chrome.exe",
    // Chrome Beta
    "C:\\Program Files\\Google\\Chrome Beta\\Application\\chrome.exe",
    // Edge (bisa juga dipakai)
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  ];
  
  for (const p of possiblePaths) {
    if (p && fs.existsSync(p)) {
      console.log(`[CHROME] Found: ${p}`);
      return p;
    }
  }
  // Jika tidak ditemukan, return undefined → Puppeteer pakai Chromium internal
  console.warn("[CHROME] Not found in common paths. Using Puppeteer bundled Chromium.");
  return undefined;
}

const chromePath = findChromePath();

function getSessionId(senderId) {
  return "wa_" + senderId.replace(/[^a-z0-9]/gi, "_").slice(0, 20);
}

// ==========================================
// FILE READER
// ==========================================
async function readAttachment(filePath) {
  if (!filePath || !fs.existsSync(filePath)) return "";
  try {
    const mimeType = mime.lookup(filePath) || "";
    if (mimeType === "application/pdf") {
      const pdfData = await pdfParse(fs.readFileSync(filePath));
      return `[PDF CONTENT]\n${pdfData.text.slice(0, 4000)}\n[/PDF]`;
    }
    if (mimeType.startsWith("text/") || mimeType.includes("json") || mimeType.includes("csv")) {
      return `[FILE CONTENT]\n${fs.readFileSync(filePath, "utf-8").slice(0, 4000)}\n[/FILE]`;
    }
    if (mimeType.startsWith("image/")) {
      return `[IMAGE_BASE64:${mimeType}]\n${fs.readFileSync(filePath).toString("base64").slice(0, 8000)}`;
    }
    return `[FILE: ${path.basename(filePath)} — ${mimeType}]`;
  } catch (e) {
    return `[FILE_READ_ERROR: ${e.message}]`;
  }
}

// ==========================================
// CORE: Kirim ke Server Hub
// ==========================================
async function askServer(senderId, question, fileContent = "") {
  const sid = getSessionId(senderId);
  const fullQuestion = fileContent ? `${question}\n\n${fileContent}` : question;

  try {
    const res = await axios.post(`${SERVER_URL}/inject`, {
      command: fullQuestion,
      session_id: sid,
    }, {
      timeout: 300000,
      responseType: "text",
      transformResponse: [(data) => data]
    });

    const raw = res.data || "";
    if (raw.includes("[UMBRA_EXEC_START]")) {
      const parts = raw.split("[UMBRA_EXEC_START]");
      const textPart = parts[0].trim();
      const execRaw = parts[1] || "";
      const execResult = execRaw.replace("[UMBRA_EXEC_END]", "").trim();
      return { text: textPart, exec: execResult, sid };
    }
    return { text: raw.trim(), exec: null, sid };
  } catch (e) {
    console.error("[SERVER_ERR]", e.message);
    return { text: `[SERVER_ERROR] ${e.message}`, exec: null, sid };
  }
}

// ==========================================
// FORMAT PESAN WA
// ==========================================
function formatReply(text, exec) {
  let clean = text.replace(/\[SKILL HIT\].*?\n/g, "").trim();
  if (clean.length > 2000) clean = clean.slice(0, 2000) + "\n...[terpotong]";
  
  let reply = clean;
  if (exec) {
    const execClean = exec.slice(0, 1500);
    reply += `\n\n⚡ *EXEC RESULT*\n\`\`\`\n${execClean}\n\`\`\``;
  }
  return reply;
}

// ==========================================
// WHATSAPP CLIENT
// ==========================================
const client = new Client({
  authStrategy: new LocalAuth({ dataPath: "./.wwebjs_auth" }),
  puppeteer: {
    headless: true,
    // FIX: Gunakan path yang terdeteksi, atau biarkan undefined untuk pakai bundled Chromium
    executablePath: chromePath,
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-gpu",
      "--disable-dev-shm-usage",
      "--disable-accelerated-2d-canvas",
      "--no-first-run",
      "--no-zygote",
      "--single-process",
      "--disable-gl-drawing-for-tests"
    ],
  },
});

client.on("qr", (qr) => {
  console.log("\n[QR] Scan ini dengan WhatsApp:\n");
  qrcode.generate(qr, { small: true });
});

client.on("ready", async () => {
  console.log("\n============================================================");
  console.log(" UMBRA WA GATEWAY v2.1 — CHROME AUTO-DETECT");
  console.log(` Server : ${SERVER_URL}`);
  console.log(` Chrome : ${chromePath || "Bundled Chromium"}`);
  console.log(" Mode   : Memory Persisten via Session ID");
  console.log("============================================================\n");
  
  try {
    await axios.get(`${SERVER_URL}/health`, { timeout: 3000 });
    console.log("[HEALTH] Server OK — Koneksi ke Memory Hub stabil.");
  } catch (e) {
    console.warn("[HEALTH] Server tidak respond. Pastikan umbra_server berjalan di port 8000.");
  }
});

client.on("message_create", async (msg) => {
  if (msg.fromMe) return;
  if (msg.from.includes("@g.us")) return;
  if (msg.from.endsWith("@broadcast")) return;

  const senderId = msg.from;
  const isOwner = OWNER_NUMBERS.includes(senderId);
  const senderName = msg._data?.pushname || msg._data?.notifyName || senderId.split('@')[0];

  console.log(`\n[MSG] ${senderName} (${isOwner ? "OWNER" : "EXT"}) | ${msg.body?.slice(0, 60) || "(media)"}`);

  let attachmentPath = null;
  let fileContent = "";

  if (msg.hasMedia) {
    try {
      const media = await msg.downloadMedia();
      const ext = mime.extension(media.mimetype) || "bin";
      const fileName = `file_${Date.now()}.${ext}`;
      attachmentPath = path.join(TEMP_DIR, fileName);
      fs.writeFileSync(attachmentPath, media.data, { encoding: "base64" });
      fileContent = await readAttachment(attachmentPath);
    } catch (err) {
      console.error("[MEDIA_ERR]", err.message);
    }
  }

  try {
    const chat = await msg.getChat();
    await chat.sendStateTyping();

    const question = msg.body || "Analisa file ini.";
    const { text, exec, sid } = await askServer(senderId, question, fileContent);
    const reply = formatReply(text, exec);
    
    await msg.reply(reply);
    console.log(`[REPLY] Sent to ${senderName} | Session: ${sid}`);

    if (attachmentPath && fs.existsSync(attachmentPath)) {
      setTimeout(() => { try { fs.unlinkSync(attachmentPath); } catch (e) {} }, 60000);
    }
  } catch (err) {
    console.error("[MSG_ERR]", err.message);
    try { await msg.reply(`[UMBRA] Error: ${err.message}`); } catch {}
  }
});

// ==========================================
// INIT
// ==========================================
console.log("[*] Menginisialisasi UMBRA WA Gateway v2.1...");
console.log(`[*] Server Hub: ${SERVER_URL}`);
console.log(`[*] Chrome Path: ${chromePath || "Auto (bundled Chromium)"}`);
console.log("[*] Mode: Pure endpoint — memory persisten via ChromaDB");

// Suppress punycode deprecation warning (harmless)
process.removeAllListeners('warning');
process.on('warning', (warning) => {
  if (warning.name !== 'DeprecationWarning' || !warning.message.includes('punycode')) {
    console.warn(warning);
  }
});

client.initialize();