# CLAUDE.md — Skoda Trafik Yarışı 3D

Tek dosyalık Three.js (r128) tarayıcı oyunu. Arayüz Türkçedir; yeni metinler de Türkçe yazılır.
Dosya: `Skoda_Trafik_Yarisi_3D.html` (güncel sürüm: **v19.3-D**). Depoda yalnızca bu HTML ve CLAUDE.md izlenir; yedekler (`backup_v*.html`) ve `tools/` yerel kalır (`.git/info/exclude`), commit'e girmez.

## Çalışma kuralları

- **TESLİM KURALI (kalıcı, her güncellemede):** `Skoda_Trafik_Yarisi_3D.html` her güncellendiğinde (değişiklik + testlerden sonra):
  1. Commit'lenir ve GitHub `main` dalına gönderilir (geliştirme dalı → PR → merge).
  2. Yanıtta önce tüm açıklamalar, ardından dosya yolu (`Skoda_Trafik_Yarisi_3D.html`, depo kökü) ve raw linki yazılır: `https://raw.githubusercontent.com/Uhbbhgbbgbfbg/SKODA-MODEL/main/Skoda_Trafik_Yarisi_3D.html` (depo 2026-12-08'den beri Public, raw 200 döner; depo yeniden özele alınırsa raw 404 verir; bu durum belirtilir ve `https://github.com/Uhbbhgbbgbfbg/SKODA-MODEL/blob/main/Skoda_Trafik_Yarisi_3D.html` eklenir).
  3. **En son**, tüm açıklama ve linkler yazıldıktan sonra, dosyanın son hâli **Claude arayüzünden tek tıkla indirilebilir dosya eki** olarak paylaşılır (`SendUserFile`, `display:'attach'`, depo kökündeki `Skoda_Trafik_Yarisi_3D.html`). Ek yanıtın **EN ALTINDA** durur: metin önce yazılır, `SendUserFile` yanıttaki son adımdır ve ondan sonra metin yazılmaz (başta ya da ortada paylaşılmaz). Yalnızca GitHub linki vermek yetmez.
  Push başarısızsa bu açıkça söylenir; dosya eki yine (en altta) paylaşılır.
  Not: oyun araç/pist GLB'lerini GitHub'dan (raw/jsDelivr/statically) indirir; depo **özelse** modeller yüklenemez, bu kullanıcıya hatırlatılır.
- Teslim her zaman **tek parça, çalışan HTML**'dir. Dış kütüphane yalnızca CDN `<script>` ile (three r128, GLTFLoader, EffectComposer, UnrealBloomPass).
- Önce yedek al (`cp ... backup_vX.Y-Z.html`), sonra Python yama betiğiyle değiştir (`tools/patch_*.py`, `rep(old,new)` her eşleşmenin tam 1 kez olduğunu doğrular).
- Her değişiklikten sonra: `<script>` içeriğini çıkar → `node --check` → regresyon testleri (aşağıda).
- **Nürburgring ve Trafik Modu bozulmaz.** Yeni pistlere özel davranış `TRACKS[CURT].light` veya `CURT==='lm'|'spa'` ile korunur; Nürburgring kodu yolu aynı kalır.
- Sürüm etiketi her tesliminde artar (18.4-U → 18.5-V → … → 19.1-B → 19.2-C → 19.3-D). İki yerde: yükleme ekranı `sürüm …` ve menü `v…`.
- Ortamda başsız Chromium + Playwright var (SwiftShader WebGL, yavaş). CDN'ler (jsDelivr/cdnjs) ağdan kapalı: `npm pack three@0.128.0` ile yerel kopya alınır ve Playwright `page.route` ile CDN + `raw.githubusercontent.com/.../main/*` istekleri yerel dosyalara yönlendirilir (`tools/serve.js`). Böylece oyun uçtan uca başsız çalıştırılabilir (`tools/game.js`). Gerçek GPU/FPS/telefon belleği yine doğrulanamaz; bunlar için kullanıcıya dürüstçe "doğrulanamadı" denir.
- `pip install` izinli değil. Draco sıkıştırmalı GLB'ler (İstanbul, Nürburgring) Python'da çözülemez: tarayıcıda DRACOLoader ile çözülüp dünya-uzayı üçgenler dışa aktarılır (`tools/dump.*` → `ist_geo.bin`/`ist_meta.json`, okuyucu `tools/geo.py`, dikey ışın `tools/ray.py`, doku rengi `tools/matcol.py`).

## Mimari (global değişkenler)

- `S` kayıt (localStorage `skoda3d2`; `S.trk` seçili pist, `S.rec` rekorlar), `CARS`, `ENG`, `P` (parçalar), `st()` araç istatistiği.
- Modlar: `mode` = `'garage' | 'game' | 'track'`; `KIND` = trafik/pist; `TRM` = `'free'|'time'|'tour'`; `TRG` hedef anahtarı; `GOALS`, `RACE`.
- Pist durumu: `TRK` (fabrika `mkTRK()`), oyuncu `TK`, dünya `TW`. `resetTrackWorld()` pist değişince eski haritayı bellekten atar; `switchTrack(k)` seçimi değiştirir.
- Sahne akışı: `loadTrack` → GLTFLoader ayrıştırma → `buildIndex` (ızgara dizini, `solid`/duvar üçgenleri) → `finishTrack` (kötü/engelli malzeme sınıflama, `T_.rd` yol malzemeleri, `rescaleTrack`, `smoothRoad`, `buildUnderlay`, `buildSkirt`) → `buildRoute` → `buildCull`.
- Çarpışma: `meshSolid(o)` hangi mesh duvar olabilir, `isWall` hangi üçgen duvar, `wallHit(ox,oy,oz,dx,dz,len)` ışın testi. `updTrack(dt, last)` fizik + çarpışma + yola yapışma (`groundAt(x,z,yTop)`).
- Yarış: `raceTick` kapı geçişi ile tur sayar; `GOALS[k].k` gereken tur anahtarları, `S.rec[goal]` rekor.
- Menü: `trackModeUI()` (pist seçici `data-a="tsel:<anahtar>"`, hedef sekmeleri), tıklama işleyicisi `a=='tsel'|'goal'|'kind'|'trm'|'trk'`.

## Pist kaydı (`TRACKS`)

Her pist aynı yükleme/ölçek/çarpışma/başlangıç hattından geçer; yalnızca bu kayıt değişir.

| Anahtar | Ad | Ölçek | Başlangıç `pos` (ölçek sonrası uzay) | `rot` | Tur | Notlar |
|---|---|---|---|---|---|---|
| `nur` | Nürburgring | 1.0 | `[-1658,2369,-85]` | 2.28 | Süd/Nord/Tüm (minLap 3000, split 14000) | `route:true`, tüm Nürburgring'e özel sistemler (rota okları, tabelalar, smoothRoad, underlay, skirt) |
| `lm` | Le Mans (1989) | **0.30** | `[-3879*.30, 10.6*.30, -5729*.30]` | `(−0.037+π)+π` ≈ −0.037 (kuzey/−Z) | tek tur 4088 m, minLap 1700 | `light`, `big`, `roadRe:/^LOGOWLACO\.002(_26|_80|_27)?$/` |
| `spa` | Spa-Francorchamps (2022) | 1.0 | `[-317,21.4,-739]` | 0.57 | tek tur 7004 m, minLap 2800 | `light`, `big` |
| `ist` | İstanbul Park | 1.0 | `[-127.9,40.0,381.8]` (start köprüsü altı, şerit ortası) | −1.344 (ileri ≈ (0.974,−0.225), T1'e) | tek tur 5338 m, minLap 2000 | `light`, `big`, `anc`, `roadRe:/^fence_green_small_c_017_13$/`, `soft`, `wallH .25`, `wallY .5` |

Alanlar: `n` ad, `mb` boyut etiketi, `file`/`alt`/`re`/`re3` (depoda dosya bulma), `pos`/`rot`, `race`, `goals`, `route`, `single`, `light`, `big`, `scale`, `roadRe`.
İsteğe bağlı (v19.2-C, şimdilik yalnızca `ist`): `anc` (ad tabanlı kurallar malzeme adı yerine mesh'in ilk anlamlı **ata düğüm adına** bakar: `tagAnc` → `o.userData.anc`; `lightCut` yalnızca gerçek alfa/`alphaTest`'e bakar; `meshSolid` = `soft` ile eşleşmeyen her şey katı), `soft` (katı olmayan ata adları), `wallH` (`isWall` min. üçgen yüksekliği), `wallY` (`wallHit` ışın yüksekliği). Tanımsızsa eski Le Mans/Spa/Nürburgring değerleri aynen kullanılır.
`pos` **ölçek uygulandıktan sonraki** koordinattır (ham × scale). Yön kuralı: ileri = `(-sin yaw, -cos yaw)`.

### `light` (Le Mans + Spa) davranışı
- `smoothRoad` yalnızca `CURT==='nur'`; `buildUnderlay`/`buildSkirt` yalnızca `nur`.
- `TRK.rr` (yol dışı engeli) kapalı başlar (B tuşu açar).
- Kamera `near` 1.2 (Nürburgring 0.6); güneş 1.15, `bias -.0008`, `normalBias .08`.
- Kırpma: yalnızca `r<8` küçük nesneler 1800 m ötede gizlenir.
- Malzeme: yalnızca ağaç/çit/yaprak/alphaMap türü dokular `alphaTest .45` + `DoubleSide`; `shadow|decal|skid|groove|mark` ve opaklığı <.95 olanlara dokunulmaz. Dokusuz, köşe rengi olmayan, rengi ~0 olan mesh gizlenir.
- Çarpışma: alt adım 8 (hız > 120), `isWall` eşiği Spa 1.1 m, Le Mans 0.45 m (`|ny|<.55`); `wallHit` yüksekliği Spa `t.y+1.0`, Le Mans `t.y+.5`; ışın `rr+step+.25`; duvara dik hız bileşeni sıfırlanır (kayma), geri tepme yok; **tünelleme koruması**: eski→yeni konum çizgisi duvarı kesiyorsa hareket iptal.
- `meshSolid` (light): kerb/road/asphalt/track/pit/line/grass/sand adları katı değil; decal/shadow/sign/bridge/wire/light/pole ve saydam (`transparent`, opacity<.8, `depthWrite false`) yüzeyler katı değil. Le Mans'ta `wall|barrier|fence|guard|armco|rail|concrete|stand|tribun|box|pitwall` her zaman katı (en başta kontrol). Çit adları artık dışlanmıyor.
- Le Mans'ta `placeStart` sonunda `t.yaw=t.cyaw=trackStartRotation` (otomatik aday modu hariç).
- Mini harita (`buildMM`): Spa için sıkı yol adı kümesi (`asph|asphalt|tarmac|road|track|circuit|surface`, hariç `runoff|gravel|grass|pit|pad|park|wall|curb|kerb|building|stand|roof|concrete|apron`), `|n2/L|>.94`, zemin yüksekliğine +2.5 m yakınlık (512² ızgara minimum yükseklik). Hiçbir şey çizilemezse serbest ikinci geçiş.

### İstanbul Park (`ist`) notları (v19.2-C)
- `istanbulpark.glb` 58 MB, **Draco** (`KHR_draco_mesh_compression`, DRACOLoader zaten kurulu), 8277 mesh, ~2,0 M üçgen. 58 MB < 60 MB olduğu için Cache API'ye yazılır.
- Malzeme adları anlamsız (98 malzemenin hepsi `fence_green_small_c_017_*` / `Merged_materials`) → eski kurallarda her şey "çit" sayılıyordu; bu yüzden `anc` sistemi eklendi. Düğüm adları anlamlı: `surface_2` (tüm zemin), `armco_*`, `fence_*`, `ist_pit_wall_*`, `conc_bollard_*`, `tyre*`, ağaçlar `fir_sap_*`/`birch_bush_*`/`tree_bush_*`, `flag_*`, `*pole*`, `ist_*gantry*`.
- Asfalt = glTF malzeme #68 (`fence_green_small_c_017_13`, gri ~109). Ana pist + pit yolu + dış kamu yolu bu malzemede (mini harita dış yolu da çizebilir). #67 servis yolu/padok betonu, #64/#66/#72/#73 çim/arazi.
- Duvar üçgeni yükseklikleri: armco bandı ~0,3 m (Spa'nın 1,1 m eşiğiyle turuncu armco hiç duvar olmuyordu) → `wallH .25`, `wallY .5`.
- Alfa dokular glTF'de `MASK` (ağaç yaprakları, tel çit, tribün): `lightCut` bunları `alphaTest .45` yapar, diğerlerine dokunmaz.
- Start köprüsü (`ist_start_gantry_a`) ≈ (−126.4, 37.9, 388.2); şerit ~15 m, merkez (−127.9, 381.8), y 40.0. T1 yokuş aşağı (40 → 36 m) → saat yönü tersi yönü doğrulandı.

## Yükleme ve bellek

### v19.3-D performans sistemleri
- **Açılış (`preload`)**: önce yalnızca seçili araç (`S.sel`) iner ve garaj açılır (`finishLoad`). Diğer 13 araç sırayla, yalnızca `idle()` iken iner: `STARTED && mode=='garage' && !document.hidden && !TRK.busy`. Oyuna/piste girilince (veya pist yüklenirken) süren indirme `AbortController` ile iptal edilir, garaja dönünce baştan alınır (iptal hata sayılmaz). Parse da yalnızca `idle()` iken. Model gelmeyen araçlar trafikte prosedürel yedekle çizilir (`mkCar`).
- **Önbellek (`getBuf`)**: `ch.put(url, r.clone())` ile yanıt akışı ikiye ayrılır (biri belleğe, biri doğrudan Cache API'ye); `buf.slice(0)` kopyası ve 60 MB sınırı kalktı → büyük pistler de önbelleğe girer, ikinci açılış ağsız. Bozuk indirme önbellekten silinir; okurken `validGLB` denetimi sürer.
- **`loadTrack`**: `warmTex` çağrısı ve 60 ms bekleme kaldırıldı (dokular ilk çizimde GPU'ya yüklenir; `warmTex` fonksiyonu tanımlı ama kullanılmıyor).
- **Statik birleştirme `mergeStatic(root)`** (yalnızca `light` pistler, `buildCull` sonrası): aynı malzeme + aynı öznitelik imzası + aynı gölge bayrakları + aynı hücre (`max(600, ext/3)` m ızgara, harita sınırından) mesh'ler tek `BufferGeometry` (root-yerel uzay, normal matrisiyle). Atlananlar: saydam, çoklu malzeme, skinned/instanced/morph, normalized tamsayı öznitelik, kısmi drawRange, görünmez. Birleşen orijinaller sahneden çıkar, geometrileri `EMPTYG` olur, `o.userData.mg=1`; `TRK.meshes` (W/ix kopyaları) **değişmez**; `TRK.cull`'dan çıkarılır. Sonuç `TRK.dc={before,after,merged,groups}`. İstanbul: 8277 → 136 mesh (122 grup), draw-call ~4000 → ~120/kare; bedeli: çizilen üçgen ~2× (hücre kaba olduğundan arkadaki parçalar da çizilir).
- **Zemin örneklemesi**: `light` pistlerde 5 nokta (merkez + 4 köşe: ±W·.45, ±max(L/2,3) m) ve önbellek `t.gc` (araç .5 m / .4 m dikey / .04 rad oynamadıkça yeniden örneklenmez); eğim tabanı `GC.pd`. **Nürburgring 21 nokta (7×3) aynen** (dikiş titremesi süzgeci ona göre ayarlı).
- **Composer**: `COARSE=matchMedia('(pointer:coarse)')` ise hiç kurulmaz (`CMPON=false`, doğrudan `ren.render`). Masaüstünde kalite denetleyicisi sırası: piksel oranı düşür → bloom kapat → (hâlâ yavaşsa) `CMPON=false`. Bloom zaten çeyrek çözünürlükte (setSize `w>>1`, iç ilk hedef ½ → ¼).
- **Gölge**: pist modunda `ren.shadowMap.autoUpdate=false`; güneş + `needsUpdate` yalnızca araç 1 m (|dx|+|dz|) / .05 rad oynayınca ya da .5 sn geçince (`TW.shs`). `leaveTrack` `autoUpdate=true` yapar (garaj/trafik etkilenmez).
- Test ortamı notu: başsız Chromium'da oyun sayfasının içinde Cache API işlemleri takılıyor (`put` hiç sonuçlanmıyor; **19.2-C'de de aynı**). `getBuf` bu yüzden HTML'den çıkarılıp boş sayfada test edilir: 58 MB ilk çağrıda önbelleğe tam boy yazıldı, ikinci çağrı ağsız geldi. Le Mans ve Spa başsız tarayıcıyı bellekten çökertiyor (19.2-C'de de); bu pistlerde birleştirme yalnızca kodla doğrulanabildi.
- Pist kökü `matrixAutoUpdate=false` (finishTrack), mesh'ler `frustumCulled=true`; birleşik mesh'ler ve harita altı düzlemi de statik.

- `fetchNamed`/`repoFiles()`: GitHub ağacı API'si ile dosya adı bulunur; kaynaklar sırası `raw.githubusercontent.com/Uhbbhgbbgbfbg/SKODA-MODEL/main/` → jsDelivr → statically. `big` pistlerde raw her zaman ilk (`BIGDL`, `mirList()`); jsDelivr 50 MB üstünü reddeder.
- `getBuf`: >60 MB dosyada `buf.slice(0)` kopyası ve Cache API (`skoda-glb-v1`) yazımı atlanır; indirme parçaları birleşince boşaltılır.
- `loadTrack`: ayrıştırma sonrası `buf=null`. Doku anisotropy `Math.min(4,AN)`; harita mesh'lerinde `frustumCulled=true`.
- Pist değişince `resetTrackWorld()` çağrılır; yükleme başlığı `#ld2t` seçili pistin adıdır.

## Fizik / araç / ses sistemleri (v18.0–v18.3'ten, dokunulmaz)

- 11 şanzıman (`gxStep`, `accOf`, `engUpd`, `hudGX`), vites değişim fiziği, manuel vites, el freni (`t.hb`), gerçekçi drift ve duman (`t.bet`), RPM'e bağlı motor sesi (`AUD`), lastik ve rüzgâr sesi, ıslıksız ses.
- 1.8T BAM motoru, 10 kademeli marka parçaları, serbest tuning, renkler, performans/yönlendirme/ölçek/yumuşatma ayarları.
- Joystick, telemetri HUD'u, grafik düşük/yüksek geçişi (`applyGfx`, `GFX`): düşükte gölge ve composer kapalı; yüksekte bloom çeyrek çözünürlük. Kalite denetleyicisi `loopBody` içinde piksel oranını ayarlar.
- Trafik Modu ve serbest yol tabelaları ayrı sistemdir; pist mantığı bunlara dokunmaz.

## Testler (`/home/claude/tools`)

- (Eski `/home/claude/tools` testleri bu ortamda yok.) `tools/` depoya girmez; yeni bir oturumda yoksa aşağıdaki tarife göre yeniden yazılır:
  - `serve.js`: Playwright `page.route` — `?…` sorgu ekini at; `three.js/r128/*` ve `three@0.128.0/*` → `npm pack three@0.128.0` çıktısı; `raw.githubusercontent.com|jsdelivr gh|statically gh …/*.glb` → depo klasörü; `api.github.com/…/git/trees` → yerel `.glb` listesi.
  - `game.js <html> <pist>`: SwiftShader ile aç, `KIND='track';switchTrack(k);startTrack()`, `TRK.root && TK` bekle; başlangıç zemini (`groundAt`), katı/katı olmayan mesh sayısı, duvar üçgeni sayısı, `TRK.rd`, 16 yönde `wallHit` mesafesi, kesme-alfa sayısı, mini harita PNG'si. `KEEP=modül` ile ek test: `drive.js` (tam gaz düz), `walltest.js`/`walltrace.js` (bariyere 120 km/s; yörünge + üçgen kesişimi). Not: SwiftShader ~1–2 FPS, oyun zamanı yavaş akar; bariyer testinde "ilerleme" değil yörünge-üçgen kesişimi ve yükseklik farkı ölçülmeli.
  - `uitest.js`: 4 `tsel` düğmesi, her pist için `applyTrackCfg` değerleri, sürüm etiketi.
  - `patch_ist.py`: v19.1-B → v19.2-C yaması. `patch_perf.py`: v19.2-C → v19.3-D.
  - `prel.js <html>` (`CARDELAY` ms araç indirme gecikmesi): garaj açılmadan önce yalnızca seçili araç; pist yüklenirken/pistte 0 araç indirmesi; garaja dönünce devam.
  - `traffic.js <html>`: Trafik Modu duman testi (12 sn gaz, sayfa hatası yok).
  - `game.js` ayrıca `TRK.dc` ve iki karelik `ren.info` (calls/tris/geometries/textures) yazar.
- Eski: `test8.js`, `test10.js` (pist fizik/rota): uyum için `/tmp/test8x.js`, `/tmp/test10x.js` üretildi (`mkTRK` ve `TRACKS`/`CURT` stub'ları ekli). Beklenen: `YOKUŞ ... araç-zemin min -0.058 max 0.059 sp 169`, `routeUpd ok, ri 59 rl 0 rww -1.12`.
- `test11.js` (vites), `test12.js` (tuning istatistikleri), `test14.js` (pist ayarı + tek tur mantığı), `test14b.js` (menü arayüzü: 3 `tsel` düğmesi).
- Analiz araçları: `glbinfo.py`, `glbfull.py`, `an1.py`–`an3.py` (GLB sınır/malzeme/yüzey haritası; `/tmp/*.pk` önbellek).

## Alınan teknik kararlar

- Le Mans malzeme adları anlamsız → yol malzemeleri elle (`roadRe`), isim tabanlı çit/duvar ayıklaması orada çoğunlukla etkisiz; asıl koruma geometrik (`isWall` eşiği, ışın yüksekliği, alt adım, tünelleme kontrolü).
- Ölçek denemeleri: Le Mans 1.0 → 0.72 → 0.48 → **0.30** (araç yola göre küçük kalıyordu). Tur uzunluğu ve `minLap` ölçekle orantılı güncellenir.
- Le Mans başlangıç yönü birkaç kez çevrildi; kullanıcı raporlarına göre son durum kuzey (−Z). Ters çıkarsa oyunda K tuşu `trackStartRotation=…` satırını konsola yazar/panoya kopyalar.
- Spa'da `pit` ve `park` kelimeleri mini haritada pit şeridini de dışlar (bilinen yan etki).
- Nürburgring'e dokunmayan her değişiklik `light` veya `lm/spa` koşuluna bağlanır.

## Doğrulanmamış / bilinen riskler

- 93–99 MB GLB'lerin gerçek tarayıcıda yüklenmesi, çarpışma ve başlangıç oturması, mini harita ve tüm görsel düzeltmeler **gerçek tarayıcıda görülmedi**; yalnızca sözdizimi, eski regresyon testleri ve stub testleri çalıştı. Duvar çarpışma bloğu için ayrı simülasyon yok.
- Telefonda büyük GLB ayrıştırmada bellek yetmeyebilir.
- Le Mans'ta yön, ölçek ve çit/duvar tepkisi kullanıcı geri bildirimiyle ayarlanıyor.

## Sıradaki yapılacaklar

1. ~~İstanbul Park (`ist`)~~ — v19.2-C'de eklendi. Kullanıcı geri bildirimi bekleniyor (yön, armco tepkisi, FPS, mini harita).
2. Kullanıcı geri bildirimine göre Le Mans/Spa ince ayarı (yön, ölçek, çit takılması, Spa mini haritası).
3. Gerçek tarayıcıda uçtan uca doğrulama (yükleme süresi, bellek, FPS) ve gerekirse `light` pistlerde ek optimizasyon.
