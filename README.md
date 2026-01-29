# Auto Shorts Generator

Otomatik YouTube Shorts oluşturucu. YouTube videolarını indirir, transkriptini çıkarır, yapay zeka (Gemini) ile en ilgi çekici bölümü seçer ve dikey (9:16) formatta, altyazılı bir Shorts videosu oluşturur.

## Özellikler
- **YouTube İndirme**: Linkten video indirme.
- **Transkripsiyon**: OpenAI Whisper ile otomatik altyazı.
- **AI Analiz**: Google Gemini kullanarak viral potansiyeli yüksek bölümü seçme.
- **Otomatik Kurgu**: FFmpeg ile kırpma, bulanık arka plan ekleme ve altyazı gömme.
- **Web Arayüzü**: React tabanlı basit kullanıcı arayüzü.

## Gereksinimler
- Docker & Docker Compose (Önerilen)
- VEYA: Python 3.10+, Node.js 18+, FFmpeg

## Kurulum ve Çalıştırma (Docker)

1. **API Anahtarını Ayarlayın**
   Ana dizinde `.env` dosyası oluşturun ve Gemini API anahtarınızı ekleyin:
   ```
   GEMINI_API_KEY=AIzaSy...
   ```

2. **Uygulamayı Başlatın**
   ```bash
   docker-compose up --build
   ```

3. **Erişim**
   - Frontend: [http://localhost:5173](http://localhost:5173)
   - Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)

## Kurulum ve Çalıştırma (Lokal)

### Backend
1. `backend` klasörüne gidin.
2. Sanal ortam oluşturun ve aktif edin.
3. Bağımlılıkları yükleyin: `pip install -r requirements.txt`
4. `.env` dosyasını `backend/.env` olarak oluşturun.
5. Sunucuyu başlatın: `python main.py`

### Frontend
1. `frontend` klasörüne gidin.
2. Bağımlılıkları yükleyin: `npm install`
3. Sunucuyu başlatın: `npm run dev`

## Kullanım
1. Tarayıcıda uygulamayı açın.
2. YouTube video linki yapıştırın veya dosya yükleyin.
3. "Create Short" butonuna basın.
4. İşlem bitince videoyu izleyin ve indirin.
