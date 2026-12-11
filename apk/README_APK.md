# Skoda Trafik Yarışı 3D — Android APK (Python + Kivy)

`apk/main.py` oyunu telefonda tam ekran bir Android WebView içinde açar. Arka planda `127.0.0.1` üzerinde Range destekli küçük bir Python HTTP sunucusu çalışır, böylece IndexedDB, Cache API ve `.glb` yüklemeleri sorunsuz çalışır. Oyunun kendisi (12 pist, ses, yerel `.glb` içe aktarma) aynı `Skoda_Trafik_Yarisi_3D.html` dosyasıdır.

## 1) Tek tıkla APK (GitHub Actions, Windows'ta kurulum gerekmez)

1. GitHub'da depoyu aç → **Actions** sekmesi.
2. Soldan **Android APK (Buildozer)** iş akışını seç.
3. **Run workflow** → **Run workflow** (dal: `main`).
4. Derleme 20–60 dk sürer; ilk derleme Android SDK/NDK indirdiği için en uzunudur, sonrakiler önbellekten hızlanır.
5. Bitince çalışmanın sayfasında, en altta **Artifacts** bölümünden **SkodaTrafikYarisi3D-debug-apk** zip dosyasını indir.
6. Zip'i aç, içindeki `.apk` dosyasını telefona at ve kur. Telefonda "bilinmeyen kaynaklardan yükleme" izni gerekir.

## 2) Yerel derleme (Ubuntu / Windows'ta WSL2)

```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf automake libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip install --user buildozer "cython==0.29.37"
```

```bash
cp Skoda_Trafik_Yarisi_3D.html apk/
```

```bash
cd apk && buildozer -v android debug
```

APK çıktısı `apk/bin/` altına yazılır. Telefon USB'ye bağlıyken şu komutla doğrudan kurulup açılır:

```bash
cd apk && buildozer android deploy run logcat
```

## 3) Masaüstünde deneme (Kivy gerekmez)

```bash
python apk/main.py
```

Yerel sunucu başlar ve sistem tarayıcısı açılır. Seçenekler: `--port=8799` ile sabit port, `--no-browser` ile tarayıcı açılmaz.

## Yerel `.glb` dosyaları

- **Oyun içinden (önerilen):** açılış ekranında ya da ⚙ menüsünde **📂 .glb Dosyaları Seç**. Dosyalar Android'in dosya seçicisiyle seçilir ve kalıcı olarak saklanır.
- **APK'ya gömmek:** `.glb` dosyalarını `apk/` ya da `apk/glb/` klasörüne koyup derle. APK büyür; pistler 50–100 MB'tır.
- **Telefona kopyalamak:** `Android/data/org.skoda3d.skodatrafikyarisi3d/files/glb/` (izin gerekmez) ya da `Download/SkodaGLB/` (eski Android sürümlerinde depolama izniyle).

Oyun `http://127.0.0.1` üzerinden açıldığında önce bu yerel `/glb/` adresini dener, dosya yoksa GitHub'dan indirir. "🚫 Sadece Yerel" modunda yalnız yerel adres kullanılır.

## Teknik notlar

- **WebView ayarları:** JavaScript, DOM Storage, Database, dosya erişimi ve sessiz medya oynatma açık; donanım hızlandırma açık (WebGL).
- **Java yardımcısı:** `java/org/skoda3d/GameChrome.java` şunları sağlar:
  - `<input type="file">` için `onShowFileChooser`,
  - geri tuşu: önce WebView geçmişi, yoksa "çıkmak için tekrar bas",
  - tam ekran (immersive sticky).
- **Açık metin trafiği:** `127.0.0.1` HTTP sunucusu için `android:usesCleartextTraffic="true"` gerekir. Bu öznitelik `src/android/extra_manifest_application_arguments.xml` ile manifest'e eklenir.
- **Klasör seçici:** "📁 Klasör Seç" (`webkitdirectory`) Android WebView'de desteklenmez. Çoklu dosya seçimini kullan.
