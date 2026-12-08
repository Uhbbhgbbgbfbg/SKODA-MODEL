# CLAUDE.md — Skoda Trafik Yarışı 3D

Tek dosyalık Three.js (r128) tarayıcı oyunu. Arayüz Türkçedir; yeni metinler de Türkçe yazılır.
Dosya: `Skoda_Trafik_Yarisi_3D.html` (güncel sürüm: **v22.2-P**). Depoda yalnızca bu HTML ve CLAUDE.md izlenir; yedekler (`backup_v*.html`) ve `tools/` yerel kalır (`.git/info/exclude`), commit'e girmez.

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
- **HIZLI DOĞRULAMA KURALI (kullanıcı isteği, v19.5):** Doğrulama toplam 2–3 dakikayı geçmez: `node --check` + değişen fonksiyonların mantık kontrolü + en fazla TEK kısa başsız duman testi (`tools/smoke.js`: garaj açılıyor, sayfa/konsol hatası yok; gerekirse tek pistte birkaç saniyelik `updTrack` simülasyonu). 4 pisti SwiftShader'da tek tek yükleyip uzun sürüş/gerileme testleri ÇALIŞTIRILMAZ; gerçek cihaz testini kullanıcı yapar.
- **Satır içi yorum tuzağı**: kod tek satırlarda yoğun; yamada `kod; // yorum` eklerken yorumun ardından **aynı satırda kod kalmamalı** (v19.4 geliştirirken `car.rotation.set(...)` ve düğme işleyicileri bu yüzden yorumda kaldı; `node --check` yakalamaz). Yama sonrası yeni `//` yorumlarını listeleyip satır sonuna kadar yalnız yorum olduğunu doğrula (`tools/patch_v194.py` sonrası kontrol betiği CLAUDE.md'deki tarif gibi).
- **Nürburgring ve Trafik Modu bozulmaz.** Yeni pistlere özel davranış `TRACKS[CURT].light` veya `CURT==='lm'|'spa'` ile korunur; Nürburgring kodu yolu aynı kalır.
- Sürüm etiketi her tesliminde artar (18.4-U → 18.5-V → … → 19.1-B → 19.2-C → 19.3-D → 19.4-E → 19.5-F → 19.6-G → 20.0-H → 20.1-I → 20.2-J → 20.3-K → 21.0-L → 21.1-M → 22.0-N → 22.1-O → 22.2-P). İki yerde: yükleme ekranı `sürüm …` ve menü `v…`.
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
| `lm` | Le Mans (1989) | **0.30** | `[-3879*.30, 10.6*.30, -5729*.30]` | `(−0.037+π)+π` ≈ −0.037 (kuzey/−Z) | tek tur **13535 m** (v19.4: ölçüldü, oyun içi pist gerçek boyutta; eski 4088 yanlıştı), minLap 8000, 15 kontrol noktası | `light`, `big`, `roadRe:/^LOGOWLACO\.002(_26|_80|_27)?$/` (yol malzemeleri v19.4'ten beri katı değil) |
| `spa` | Spa-Francorchamps (2022) | 1.0 | `[-317,21.4,-739]` | 0.57 | tek tur 7004 m, minLap 4200, 13 kontrol noktası | `light`, `big`, `wallH .25`, `wallY .5`, `softRe`, `mmRe` (v19.4) |
| `ist` | İstanbul Park | 1.0 | `[-127.9,40.0,381.8]` (start köprüsü altı, şerit ortası) | −1.344 (ileri ≈ (0.974,−0.225), T1'e) | tek tur 5338 m, minLap 3200, 13 kontrol noktası | `light`, `big`, `anc`, `roadRe:/^fence_green_small_c_017_13$/`, `soft`, `wallH .25`, `wallY .5` |

Alanlar: `n` ad, `mb` boyut etiketi, `file`/`alt`/`re`/`re3` (depoda dosya bulma), `pos`/`rot`, `race`, `goals`, `route`, `single`, `light`, `big`, `scale`, `roadRe`.
İsteğe bağlı (v19.2-C, şimdilik yalnızca `ist`): `anc` (ad tabanlı kurallar malzeme adı yerine mesh'in ilk anlamlı **ata düğüm adına** bakar: `tagAnc` → `o.userData.anc`; `lightCut` yalnızca gerçek alfa/`alphaTest`'e bakar; `meshSolid` = `soft` ile eşleşmeyen her şey katı), `soft` (katı olmayan ata adları), `wallH` (`isWall` min. üçgen yüksekliği), `wallY` (`wallHit` ışın yüksekliği). Tanımsızsa eski Le Mans/Spa/Nürburgring değerleri aynen kullanılır.
v19.4 alanları: `cp` (sıralı kontrol noktaları `[x,z]`, start→ileri), `cpr` (yarıçap m), `softRe` (light: malzeme/mesh adı eşleşirse katı değil), `mmRe` (mini harita yalnızca bu malzemeler). Bu alanlar `Object.assign(TRACKS.x,{…})` ile TRACKS tanımının hemen altında.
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

### v19.4-E düzeltmeleri (Android geri bildirimi; kök nedenler başsız oyun içi yoklamayla bulundu)
- **Yoklama yöntemi**: `tools/probe.js` (`PTS='[[x,z,"ad"]]'`): o noktadaki tüm zemin katmanları (çakışan yüzey), 8 m içindeki duvar üçgenleri (zemine göre y, mesh/malzeme), 16 yön `wallHit`, 4 ekran görüntüsü. `mstat.js` (mesh başına duvar üçgeni/dik alan), `grid.js` (yükseklik/malzeme kesiti), `raster.js` (2 m üstten yol rasteri → `cline.py`/`snapcp.py` ile çevrimdışı orta çizgi ve kontrol noktası).
- **Nürburgring X-1863 Z-247**: `Road_Diffuse`/`Groove.003` kenar üçgenleri (0,26–0,9 m) ve `hedge.001` bitki düzlemleri duvar sayılıyordu → testere dişi kenar, 0 km/s. Nürburgring `meshSolid`: `road_diffuse|road_tarmac|dirty_road|asphalt_lines|groove*|skids|tires_pud|track_side|curb|hedge|vegetation|tree*` malzemeleri katı değil. Koyu üçgen lekeler: smoothRoad yolu düzleştiriyor ama `Groove/skids` çıkartmalarını değil → `nurDecals()` çıkartma köşelerini yolun 2 cm üstüne oturtur + polygonOffset(-1,-2).
- **Nürburgring köprü korkuluğu**: `bridges.001`/`guardrail.001` atlaslarında çıtalar siyah zemin üzerinde, alfa kaybolmuş (DDS maskesi) → `nurRailAlpha()` siyahı (max RGB ≤14) şeffaf yapar, `alphaTest .5`.
- **Le Mans X-988 Z-2096**: asfalt ile `Merged_materials` aynı düzlemde (21,568) → `fixCoplanar()` (light): yol üçgeni altında ±3 cm çakışan malzemeleri bulur; mat/gri olanı geri (polygonOffset +1,+2), parlak/doygun (çizgi/bordür) olanı öne.
- **Le Mans X583 Z2041**: armco boyunca sürerken araç yola taşan **ağaç billboard düzlemlerine** (`_96/_95/_97/_29/_84-86/_76`, alfa kesmeli + yeşil) kafa kafaya çarpıp 0 km/s'ye kilitleniyordu. Kural (light, `anc` yok): `alphaTest>0` ve yeşil doku (`vegM`, `g>r·1.06 && g>b·1.12`) → katı değil; gri tel çit ve armco katı kalır. Ayrıca temas normali tek üçgenden değil, temas noktasının ±1,1 m yanından atılan iki ışının çarptığı noktalardan geçen **makro bariyer çizgisinden** alınır (direk/uç yüzeyinin dik normali "kafa kafaya" sanılmaz).
- **Spa X295 Z1056**: armco bandı (~0,3 m) 1,1 m eşikte duvar değildi → `wallH .25`, `wallY .5`. Hayalet duvarlar: ağaç billboard'ları (~710 bin duvar üçgeni), yol/zemin malzemeleri → `softRe`.
- **Spa X-436 Z-948**: `walls.001` (1,22 m) tepesi zemin sayılıp tırmanılıyordu → light pistlerde zemin en çok `t.y+0.65` m yukarıda aranır.
- **Spa mini harita**: asıl asfalt (`carpet-full`, `groove*`) `rd` değildi, `Parking/metals1/marshal-post` rd idi → `mmRe` ile yalnızca yarış yüzeyi.
- **Çarpışma (tüm pistler)**: tek tip yumuşak kayma: duvara `MG=.08` m güvenlik payıyla yaklaşır, içeri sızarsa normal boyunca ≤0,3 m itilir, kalan hareket duvar boyunca kayar; ilk temasta hız `×(1−.55·imp²)`, temas sürerken `×exp(−dt·(.5+3.5·imp²))` (alt adımdan bağımsız), burun duvara paralelleşir. CCD: eski→yeni konum merkez + iki yandan iki yükseklikte (`wallY`, `+.3`) test edilir. Alt adım her pistte hıza bağlı (adım ≤0,6 m, en çok 12).
- **Kurtarma**: `toRoad` yalnızca gaz basılıyken <6 km/s ve 5 sn sıkışınca; `rr` bloğunda hız `exp(−4dt)` ile düşer, 2,5 sn sonra kısıt kapanır.
- **Titreme**: light zemin önbelleği düzlem tutar (`GC.gF/gR`, basamaksız), ek yeri süzgeci `.25+|b|·.12`; tüm yumuşatmalar `1−exp(−dt·k)`; görsel yükseklik `t.ry` (30/s), kamera yüksekliği `t.cy` (7/s) `t.ry`'yi izler; kamera duvar arkasına geçmez (`wallHit` ile öne alınır), zemin kaldırması yumuşak (`t.cl`).
- **Kırpışma**: kalite denetleyicisinin tuval boyutu değişikliği bir sonraki karenin başında (çizimden önce) uygulanır (`loop.pend`); güneş/gölge hedefi 0,18 m ızgaraya oturtulur; birleşik mesh'lerde `computeBoundingBox` + `computeBoundingSphere` (küre kutuyu kapsamıyorsa kutudan).
- **Tur sayımı**: `TRK.cps=buildCps()` (light: `TRACKS.cp`; Nürburgring: `TRK.rt.sud/nord`'dan 10'ar nokta; Südschleife rotası çıkarılamıyor → o tür için yedek: mesafe + çizgiden ≥%15 pist uzunluğu uzaklaşma). Tur = tüm noktalar sırayla + çizgi ileri yönde (`v·f>0`) + `ld≥minLap`. Sayılmazsa "Tur sayılmadı · kontrol noktası i/n". HUD'da `CP i/n`. Test: `tools/laptest.js` (hile 150× ileri-geri = 0 tur; gerçek = 1; eksik nokta = 0).
- **Trafik Modu**: `#tb2` içinde `☰ Garaj` (`#tgar2`) → oyuncular `over/pause`, `toGarage()`; `finish()` `mode!=='game'` ise çıkar (gecikmeli sonuç ekranı açılmaz).
- Başsız test notu: 90 MB üstü GLB'yi `route.fulfill` gövdesiyle vermek tarayıcıyı çökertiyordu (Le Mans/Spa "çökmesi" buydu). `serve.js` >40 MB dosyaları `tools/static.js` (CORS'lu yerel sunucu, port 8766) adresine 302 ile yönlendirir; artık Le Mans/Spa başsız yüklenir (~17–18 s).

### v19.5-F değişiklikleri
- **Görüntü**: pist modu Yüksek `PXR=PXM()=min(dpr,1.75)`; adaptif alt sınır `min(PXM(), GFX=='l'?0.9:1.15)`; pist doku anizotropisi `min(8,max)`; composer kapalıyken `ren.toneMapping=ACESFilmic` (exposure 1.05), açıkken `NoToneMapping` (`draw1`, yalnız değişince).
- **Yokuş/zemin**: Nürburgring 21 nokta artık ±`c.L·.45` (eskisi ±10 m), eğim tabanı `c.L·.9`; light 5 nokta köşeleri ±`c.L·.45`. `t.gy` = aracın altındaki zemin (light: önbellek düzleminden). `t.y ≥ t.gy` (boşluk hariç), `t.tyf` ty0'dan en çok ±3 cm geride, görsel `t.ry ≥ max(t.y−.02, t.gy)`.
- **Duvar itmesi**: kare başına toplam ≤0,1 m (`t.pf`, döngüde her karede sıfırlanır). `toRoad` en güncel güvenli konumu (`t.safe[son]`) kullanır. Nürburgring `rr` bloğu yumuşak sürtünme (`exp(−0,6·dt)` kayma, `exp(−2·dt)` blok).
- **Sürüş hissi**: `updTrack` içindeki tüm `Math.min(1,dt·k)` → `_ek(dt·k)=1−exp(−dt·k)`; gövde yatışı yanal ivmeden (`t.lr`), eski direksiyon terimi yerine.
- **smoothRoad (Nürburgring)**: yalnız tek üçgene ait kenarların köşeleri (yol sınırı) kilitli; 24 Taubin turu (eski 64); kayma ±0,12 m (eski ±0,9); normaller kaynaklı köşelerde alan ağırlıklı yumuşatılmış yüzey normali. `buildSkirt` Nürburgring'de zaten 0 parça üretiyordu (dokunulmadı).
- **Lastik sesi**: asfaltta beyaz gürültü → iki dar bant (1450 Hz Q12, 2150 Hz Q15) + 7,5 Hz LFO frekans titreşimi + 2,6 kHz üstü düşük seviyeli sürtünme (`ETG`); hız/kaymayla frekans kayar. Kum/çakıl (kahverengi gürültü 650 Hz, `ETGR`) yalnız `AUD.off` (aracın altı `blk`) iken. `eng(0)` LFO dahil durdurur.
- **Temizlik**: trafik `upd()` her kare `new THREE.Color` yerine `_bc1/_bc2`; trafik NaN koruması. Pist döngüsü (`updTrack`/`loopBody`/`drawMM`/`lodCull`) zaten kare başına nesne üretmiyordu.

### v19.6-G değişiklikleri
- **Kamera**: `CAMVS` 5 açı: Takip, Uzak, Tampon (`hood`: ön tampon +0,15 m, yüksekliği t.ry+.72), Kuşbakışı (d 13, h 13), 360° (`orbit`). `camNext()` (C tuşu ve 📷; düğme metni açı adını gösterir). Takip/uzak/kuşbakışı yokuşta: `cy = t.ry + h − sin(camPitch)·d`, `lookY = t.ry + lh + sin(camPitch)·look`, yatay mesafe `d·cos(camPitch)`; `camPitch` = `t.pt`'nin 6/s süzülmüşü (`t.cpit`, ±0,35). 360°: `ORB={yaw,pit,d}`; tuvalde (HUD/joystick dışı) sürükleme döndürür, tekerlek/iki parmak yakınlaştırır (d 3–40), açı araca göre (araçla döner).
- **İvme eğimi**: `t.axs` (6/s süzülmüş ivme) → `t.pa = cl(axs·0,00035, ±0,014)`; gövde, eğim/yatış yüzünden uçları gömülmesin diye `(|pa|·L+|lr|·W)/2` kaldırılır.
- **Zıplama**: LT5 önbellek eşiği 0,2 m (yatay ve dikey); havalanma eşiği `drop ≥ 0,65 m`; havalanırken yukarı hız taşınmaz (`vy=min(vy,0)`); iniş sarsıntısı ≤0,35.
- **Bariyer**: güvenlik payı `MG=.025`, kare başına itme ≤0,05 m, dik hız iptal (sekme yok), çarpma sarsıntısı ≤0,35.
- **smoothRoad**: kenar köşeleri yalnız kenar komşularıyla (1D, kenar boyunca) yumuşar (`BC/BA` CSR), iç köşeler normal; 36 Taubin turu, kayma ±0,25 m.
- **Asfalt lastik sesi**: beyaz gürültü → WaveShaper (tanh 2,4) → bant 700–1150 Hz (Q 2,6) + 1550–1900 Hz (Q 3,4, ×0,5) → düzensiz genlik (kahverengi gürültü 22 Hz alçak geçiren, derinlik 0,4) → `ETG`; seviye `slip·0,2`. Islık/FM yok. Kum/çakıl (`ETGR`) aynen.
- **Yol dışı (`blk`, tüm pistler)**: `t.ofs` (6/s süzülmüş 0..1): ivme ×(1−0,42·ofs), ek direnç `ofs·(0,8+0,035·|v|)` km/s/s, üst hız `min(top·0,58, 125)`'e yumuşak iner, yanal tutuş ×(1−0,3·ofs). Duman testi: 4 sn tam gaz asfalt 48 / çim 24 km/s.

### v20.0-H — GT7 Faz 1
- **Kurulum katmanı**: `st()` değişmedi (Trafik Modu aynen). Pistte `TK.u = applySet(st(...), getSet(o))`; `getSet(o)` → `S.own[id].set` (varsayılanlar `SETDEF`: `tire, tires[], fd, df, susp, low, bb, tcs, abs, fm`). `newGX` dişliyi `u.top`'tan türettiği için son hız ayarı vitesle otomatik uyumlu.
- **Lastikler `TIRES`**: CS 1,00 (stok) · SS 1,10 · RH 1,20 · RM 1,28 · RS 1,36 · IM 1,04 (tutuş çarpanı `g`, aşınma `w`, fiyat `pr`). Hava durumu yok; IM yalnızca seçenek.
- **applySet**: grip×g×(1+.012·low); top×(1+.08·fd/5)×(1−.035·df/10); acc×(1−.1·fd/5); brake×(.92+.08g); `df`, `rollK`, `pitchK` (süspansiyon/alçaltma → `t.lr`/`t.pa`); `pp`.
- **PP `ppOf(u)`** = cl(260 + 420·(hp/kg)^0,6 + 130·(grip−.8) + brake/2 + 40·df, 300, 999). Garajda `ppBadge` (Performans üstü); kaydırıcı değişince `#ppv` yeniden hesaplanır.
- **Garaj paneli** `setUI` (`⚙ Araç Kurulumu`, `SETOPEN`): lastik satın al/tak (`tire:XX`), kaydırıcılar `data-s` (`#menu.oninput`, ui yeniden çizilmez), `S.wear` (aşınma/yakıt açık-kapalı, varsayılan açık).
- **updTrack**: `gm_` = 4 lastiğin sıcaklık (ideal 70–105 °C) × aşınma (<%40'ta düşer) ortalaması → yanal tutuş (`kk`) ve fren. `dfB` hızla artan aero tutuşu. TCS (`tcsK=[1,.75,.55,.4,.25,.12]`): 0'da gazla yanal tutuş kaybı (patinaj/kayma), yükseldikçe bastırılır ve güç hafif kesilir. ABS kapalı: sert frende (>0,8, >20 km/s) fren ×0,86, direksiyon ×0,4. Fren dengesi: ön → frende dönüş azalır, arka → frende ek dönüş + arka tutuş kaybı. Yakıt haritası 1..6: güç ×(1−.035·(fm−1)), tüketim ×(1−.12·(fm−1)). Yakıt biterse ivme ×0,3 ve 80 km/s sınırı. `t.th/t.bk/t.lg` HUD için.
- **MFD** (`#mfd`, M tuşu / 📟): sekme 0 Asistan (TCS, ABS, fren dengesi, yakıt haritası), 1 Lastik/Yakıt (4 kutu: mavi <60, yeşil ≤105, turuncu ≤120, kırmızı; aşınma <%30 kırmızı çerçeve; yakıt % + `fuse/fdist` ile kalan tur), 2 gizli. `mfdTick` her 10 karede.
- **Pit** (`#pitb`, P): kapıdan <60 m ve <60 km/s; 4 sn (`t.pit`), hamur seçimi (`#pitm`, sahip olunanlar), sonra lastik 55 °C/%100, yakıt %100, `TK.u` yeniden hesaplanır.
- **Pedal + G-metre** `hudPG` (`#spd .gm`, yalnız pistte): gaz (beyaz) / fren (kırmızı) çubuğu, G noktası (yanal `t.lg`, boyuna `t.axs`), üstte direksiyon noktası.
- Duman testi (43 sn): PP 411,53 → RS 456,74 → RS+df8 488,74; MFD/G-metre görünür; pit 4 sn sonra yakıt %100; garaj/trafik geçişinde MFD gizli, hata yok.

### v20.1-I — GT7 Faz 2
- **Serbest sürüşte tur durumu**: `TK.race=freeRace()` (`free:1`, geri sayım yok). HUD (`R_=t.race&&!t.race.free`), `raceDone` ve `↺` serbest turu yarış saymaz; tur sayımı/hayalet/delta/sektör yine çalışır.
- **Hayalet**: `R_.rec` her 0,1 sn `(x, t.ry, z, yaw, tur içi mesafe d)`; temiz (cezasız) tur önceki en iyiden hızlıysa `ghSave(k)` → `localStorage['skoda3d_gh_'+CURT+'_'+k]` (k = `lap` / Nürburgring `sud`/`nord`; tur başına tek en iyi). Sıkıştırma `ghEnc`: 0,1 m / 0,01 rad tamsayı farkları (İstanbul turu ~15 KB). Kota dolarsa yalnızca bellek (`GHM`). `ghTick`: eşzamanlı (tur süresiyle) konum + yön interpolasyonu; `ghMesh` oyuncu aracının klonu, malzemeler kopya (mavi-beyaz, şeffaf .38, oyuncuya <4 m'de .08); `ghDrop` leaveTrack'te. 👻 düğmesi `S.ghost`.
- **Delta** (`#delta`): oyuncunun tur içi mesafesindeki hayalet zamanı (`d` ikili arama) − tur süresi (+ceza); yeşil önde, kırmızı geride, bar ±2 sn.
- **Sektörler**: `TRK.cps` en ilerideki rotanın noktaları 3'e bölünür (`ceil(N/3)`, `ceil(2N/3)`, tur sonu). `#secp` 2,5 sn: mor = tüm zamanların en iyisi (`S.secb[CURT+'_'+k]`), yeşil = önceki turdan hızlı, kırmızı = yavaş.
- **Çizgi `LINE`** (`lineBuild`, pist girişinde ve yeni en iyi hayalette): kaynak öncelik hayalet → `TRK.rt` → `TRACKS.cp` Catmull-Rom; 4 m yeniden örnekleme, eğrilik → viraj hızı `vt=√(aLat/κ)` (aLat=9,81·(0,75+0,5·(grip−1))), geriye fren zarfı `vb` (dec = brake·0,75). 3B şerit (`TK.rlm`, vertex renk: kırmızı fren bölgesi, sarı viraj <162 km/s, mavi) yalnız hayalet/rt kaynağında (cp kaba). 〰 düğmesi `S.rline`.
- **Fren uyarısı** (`brkTick`, 3 karede bir): en yakın çizgi noktası (pencereli arama); hız > `vb` ve önündeki 120 m'deki en düşük `vt`'den hızlıysa yanıp sönen `#brk` "FREN ↓g" (`recGear`: devri redline'ın %55'i üstünde kalan en yüksek vites).
- **Ceza** (`penalty`, serbest değilse): >1 sn `AUD.off` → +0,5 sn, `-vn>14` duvar → +1,0 sn (1,5 sn bekleme); tur süresine eklenir, tur kirli (hayalet/rekor yok), `#penm`. **Temiz yarış**: `R_.clean` → `raceDone` ödülü ×1,5 + altın rozet; kirli yarışta rekor yazılmaz.
- Duman testi (37 sn, ışınlamalı `raceTick`): 1. tur hayalet + çizgi kaynağı `ghost`; 2. turda delta, S1–S3 renk/fark; pist limiti cezası; fren kutusu; temiz yarış rozeti.

### v20.2-J — GT7 Faz 3 (`tools/patch_v202.py`)
- **AI pist yarışı** (`TRM='ai'`, sekme "🏎 Pist Yarışı (AI)"; `S.ai={n:3|5|7,d:0..2,l:1..3}`, menü `ain/aid/ail`): `newRace()` + `R_.ai`. `aiSpawn()` (goTrack'te `lineBuild` sonrası) `LINE`'ın kopyasını tutar (`A.L`, yay uzunluğu `L.s/L.len`), oyuncu gridin sonunda, rakipler 2 sütun önde (`mkCar(..., lite)`; MODELS klonu ya da prosedürel, ek indirme yok). `aiTick`: hedef hız = önündeki `LINE.vb` min × beceri (`AIDIF` .8/.9/.985 × sıra ±), üst hız `TK.u.top`·(.9/.95/1); önünde yavaş araç → ±2,6 m şerit değiştirme (boşsa) yoksa takip; AI-AI yanal ayrışma; oyuncuyla yumuşak çarpışma (yanal itme ≤0,05 m/kare, arkadan çarpan yavaşlar). Konum `aiPt` (çizgi + yanal ofset, `groundAt`). İlerleme: AI `a.p`, oyuncu `A.pp` = tur·L + çizgi izdüşümü. `#pos` HUD (POS i/N, ▲/▼ sn farkı, TUR). `raceTick`: `R_.ai` varsa `laps≥l` → `aiDone` (sıralama `aiOrder`, ödül `AIPR` 150k/90k/60k, diğerleri 15k × zorluk × tur × rakip sayısı, temiz ×1,5). Not: çizgi kaynağı `cp` (ilk hayalet turundan önce, kaba spline) iken AI virajları kesebilir.
- **Saat/hava** (`S.tod` sabah/ogle/aksam/gece, `S.wx` acik/bulut/yagmur; menüde `envUI`, `tod:/wx:`): `envApply(w)` goTrack'te sis/gökyüzü, güneş/yarıküre rengi ve şiddeti, güneş ofseti `ENVO` (updTrack güneş takibi artık `ENVO`), gece `sc.environment=null`. Yağmur: `rainMk` (2600 çizgi, kamerayı izler), `wetApply` yol malzemelerini (`TRK.rd`→`TRK.matObj`) koyulaştırır + roughness .16 (çıkışta geri alınır), `WETK()` tutuş: kuru hamurlar ×.67, IM ×.96 → `gm_` (yanal + fren) ve `lineBuild` aL/dec.
- **Farlar**: gece `TW.spot` (SpotLight, bir kez eklenir, gündüz intensity 0 → shader yeniden derlenmez), ön/arka parıltı sprite'ları (`glowMk/glowSet`, AI'larda da), stop lambası taban parlaklığı. `L` / 💡 `lightsTog`.
- **Fotoğraf modu** (`F` / 📸): `TK.photo`, `t.on=0` (oyun donar), `body.phm` HUD'u gizler; `#phb` mesafe (ORB.d) / yükseklik (`PH.h`) / FOV, 360° sürükleme mevcut orbit işleyicileriyle (`on_` foto modunu da kapsar). Filtreler `PHF` (CSS filter tuvalde; PNG'de `ctx.filter`, yoksa elle piksel). `phSave()` → `draw1()` + 2B tuval → PNG indirme. Esc/F kapatır.
- **Tekrar** (`T` / ▶ Tekrar): `rpRec` 30 Hz halka tampon (600 örnek = 20 sn × 37 float: araç konum/dönüş, hız, direksiyon, fren + 7 AI konum/yaw). `rpStart` `t.on=0`, `body.rpm`, kamera 4,2 sn'de bir TV (yol kenarı, zoom) → sinematik alçak takip → helikopter. Sonuç ekranında (`raceDone` tekil + `aiDone`) "▶ Tekrarı İzle" (`RPBTN`, `rpBind`): `RPQ` ile pist yeniden açılır, `rpPlay` (AI'lar statik mesh `t.rpA`), bitince garaj.
- Kare kancası: loopBody pist dalında alt adımlardan sonra `f3Tick(dt)` (aiTick → rpRec → photoTick → rpTick → envTick); temizlik `leaveTrack` başında `f3Drop()`.

### v20.3-K — mobil HUD + AI yarışında başa dön (`tools/patch_v203.py`)
- **Mobil HUD** (`@media(pointer:coarse),(max-width:700px)`): `#tbar` başına `#tmn` "⚙ Menü" düğmesi; kapalıyken yalnız o görünür, açıkken (`#tbar.open`) butonlar 300 px'lik sarılan panelde (z 8, minimap üstünde); bir butona basınca panel kapanır (`#tbar` click dinleyicisi), `leaveTrack` `open`'ı kaldırır. Masaüstünde `#tmn` gizli, eski çubuk aynen. `#pos` mobilde minimap'in sağında (left 164, top 150, kompakt); `#delta` top 70 / 160 px, `#secp` top 104, `#penm` top 132 (`#tl`/`#tr` satırının altında). Dikey/dar (`max-width:700px`): delta 88, secp 114, penm 142, `#spd` top 172, `#tmap` top 290, `#mfd` 292, `#pos` 442 (left 10). Duman testi (`tools/smoke203.js`, 760×360 dokunmatik + 390×800): kutu çakışması 0.
- **`raceReset()`** (`↺` `#trs` ve `KeyR` ortak; KeyR artık yarışı da sıfırlar): serbest → `freeRace()`, diğerleri `newRace()`, `placeStart`; AI yarışıysa `{n,d,l}` korunur, `TK.race.ai` yeniden atanır, `aiSpawn()` (eski AI mesh'leri `aiDrop` ile atılır, rakipler gride döner) + `aiHud`.
- Test notu: başsız duman testi öncesi `tools/static.js` (port 8766) çalışıyor olmalı; yoksa İstanbul "Failed to fetch" verir.

### v21.0-L — GT7 Faz 4 (`tools/patch_v210.py`)
- **Slipstream**: `aiTick` (AI yarışı, oyuncu >60 km/s) öndeki AI 5–28 m ileride ve ±2,2 m yanal hizadaysa hedef `1−.5·(d−5)/23` → `t.slp` (yükselme 1,5/s, düşme 3/s). `updTrack`: ivme `accOf(sp−15·slp)` ×(1+.1·slp), üst hız `u.top+15·slp`. HUD `#slp` (💨 SLIPSTREAM + çubuk, `slpHud`).
- **MFD 5 durum**: `MFDT` 0 Asistan, 1 Lastik, 2 Radar (`radarDraw`, `#mfdr`, 25 m, kutular göreli konum/yaw; gövde arası boşluk <4 m → o yön kırmızı yay, "KÖR NOKTA"), 3 Hava (`wxDraw`: ıslaklık barı `#mfwb`, yağmur hücresi radarı `#mfdw`, ETA `wxEta`), 4 gizli. M tuşu `%5`. Radar `f3Tick`'te 3 karede bir.
- **Hava modeli `WX={w,c,r,dyn}`**: `S.wx` + `dyn` ("🌦 Dinamik"). `envApply` taban değerleri `w.envB`'ye yazar, `envMix(w)` bulut `c`/yağmur `r`'den sis rengi/mesafesi, güneş, yarıküre, yağmur opaklığı ve `wetSet(w)` (yol rengi/roughness kademeli) üretir. `envDyn` (dinamik): `WXSEQ` açık(55–85 sn) → bulut(30–45) → yağmur(60–95) → bulut(25–40); c/r yumuşak geçiş, ıslaklık yağmurda `+r/40`/sn, kururken `−1/75`/sn. Tutuş `tyK(ty,w)`: kuru hamurlar `1−.33w`, IM `.93+.03·min(1,w/.35)` (kuru pistte IM artık −%7). AI: kuru hamur `dty` (zorluğa göre SS/RH…RM/RS), `w>.45` iken tur geçişinde IM, `w<.15` geri; hız `√(tyK/A.wk0)`.
- **Egzoz alevi** (`fxMk/fxTick`, `t.fx`): vites değişimi (`gx.shid`, `ls.rpm>.6·rl`; spor egzoz `P[EXI]` ya da dct/pdk/seq şanzımanda %85, diğer %35) veya devir >%75 redline'da gaz bırakma (spor %90, diğer %45) → 0,12 sn mavi+turuncu sprite, `popSnd` (gürültü + 120→40 Hz). **Fren ısısı**: >120 km/s'de `bk>.6` ile kurulur, fren sürdükçe `bh` artar (0,9/s), 0,3/s soğur; arka teker hizasında kırmızı sprite.
- **GT7 HUD**: `body.trk` (pistte) altında `#hud .b`, `#mfd`, `#pos`, `#delta`, `#secp`, `#tower`, `#slp` buzlu cam (`backdrop-filter: blur(8px)`). **HUD modu** `S.hud` 0 Tam / 1 Sade (yalnız `#tl` süre + `#spd`) / 2 Kapalı (bilgi kutularının hepsi gizli, `#tbar` kalır): `H` / 👁 HUD (`hudCycle`, `hudApply`; `body.hudS/hudO`).
- **Sıralama kulesi** `#tower` (`towerHud`, `aiHud` içinde): masaüstü sol (top 304), tüm araçlar: sıra, kısa ad (soyadın ilk 3 harfi), lidere fark (+sn / LİDER / 🏁), lastik rozeti (`.tyRS/.tyRM/.tyIM…`). Mobil: `#pos` yerine (`body.tw #pos` gizli) kompakt 3 satır (önündeki/sen/arkandaki, ▲/▼ sn), başlık `P i/N · TUR`.
- **Kurulum**: `SETDEF.lsdA/lsdB` (0–10, 5 nötr): ivme kilidi gazda dönüşü azaltır (×(1−.12·lA·th)) ama patinaj tutuş kaybını azaltır; fren kilidi frende dönüşü azaltır (kararlılık). Profiller `o.sets{A,B,C}`, `o.sp`: `setProf` (mevcut ayarı kaydedip diğerini yükler; boşsa kopyalar; satın alınan lastikler ortak), `setSave` (💾).
### v21.1-M — GT7 Faz 5 (`tools/patch_v211.py`)
- **Kupalar**: `CUPT[goal]=[bronz,gümüş,altın]` sn (sud 4:25/3:55/3:30, nord 11:15/10:00/9:00, tum 16:00/14:10/12:40, lm 6:00/5:20/4:50, spa 3:45/3:20/3:00, ist 2:55/2:35/2:20). `raceDone` → `cupAward(goal,secs)`: ilk kez kazanılan her kademe için `CUPP` 150k/350k/750k ₺, `S.cups[goal]` (0–3). Pist menüsünde `cupUI()` (tüm hedefler, kazanılanlar parlak), hedef sekmesinde `cupE(k)` rozeti, sonuç ekranında `cupRes`.
- **Koleksiyoncu seviyesi** `colPts()` (araç başına 10 + fiyat/25k, sahip olunan parça kademesi ×2, motor ×4, şanzıman ×3, lastik ×2) → Lv.1–50, eşik `8·(n−1)^1,6`. Garaj başlığında `colUI()`.
- **Günlük maraton** `marAdd(m)` (pistte `updTrack` `dd`, trafikte `PL[0]` `g.dist`): `S.mar` (gün değişince `S.mard` ile sıfırlanır), 42 195 m'de `S.tix++`. Garajda parlayan "🎟 Rulet Bileti Aç" → `rulOpen()`: 5 dilimli çark (`#rul`, CSS rotate 4 sn), ağırlıklı ödül: 30k/75k/özel (sahip olunmayan lastik ya da bir sonraki parça kademesi)/250k/1M.
- **GT Auto** `o.va={sp,hl,st}` (`vaUI`, `VAOPEN`, menü `vasp/vahl/vast`): `vaApply(g,c,va,col)` aracın üstüne ışın atarak (cam/şeffaf atlanır) kanat (lip / karbon GT kanat) ve çift şerit (kontrast renk, polygonOffset) üretir; grup `matrix = inverse(g.matrixWorld)` ile araca bağlı. Garaj (`showCar`), pist (`goTrack`), trafik oyuncusu. Far rengi `HLC` → gece spot + ön parıltı.
- **Tur özeti** `lapTbl(laps)`: `raceTick` her adım `R_.vmx`, tur sonunda `lap.vmax`; tablo tur/süre/V.max/ortalama (len/süre), en iyi tur mor. `raceDone` ve `aiDone` sonuçlarında.
### v22.0-N — GT7 Showroom garaj (`tools/patch_v220.py`; yarış/pist/trafik fiziğine dokunulmadı)
- **Sahne** `shBuild(WS[0])` (WS oluşturulduktan hemen sonra; yalnız THREE/ren kullanır, sonradan tanımlanan `let/const`'lara dokunmaz): eski `plat`/yeşil `ring` sahneye eklenmez. `WS[0].stage` içine: yansıtıcı antrasit zemin (r 24, metalness .35, roughness .18, opacity .84, envMapIntensity .3), buz mavisi ışık halkası (Torus r 3,3, renk >1 → bloom) + soluk bant, radyal yumuşak gölge düzlemi (`shCar` araç ölçüsüne göre ölçekler), kavisli galeri duvarı (silindir r 24, BackSide), tavan, 14 sütun + LED şerit, 3 tavan softbox (MeshBasic 2,3). Stüdyo PMREM `w.shEnv` (softbox'lar 7, yan şeritler 4,5, sigma .008). `loopBody` sonunda her kare: garajda `sc.environment=shEnv`, değilse `env0g` (trafik/oyun ortamı aynen); `body.gar` sınıfı.
- **Yansıma**: `shCar()` (`showCar` sonunda) `pvm.clone(true)` ×(y −1) zeminin altına (skinned mesh varsa yok); şeffaf zemin üstünden görünür.
- **Kamera** `shCam` (garaj dalında, `ang` yerine): bölüm `shSec()` (0,25 sn'de bir; `#menu` scrollTop+60 üstündeki son `h3`: Renk/plaka → `rear`, Motor/Şanzıman/Tuning → `front`, diğer/Mağaza → `gen`), ön ayarlar `SHP` (gen a 2,45 h 1,45 d 7,8 sinematik drift 0,07 rad/sn; rear a .62; front a 3,62 h .7), açı/yükseklik/mesafe `_ek(dt·2,2)` sönümlü; dikeyde (aspect<1) mesafe ×(1,1/aspect)^.7. **360°**: tuval `pointer` sürükleme yaw/pitch (`SHC.oy/op`), tekerlek/iki parmak `SHC.od`; 4 sn etkileşimsizlikten sonra ofsetler sönümlenir. **Çerçeve**: `shView` `cam.setViewOffset` (masaüstü menü genişliği/2 sola, mobil `Hh·.28` yukarı; İncele'de 0), çizimden sonra `clearViewOffset` (trafik kamerası etkilenmez).
- **Dock** `#gdock` (sol alt; mobilde çekmecenin üstünde): 👁 İncele (`body.insp` → menü kayar; toGarage kaldırır), 💡 Farlar (`GH`: `glowMk/fxMk` stage'e geç kurulur, SpotLight stage içinde, `HLC` GT Auto far rengi, stop parlaklığı), 🔊 Gaz Ver (`garRev`: eski egzoz sesi + 1,35 sn titreşim + 3 backfire `popSnd`; menüdeki 🔊 düğmesi de bunu çağırır).
- **#menu cam panel**: `rgba(12,16,28,.72)` + blur 14 px, masaüstünde 14 px boşluklu yuvarlak yüzen panel, mobilde %56 alt çekmece (tutamak çizgisi); menü içinde koyu tema değişkenleri (`--tx/--mu/--ln/--bg`), seçili düğme mavi.
- Değişken adı notu: `GC` oyunda zemin önbelleği olarak var; garaj kamerası durumu `SHC`, ön ayarlar `SHP`.
### v22.1-O — GT7 arayüz/merkez mimarisi (`tools/patch_v221.py`; fizik, pistler, AI, `S` yapısı ve `shBuild` değişmedi)
- **Ekran yönlendirici**: eski tek panel `uiOld()` olarak duruyor (kullanılmıyor; `SCRH` tanımsızken yedek). Yeni `ui()` → `SCRH[SCR]()` (`var SCR` = `hub|world|garage|tune|gtauto|shop|traffic`, ilk açılış `hub`), `body.scr-*` sınıfı, `gtBar()`. Tüm düğmeler mevcut `data-a` eylemlerini kullanır (satın al/tak/ayar mantığı aynı); yeni eylemler `scr:` (ekran; shop'ta `tab='s'`+`pv`, world'de `KIND='track'`, traffic'te `KIND='traffic'`), `tcat:`, `gat:`, `qs` (⚙ hızlı ayar = `ctlUI()`), `glt` (garaj farı), `insp`, `wtrk:` (harita kartı → `switchTrack`). Durum değişkenleri `var` (TDZ yok): `TCAT, GAT, QSOPEN, SHW, LASTSCR`.
- **Üst bar `#gtbar`** (46 px, yalnız `body.gar`): sol logo `GT/SKODA` + sürüm + 🏠 Ana Merkez + ekran adı; orta kasa (altın ₺), araç adı + `HP / kg`, beyaz PP rozeti; sağ günlük maraton, 🎟 bilet, Lv halkası (`colLv()`, conic-gradient), saat (`#gclk`, 15 sn), ⚙. Tıklama `#menu.onclick`'e devredilir. Mobilde yazılar kısalır (390 px'e sığar, ölçüldü).
- **Ana Merkez** `hub`: Showroom üstünde 6 pin (`HUBP`: Dünya Pistleri, Garajım, Tuning Shop, GT Auto, Brand Central, Trafik); mobilde 3×2 alt ızgara. `#menu` tam ekran, `pointer-events:none` (pinler `.pe`), 360° sürükleme çalışır.
- **Dünya Pistleri** `world`: `MAPSVG` (eşdikdörtgen lon −12..45, lat 34..62 → 1000×600; Avrupa, İngiltere, İrlanda, İskandinavya, Anadolu, adalar; `/tmp` `mapgen.py` ile üretildi) + `WTR` pin/kart (bayrak, uzunluk, `cupMini` kupa durumu). Sağ panel (mobilde alt): `trackModeUI()` (pist/mod/hedef/AI/kupa/saat-hava) + `startLbl()` düğmesi.
- **Tuning Shop** `tune`: kırmızı şerit, kategoriler `TCATS()` (7 parça grubu + Motor Swap + Şanzıman + Lastikler + Kurulum=`setUI`), kart ızgarası (`partCards/engCards/gbCards/tireCards`: ikon, ad, etki, fiyat/✓ Takılı/Sahip), sağda `specCard` (PP + `sbars`). **Garajım/Brand Central**: `carCard` (SVG silüet aracın rengiyle, PP rozeti, HP/kg/hız, fiyat/Sahip), masaüstü 3 / mobil 2 sütun; Garajım'da kurulum A/B/C ve 👁 3B İncele.
- **GT Auto** `gtauto`: sarı rozet, alt 6'lı kare dock (Boya, Plaka, Arka Kanat, Far Rengi, Yarış Şeridi, Egzoz Testi; seçili `#ffd23f`), üstünde seçenek şeridi. Kamera `scrCam()` (`shSec` artık bunu döndürür): tune → front, gtauto plate/wing/exh → rear, light → front.
- **Kamera çerçevesi** `shView`: panel ekranlarında masaüstü `SHW/2` sola (`SHW` = panel genişliği, ui sonunda ölçülür), mobil `.28·Hh−23` yukarı; hub −23 (üst bar), gtauto +57; world'de ofset yok.
- **Yarış HUD (yalnız `min-width:701px` ve `pointer:fine`)**: `#spd` alt orta, `#tmap` sağ üst (top 94), `#pos` sol (top 150, kule üstü), `#mfd` top 250, `#pitb` top 42%, `#brk` bottom 30%, `#slp` bottom 40%. Dokunmatik/dikey düzen aynen. Ölçüm 1200×700: çakışma 0.
- Ek düzeltmeler: `sbars`/kartlarda HP yuvarlanır; `vaApply` sınır kutusu yalnız görünür mesh'lerden ve `c.L/c.W` ile kırpılır (karbon kanat artık gövdede).
### v22.2-P — gerçek 3B kart fotoğrafları + arayüz cilası (`tools/patch_v222.py`; fizik ve `S` değişmedi)
- **Kart fotoğrafı** `thHTML(id,col,va)` → önbellek `TH.c` (anahtar `id|renk|kanat|şerit`, en çok 48) varsa `<img>`, yoksa `.shim` (koyu parıltı, "Model yükleniyor…") ve kuyruğa (`TH.q`) ekler; model hiç inmemişse (`MODELS[id]===undefined`) kuyruğa girmez, `lateUp` → `ui()` yeniden ister. `thTick()` `shTick` başında, yalnız garajda, **karede en çok 1** çekim: `thShot` ayrı küçük sahne (yarıküre + 2 yönlü ışık + yumuşak gölge düzlemi, ortam `WS[0].shEnv`), `inst(c,col,null,true)` (model başarısızsa `mkCar` prosedürel) + `vaApply`, sınır küresinden 3/4 ön-yan kamera (a 2,42, fov 26), `WebGLRenderTarget` 384×216 (sRGB, şeffaf zemin) → `readRenderTargetPixels` → dikey çevir → PNG DataURL; klon malzemeleri atılır (model geometrisi paylaşımlı, atılmaz). Yerleşince `[data-th]` öğeleri yerinde güncellenir. Kart zemini CSS stüdyo gradyanı. Eski `carSvg` → `carSvgOld` (kullanılmıyor).
- **HP**: `st()`'nin `hp` alanı fizikte kullanıldığı için değiştirilmedi; bütün gösterimler `Math.round` (üst bar, kartlar, `sbars`/`specCard`, eski `uiOld` mağaza satırı).
- **Kartlar**: `🇨🇿 ŠKODA` alt etiketi, ad "Skoda " öneki olmadan, PP rozeti, `HP · kg · km/s`, hover yükselme + parıltı. **Tuning**: `TIC(k)` SVG ikonlar (`TICP`: ecu, turbo, exh, susp, brake, kg, ic, tire, eng, gb, set), `PICO` artık SVG döndürür; parça kartında kademe çubuğu `tierBar(l,n)`.
- **GT Auto kamera** `GCV` (`auto|front|side|rear|free`, `.gcv` dock'un yanında): `scrCam` → `SHP.fr/sd/rr/fz` (fz'de sinematik dönüş ve 4 sn geri dönüş yok, serbest sürükleme kalır); araç seçince `GCV='auto'`.
- **Hizalama**: garage/shop/tune masaüstünde kamera mesafesi ×1,24, yatay ofset +18 px (araç panele değmez).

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
  - v19.4: `static.js` (CORS'lu yerel sunucu :8766; büyük GLB'ler için, `serve.js` 302 ile yönlendirir), `laptest.js` (tur/hile), `fastsim.js` (`SCEN` JSON; `updTrack(1/240)` doğrudan → gerçek oyun süresi, `kesisim`/`isinlanma`/`y_titreme_mm`/`egim_titreme_mrad`/hız), `scen.js` (rAF ile; SwiftShader'da oyun süresi çok yavaş akar, sonuç sınırlı), `probe.js`, `mstat.js`, `grid.js`, `raster.js`, `matq.js`, `wseg.js`, `bridgeshot.js`/`railcam.js`, `trafgar.js` (trafik ☰ Garaj), `btn.js` (HUD düğme işleyicileri), `patch_v194.py`.
  - v19.4 referans sonuçları (hızlı sim.): LM armco sıyırma (582.3,2043.4,yaw 1.302,110 km/s, 0,8 sn sağ) 19.3-D: 0 km/s kilit → 19.4-E: en düşük 87; Spa (295,1056) bariyere 120 → durur, kesişim 0; Spa (-436,-948) → 24–36 km/s kayar; Nür (-1863,-247) → 96–126 km/s; laptest dört pistte hile=0, gerçek=1.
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

1. ~~İstanbul Park (`ist`)~~ — v19.2-C'de eklendi.
1b. v19.4-E: Android geri bildirimindeki düzeltmeler gerçek cihazda doğrulanmalı (titreme, kırpışma, Nürburgring köprüsü, LM/Spa bariyer tepkisi, Spa mini haritası, kontrol noktası yarıçapları).
2. Kullanıcı geri bildirimine göre Le Mans/Spa ince ayarı (yön, ölçek, çit takılması, Spa mini haritası).
3. Gerçek tarayıcıda uçtan uca doğrulama (yükleme süresi, bellek, FPS) ve gerekirse `light` pistlerde ek optimizasyon.
