[app]

# (str) Uygulama adı
title = Skoda Trafik Yarisi 3D

# (str) Paket adı ve alan adı -> org.skoda3d.skodatrafikyarisi3d
package.name = skodatrafikyarisi3d
package.domain = org.skoda3d

# (str) Kaynak klasörü (main.py + Skoda_Trafik_Yarisi_3D.html burada olmalı)
source.dir = .

# (list) Pakete girecek dosya uzantıları (.glb dosyalarını apk/ veya apk/glb/ içine koyarsanız APK'ya gömülür)
source.include_exts = py,html,glb,png,json,txt

# (list) Pakete girmeyecek klasörler
source.exclude_dirs = bin,.buildozer,src,java

version = 29.5

# (list) Gereksinimler
requirements = python3,kivy,pyjnius,android

# (str) Ekran yönü: sensör (dikey + yatay)
orientation = sensor

# (bool) Tam ekran
fullscreen = 1

# (list) İzinler
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

# (int) Hedef / en düşük API
android.api = 34
android.minapi = 24

# (bool) SDK lisanslarını otomatik kabul et (CI için gerekli)
android.accept_sdk_license = True

# (list) Java kaynakları: WebView dosya seçici, geri tuşu ve tam ekran yardımcısı
android.add_src = java

# (str) <application> etiketine eklenecek öznitelikler: 127.0.0.1 HTTP sunucusu için açık metin trafiği
android.extra_manifest_application_arguments = ./src/android/extra_manifest_application_arguments.xml

# (list) Mimariler
android.archs = arm64-v8a, armeabi-v7a

android.allow_backup = True

# (str) python-for-android dalı
p4a.branch = master

[buildozer]

# (int) Günlük ayrıntısı (0 = yalnız hata, 1 = bilgi, 2 = ayrıntılı)
log_level = 2

# (int) Root olarak çalışınca uyar (CI'da 0)
warn_on_root = 0
