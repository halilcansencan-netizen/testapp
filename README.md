# 🤖 Telegram Broadcast Bot

Çoklu Telegram bot yöneticisi ve broadcast sistemi.

## 🚀 Railway Deploy

### 1. GitHub Repository Oluştur
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADINIZ/REPO_ADINIZ.git
git push -u origin main
```

### 2. Railway'e Deploy Et
1. [Railway.app](https://railway.app) hesap aç
2. GitHub ile giriş yap
3. "New Project" → "Deploy from GitHub repo"
4. Repository'nizi seç
5. Environment Variables ekle (aşağıdaki listeden)

### 3. Environment Variables
Railway dashboard → Variables sekmesinde şunları ekle:

```
BETCIO_TOKEN=8259923464:AAGzAI-jLpBFrU71rxu4VnKElxqxfuFW_x4
MILLIBAHIS_TOKEN=7961017077:AAHSWvzalytPxhbyWHLtbl_gsF-djxAcZZ8
VIPSLOT_TOKEN=8289952133:AAHs-56xKzEuTfNSLB6tUUD_Q69P4gCy_SY
NESINE_TOKEN=8250423975:AAH6kOp9pHvCI-jI4jbGLWZT8_lqVBZyb9A
ENBET_TOKEN=8248064867:AAHQMT5mTDK_LYyg5tNQENKbVY7DdRUVM-Q
BETPLAY_TOKEN=8237099501:AAHBBuoWLoRpm-rr63ap2oaDTvzdN5-XOxI
BAHISFAIR_TOKEN=8254317248:AAGtJYCoIT1raBdJ7lOQle1X0hwmcgb5CYY
SONBAHIS_TOKEN=8402866204:AAHdp6ztCmXwa1xtmhhjMUIEP1-agOzpvBQ
GAMEOFBET_TOKEN=7561350534:AAG3fP-dKaGNUm4nGEnshK-8_B2OzQ9n5x0
ATLASBET_TOKEN=8320726545:AAE0KFwlVoc7qfFzf3xTawQ-w50H8w5jhF8
BETASUS_TOKEN=7483418214:AAGr2-kwAcBO2EjDwlviVpTuXkC5DjmDkpg
BETCIO2_TOKEN=8365334680:AAEqyD9Oz6x4okxoVEj5jo-58n0F9at-Xu4
```

## ⚡️ Özellikler

- 🤖 Çoklu bot yönetimi
- 📤 Toplu mesaj gönderimi
- 🖼️ Medya (resim/video) desteği
- 📊 Canlı log takibi
- 🎨 Tema desteği
- ⏰ Periyodik mesaj gönderimi (1 saatte bir)
- 🗑️ Otomatik eski mesaj silme

## 🎯 Kullanım

1. Railway'de deploy et
2. Botları Telegram'da `/start` komutuyla başlat
3. Web panelinden broadcast gönder
4. Canlı logları takip et

## 📦 Dependencies

- Flask==3.0.0
- pyTelegramBotAPI==4.14.0  
- gunicorn==21.2.0