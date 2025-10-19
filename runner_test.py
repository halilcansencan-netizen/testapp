import os
import time
import telebot
import threading
import sqlite3
from datetime import datetime
from contextlib import contextmanager
from collections import deque
from flask import Flask, render_template_string, request, redirect, jsonify
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ===================================================
# 🔧 BOT TOKENLERİ (isim + token)
# ===================================================
TOKENS = [
    {"name": "Betcio", "token": os.environ.get("BETCIO_TOKEN")},
    {"name": "MilliBahis", "token": os.environ.get("MILLIBAHIS_TOKEN")},
    {"name": "VİPSLOT", "token": os.environ.get("VIPSLOT_TOKEN")},
    {"name": "NESİNE", "token": os.environ.get("NESINE_TOKEN")},
    {"name": "ENBET", "token": os.environ.get("ENBET_TOKEN")},
    {"name": "BETPLAY", "token": os.environ.get("BETPLAY_TOKEN")},
    {"name": "BAHİSFAİR", "token": os.environ.get("BAHISFAIR_TOKEN")},
    {"name": "SONBAHİS", "token": os.environ.get("SONBAHIS_TOKEN")},
    {"name": "GAMEOFBET", "token": os.environ.get("GAMEOFBET_TOKEN")},
    {"name": "ATLASBET", "token": os.environ.get("ATLASBET_TOKEN")},
    {"name": "BETASUS", "token": os.environ.get("BETASUS_TOKEN")},
    {"name": "BETCİO", "token": os.environ.get("BETCIO2_TOKEN")},
]

# Token kontrolü - boş olanları filtrele
TOKENS = [bot for bot in TOKENS if bot["token"]]

DB_PATH   = "users.db"


UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ===================================================
# 🧱 VERİTABANI
# ===================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()
    # Kullanıcılar (global)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            join_date TEXT
        )
    """)
    # Her bot + kullanıcı için ayrı son mesaj id (silme için kritik)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS last_messages (
            bot_token TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            last_message_id INTEGER,
            PRIMARY KEY (bot_token, user_id)
        )
    """)
    conn.commit()
    conn.close()

@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        yield conn
    finally:
        conn.close()

# ===================================================
# 📜 LOG (panelde canlı akış için)
# ===================================================
LOG_MAX = 2000
_logs = deque(maxlen=LOG_MAX)
_log_seq = 0
_log_lock = threading.Lock()

def log_event(text: str):
    global _log_seq
    with _log_lock:
        _log_seq += 1
        stamp = datetime.now().strftime("%H:%M:%S")
        _logs.append({"seq": _log_seq, "ts": stamp, "text": text})

def get_logs_since(since_seq: int):
    with _log_lock:
        items = [it for it in _logs if it["seq"] > since_seq]
        return items, (_logs[-1]["seq"] if _logs else since_seq)

# ===================================================
# 🤖 BOTLAR (global referans; panel gönderiminde reuse)
# ===================================================
bots = {}  # token -> TeleBot instance

# ===================================================
# 💬 KAMPANYA METNİ + 2’li BUTON DİZİLİMİ
# ===================================================
def campaign_text():
    return (
        "🏛 *Casino ve Canlı Bahis Tutkunlarına Özel*\n"
        "En Popüler ve Editör Onaylı Güvenilir 21 Site Bağlantısı\n\n"
        "🏆 7/24 Kesintisiz En Yüksek RTP ve Canlı Bahis Oranları\n"
        "💸 Özel Bonuslar ve Promosyon Kodları\n"
        "🎁 Günlük Ödüller : Ücretsiz Çark ve Nakit ödüllerle dolu.\n"
        "🛡 Sadece Lisanslı Markalar\n\n"
        "⚡️ *Anlık proma:* [Web Sitemiz için Giriş](https://t2m.io/guncelgirisi)\n\n"
        "🔥 *En iyi 21 Lisanslı Site ve Fırsatlara Göz Atın!* 👇🏻"
    )

def build_keyboard_two_columns():
    sites = [
        ("🍀 NESİNECASINO", "https://t2m.io/hwd"),
        ("💙 BETZULA", "https://t2m.io/hwd"),
        ("🌟 TAMBET", "https://t2m.io/hwd"),
        ("🎲 CASINOROYAL", "https://t2m.io/hwd"),
        ("🔶 ATLASBET", "https://t2m.io/hwd"),
        ("🦋 BETPLAY", "https://t2m.io/hwd"),
        ("🎲 CASINOBONANZA", "https://t2m.io/hwd"),
        ("🐝 ALOBET", "https://t2m.io/hwd"),
        ("🔱 BETASUS", "https://t2m.io/hwd"),
        ("⚜️ CASINOPOP", "https://t2m.io/hwd"),
        ("✨ BAHİSFAİR", "https://t2m.io/hwd"),
        ("🐋 MEYBET", "https://t2m.io/hwd"),
        ("🌗 SONBAHİS", "https://t2m.io/hwd"),
        ("💎 LUXBET", "https://t2m.io/hwd"),
        ("🇹🇷 MİLLİBAHİS", "https://t2m.io/hwd"),
        ("🐎 GAMEOFBET", "https://t2m.io/hwd"),
        ("📗 CASİBOX", "https://t2m.io/hwd"),
        ("🚀 ENBET", "https://t2m.io/hwd"),
        ("🔮 CASİNOMİLYON", "https://t2m.io/hwd"),
        ("🍒 VIPSLOT", "https://t2m.io/hwd"),
        ("🔱 BETCIO", "https://t2m.io/hwd"),
    ]
    kb = InlineKeyboardMarkup()
    for i in range(0, len(sites), 2):
        if i + 1 < len(sites):
            kb.row(
                InlineKeyboardButton(sites[i][0], url=sites[i][1]),
                InlineKeyboardButton(sites[i+1][0], url=sites[i+1][1])
            )
        else:
            kb.row(InlineKeyboardButton(sites[i][0], url=sites[i][1]))
    return kb

# ===================================================
# 🧠 PER-BOT SON MESAJ ID
# ===================================================
def get_last_msg(conn, bot_token, user_id):
    cur = conn.cursor()
    cur.execute("SELECT last_message_id FROM last_messages WHERE bot_token=? AND user_id=?", (bot_token, user_id))
    row = cur.fetchone()
    return row[0] if row else None

def set_last_msg(conn, bot_token, user_id, msg_id):
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO last_messages(bot_token, user_id, last_message_id)
        VALUES (?, ?, ?)
        ON CONFLICT(bot_token, user_id) DO UPDATE SET last_message_id=excluded.last_message_id
    """, (bot_token, user_id, msg_id))
    conn.commit()

# ===================================================
# 🔁 PERİYODİK SİL + YENİDEN GÖNDER (120 sn)
# ===================================================
def send_periodic_messages(bot: telebot.TeleBot, bot_name: str, bot_token: str):
    while True:
        with db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM users")
            user_ids = [r[0] for r in cur.fetchall()]

        for uid in user_ids:
            # Önceki mesajı sil
            try:
                with db() as conn:
                    last_id = get_last_msg(conn, bot_token, uid)
                if last_id:
                    bot.delete_message(uid, last_id)
                    log_event(f"{bot_name} → {uid} önceki mesaj silindi 🗑️")
            except Exception as e:
                # Sessiz geç—we don't want to spam logs
                pass

            # Yeni mesaj
            try:
                msg = bot.send_message(
                    uid,
                    campaign_text(),
                    parse_mode="Markdown",
                    reply_markup=build_keyboard_two_columns(),
                    disable_web_page_preview=True
                )
                with db() as conn:
                    set_last_msg(conn, bot_token, uid, msg.message_id)
                log_event(f"{bot_name} → {uid} kampanya gönderildi ✅")
            except Exception as e:
                log_event(f"{bot_name} → {uid} HATA: {e}")
            time.sleep(0.04)  # rate-limit saygı
        time.sleep(3600)  # 1 saat (3600 saniye)

# ===================================================
# 🤖 BOT BAŞLAT (/start)
# ===================================================
def start_bot(bot_name: str, token: str):
    bot = telebot.TeleBot(token)
    bots[token] = bot

    @bot.message_handler(commands=["start"])
    def start_cmd(message):
        uid = message.chat.id
        username = message.from_user.username
        join_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with db() as conn:
            cur = conn.cursor()
            cur.execute("INSERT OR IGNORE INTO users (user_id, username, join_date) VALUES (?, ?, ?)",
                        (uid, username, join_date))
            conn.commit()

        try:
            msg = bot.send_message(
                uid,
                campaign_text(),
                parse_mode="Markdown",
                reply_markup=build_keyboard_two_columns(),
                disable_web_page_preview=True
            )
            with db() as conn:
                set_last_msg(conn, token, uid, msg.message_id)
            log_event(f"{bot_name} → {uid} /start gönderildi ✅")
        except Exception as e:
            log_event(f"{bot_name} → {uid} /start HATASI: {e}")

    log_event(f"{bot_name} başlatıldı 🟢")
    threading.Thread(target=send_periodic_messages, args=(bot, bot_name, token), daemon=True).start()
    bot.polling(none_stop=True)

# ===================================================
# 🌐 PANEL (Tema seçici + Canlı log + Çoklu medya)
# ===================================================
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

PANEL_HTML = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Telegram Broadcast Control</title>
<style>
  :root {
    --bg:#0f111a; --fg:#e6e6e6; --card:rgba(255,255,255,0.06);
    --acc1:#7b2ff7; --acc2:#f107a3; --muted:#9aa0a6; --term:#0b0d14;
  }
  body.theme-cyberpunk { --bg:#0a0a0a; --fg:#fafafa; --card:rgba(255,255,255,0.08); --acc1:#ffde57; --acc2:#8a2be2; --term:#0b0b0b;}
  body.theme-matrix    { --bg:#000; --fg:#00ff99; --card:rgba(0,255,153,0.08); --acc1:#00ff99; --acc2:#00ff55; --term:#001a12;}
  body.theme-minimal   { --bg:#121212; --fg:#ffffff; --card:rgba(255,255,255,0.05); --acc1:#4dd0e1; --acc2:#90caf9; --term:#101010;}

  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--fg);font-family:Inter,system-ui,Segoe UI,Roboto,Arial}
  header{display:flex;align-items:center;justify-content:space-between;padding:16px 22px;border-bottom:1px solid rgba(255,255,255,.06);
    background:linear-gradient(90deg,var(--acc1),var(--acc2));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
  .brand{font-weight:800;font-size:22px}
  .theme{display:flex;gap:8px;align-items:center;color:var(--fg);-webkit-text-fill-color:initial}
  select{background:var(--card);color:var(--fg);border:1px solid rgba(255,255,255,.1);padding:6px 8px;border-radius:8px}

  .container{max-width:1100px;margin:24px auto;padding:0 16px;display:grid;gap:20px;grid-template-columns:1.2fr .8fr}
  .card{background:var(--card);border-radius:16px;padding:18px;box-shadow:0 8px 20px rgba(0,0,0,.25);backdrop-filter:blur(10px)}
  h2{margin:6px 0 14px 0;font-size:18px;opacity:.95}
  label{font-size:13px;color:var(--muted)}
  textarea,input[type=file]{width:100%;background:#151826;color:var(--fg);border:1px solid rgba(255,255,255,.08);border-radius:12px;padding:12px;outline:none}
  .row{display:grid;gap:12px}
  .btn{background:linear-gradient(90deg,var(--acc1),var(--acc2));color:#fff;border:none;padding:12px 16px;border-radius:12px;cursor:pointer;font-weight:700;width:100%;
       transition:transform .15s ease}
  .btn:hover{transform:translateY(-1px)}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th,td{padding:10px 8px;border-bottom:1px solid rgba(255,255,255,.07);text-align:left}
  th{color:var(--muted);font-weight:600}
  tr:hover{background:rgba(255,255,255,.03)}
  .terminal{background:var(--term);color:#b8c1ec;font-family:ui-monospace,Menlo,Consolas,monospace;height:350px;overflow:auto;border-radius:12px;padding:12px;border:1px solid rgba(255,255,255,.1)}
  .pill{padding:2px 8px;border-radius:999px;font-size:12px;border:1px solid rgba(255,255,255,.15)}
  .grid2{display:grid;gap:20px;grid-template-columns:1fr 1fr}
  .muted{color:var(--muted);font-size:12px}
</style>
</head>
<body>
<header>
  <div class="brand">Telegram Broadcast Control</div>
  <div class="theme">
    <label>Tema:</label>
    <select id="themePicker">
      <option value="default">Default Dark</option>
      <option value="cyberpunk">Cyberpunk</option>
      <option value="matrix">Matrix</option>
      <option value="minimal">Minimal Dark</option>
    </select>
  </div>
</header>

<div class="container">
  <div class="card">
    <h2>📤 Yeni Kampanya</h2>
    <form method="POST" enctype="multipart/form-data">
      <div class="row">
        <label>Mesaj (caption olarak eklenir — isteğe bağlı):</label>
        <textarea name="message" rows="4" placeholder="Kampanya metnini yaz..."></textarea>
      </div>
      <div class="row">
        <label>Medya (birden fazla görsel/video seçebilirsin):</label>
        <input type="file" name="medias" accept="image/*,video/*" multiple>
        <span class="muted">Desteklenen: JPG/PNG/WEBP/GIF ve MP4/MOV (Telegram destekli formatlar)</span>
      </div>
      <button class="btn" type="submit">🚀 Tüm Kayıtlara Gönder</button>
    </form>
  </div>

  <div class="card">
    <h2>🧠 Canlı Gönderim Akışı</h2>
    <div id="terminal" class="terminal"></div>
    <div class="muted" style="margin-top:8px;">Gönderimler, silmeler ve hatalar burada canlı akacaktır.</div>
  </div>

  <div class="card grid2" style="grid-column: 1 / span 2;">
    <div>
      <h2>🤖 Botlar</h2>
      <table>
        <thead><tr><th>Ad</th><th>Token</th><th>Durum</th></tr></thead>
        <tbody>
          {% for b in bots %}
          <tr>
            <td>{{ b.name }}</td>
            <td class="muted">{{ b.token[:28] }}...</td>
            <td><span class="pill">🟢 Aktif</span></td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
    <div>
      <h2>👥 Kullanıcılar</h2>
      <table>
        <thead><tr><th>#</th><th>Username</th><th>Chat ID</th><th>Kayıt</th></tr></thead>
        <tbody>
          {% for u in users %}
          <tr>
            <td>{{ loop.index }}</td>
            <td>{{ u[1] or '—' }}</td>
            <td>{{ u[0] }}</td>
            <td class="muted">{{ u[2] or '—' }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>

<script>
  // Tema seçici (localStorage)
  const picker = document.getElementById('themePicker');
  const saved = localStorage.getItem('theme') || 'default';
  picker.value = saved; applyTheme(saved);
  picker.addEventListener('change', ()=>{ localStorage.setItem('theme', picker.value); applyTheme(picker.value); });
  function applyTheme(v){
    document.body.classList.remove('theme-cyberpunk','theme-matrix','theme-minimal');
    if(v==='cyberpunk')document.body.classList.add('theme-cyberpunk');
    else if(v==='matrix')document.body.classList.add('theme-matrix');
    else if(v==='minimal')document.body.classList.add('theme-minimal');
  }

  // Canlı log polling
  let lastSeq = 0;
  async function poll(){
    try{
      const res = await fetch('/api/logs?since='+lastSeq);
      const data = await res.json();
      const term = document.getElementById('terminal');
      data.items.forEach(it=>{
        const line=document.createElement('div');
        line.textContent = '['+it.ts+'] '+it.text;
        term.appendChild(line);
      });
      if(data.items.length){
        lastSeq = data.latest;
        term.scrollTop = term.scrollHeight;
      }
    }catch(e){}
    setTimeout(poll, 1200);
  }
  poll();
</script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        msg_text = request.form.get("message") or ""
        files = request.files.getlist("medias")

        # uploadları diske kaydet (panelden çoklu gönderim için)
        saved_paths = []
        for f in files:
            if not f or f.filename == "": continue
            safe = f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}_{f.filename}"
            path = os.path.join(app.config["UPLOAD_FOLDER"], safe)
            f.save(path)
            saved_paths.append(path)

        with db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM users")
            users = [row[0] for row in cur.fetchall()]

        # tüm botlar → tüm kullanıcılar
        for info in TOKENS:
            token = info["token"]
            name  = info["name"]
            bot   = bots.get(token) or telebot.TeleBot(token)

            for uid in users:
                try:
                    if saved_paths:
                        first = True
                        for media_path in saved_paths:
                            ext = os.path.splitext(media_path)[1].lower()
                            if ext in [".jpg",".jpeg",".png",".webp",".gif"]:
                                if first:
                                    bot.send_photo(uid, open(media_path, "rb"), caption=msg_text)
                                    first = False
                                else:
                                    bot.send_photo(uid, open(media_path, "rb"))
                            else:
                                if first:
                                    bot.send_video(uid, open(media_path, "rb"), caption=msg_text)
                                    first = False
                                else:
                                    bot.send_video(uid, open(media_path, "rb"))
                            log_event(f"{name} → {uid} medya gönderildi: {os.path.basename(media_path)} ✅")
                            time.sleep(0.04)
                    else:
                        bot.send_message(uid, msg_text or "(boş mesaj)")
                        log_event(f"{name} → {uid} metin gönderildi ✅")
                        time.sleep(0.03)
                except Exception as e:
                    log_event(f"{name} → {uid} gönderim HATASI: {e}")

        return redirect("/")

    # GET: panel verileri
    with db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id, username, join_date FROM users ORDER BY join_date DESC")
        users = cur.fetchall()
    return render_template_string(PANEL_HTML, users=users, bots=TOKENS)

@app.get("/api/logs")
def api_logs():
    try:
        since = int(request.args.get("since", "0"))
    except ValueError:
        since = 0
    items, latest = get_logs_since(since)
    return jsonify({"items": items, "latest": latest})

# ===================================================
# 🚀 MAIN
# ===================================================
if __name__ == "__main__":
    init_db()
    # Botları başlat
    for info in TOKENS:
        threading.Thread(target=start_bot, args=(info["name"], info["token"]), daemon=True).start()

    port = int(os.environ.get("PORT", 5000))
    print(f"🌐 Panel: http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
