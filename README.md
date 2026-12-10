# Wall Kickers Z MOD — dźwięk skoku z TikToka

Mod gry **Wall Kickers** (Kumobius, `com.kumobius.android.walljumper`), który podmienia
**dźwięk skoku wszystkich postaci** na klip ~1 s wycięty z dźwięku z filmiku TikToka
(link przekazany przez użytkownika, pobierany automatycznie przy budowie).

Mod instaluje się **obok oryginalnej gry** — ma osobną nazwę pakietu
(`com.kumobius.android.walljumper.mod`) i własny podpis, więc Android traktuje go
jako zupełnie osobną aplikację pod ikoną **„Wall Kickers Z MOD"**.

> **Zastrzeżenie:** projekt do użytku osobistego. Nie jest powiązany z Kumobius ani
> Google Play. Repo zawiera wyłącznie skrypty i workflow — ani oryginalny APK,
> ani podmieniony APK, ani pliki gry nie są tu publikowane ani rozpowszechniane;
> wszystko jest pobierane i budowane lokalnie / na Twoim runnerze CI.

## Jak to działa

1. **Pobranie oryginału** — `apkeep` (EFF) przez API APKPure pobiera XAPK wersji 4.6
   (`com.kumobius.android.walljumper`).
2. **Scalenie** — `APKEditor` scala split-APKI (base + konfiguracje) w jeden
   uniwersalny APK.
3. **Dźwięk** — `fetch_sound.py` pobiera ścieżkę audio z TikToka, a
   `prepare_jump_sound.py` wycina **~1 s od najgłośniejszego fragmentu**
   (okno o maksymalnym RMS) i normalizuje z krótkimi fade'ami.
4. **Mapowanie dźwięków** — katalog silnika `assets/Media/project.pgame` (gzip,
   własny format binarny KumoGame) jest parsowany binarnie; zostają znalezione
   wszystkie wpisy `*_jump%N` (**143 pliki** w `assets/Media/Samples/`, ~50 postaci).
5. **Podmiana** — każdy klip skoku dostaje nasz dźwięk zakodowany jako AAC LC
   44,1 kHz mono (identyczny format co oryginały). Pozostałe 109 sampli
   (śmierci, kroki, UI, monety) i cała muzyka są nietknięte.
6. **Tożsamość moda** — `apktool` zmienia `package` na `...mod` i nazwę aplikacji
   na „Wall Kickers Z MOD" we wszystkich językach; wersja (4.6 / code 29) zostaje.
7. **Podpis** — nowy, własny klucz RSA-2048 (`mod.keystore`, CN=WallKickers Mod),
   zipalign z wyrównaniem stron 16 KiB (wymóg uncompressed `.so`), podpis v3.

## Uruchomienie CI

Workflow `.github/workflows/ci.yml` (push / ręcznie) robi wszystko powyżej,
a na końcu:

- weryfikuje APK (`verify_mod.py`): pakiet, label, wersję, podpis, bajty 143
  podmienionych sampli i nietknięcie pozostałych, poprawność zipa
  (`resources.arsc` i `.so` uncompressed),
- **smoke test na emulatorze** (API 30, Google APIs, x86_64 + tłumaczenie ARM):
  instaluje moda, uruchamia go, sprawdza, że proces żyje po ~50 s i nie ma
  `FATAL EXCEPTION` w logach.

Wynik weryfikacji (`verify_report.json`) trafia do artefaktów. **Sam APK nie jest
publikowany** (publiczne repo) — gotowy plik budujesz lokalnie poniżej albo
zdejmujesz z własnego runa.

## Budowa lokalna

```bash
pip install numpy
# narzędzia: java 17+, ffmpeg, zip; apktool 2.11.1, APKEditor 1.4.9,
# build-tools r35 (zipalign/apksigner/aapt2), apkeep 1.1.0
apkeep -a com.kumobius.android.walljumper@4.6 -d apk-pure \
       -o 'acknowledge_dangers=true,arch=arm64-v8a;armeabi-v7a' work/apk_out/
java -jar APKEditor.jar m -i work/apk_out/*.xapk -o work/wk_merged.apk
python scripts/fetch_sound.py --url "$TIKTOK_URL" --out work/tiktok/sound.bin
python scripts/prepare_jump_sound.py --src work/tiktok/sound.bin --outdir work/jump
python scripts/build_mod.py \
  --apk work/wk_merged.apk --clip work/jump/clip.wav --out mod.apk \
  --workdir build --apktool apktool.jar --zipalign zipalign \
  --apksigner apksigner --keystore mod.keystore --ks-pass 'HASŁO'
python scripts/verify_mod.py --apk mod.apk --original work/wk_merged.apk \
  --clip build/jump_clip.m4a --keystore mod.keystore --ks-pass 'HASŁO' \
  --apksigner apksigner --aapt2 aapt2 --report verify_report.json
```

`mod.keystore` (CN=WallKickers Mod) i hasło są trzymane jako sekrety repozytorium
(`MOD_KEYSTORE_B64`, `MOD_KS_PASS`) — klucz jest jednorazowy i służy wyłącznie
temu projektowi; zachowaj go, żeby kolejne wersje moda dało się instalować
jako aktualizacje.

## Instalacja na telefonie

1. Oryginalna gra może zostać zainstalowana — mod działa obok niej.
2. Zainstaluj `mod.apk` (zezwól na instalację z nieznanych źródeł).
3. Na pierwszym starcie gra poprosi o dostęp do pamięci/wibracji tak jak oryginał.
4. Skacz — każdy skok odtwarza dźwięk z TikToka.

## CS:GO skrzynki (dekompilacja assetów)

Mod reskinuje **wszystkie skrzynki/prezenty** w grze na skrzynki w stylu CS:GO
i podmienia dźwięki losowania na mechanikę ruletki:

| Asset | Co zawiera | Zmiana |
| --- | --- | --- |
| `Texture Groups/winaprize.ptex` | kapsuła "Win A Prize": zamknięta kula + wieko + taca | zamknięty case / odkręcone wieko / otwarta taca z poświatą |
| `Texture Groups/freegift.ptex` | darmowy prezent: zamknięte pudełko + otwarte | zamknięty case / otwarty case (wieko + świecąca taca) |
| `Samples/spin%1..%13.m4a` | tyknięcia koła fortuny | 13 wariantów mechanicznych "clicków" ruletki CS:GO |
| `Samples/ui_giftsplosion.m4a` | otwarcie nagrody | zapadka case'a + wzmach + dzwoneczki ujawnienia |
| `Texture Groups/themeSelect.ptex` | ikony motywów w kole fortuny | 6 ikon broni CS:GO z ramkami rarity (AK/AWP/M4/Deagle/Karambit/Nova) |
| `project.pgame` (katalog) | emitery cząstek konfetti | gravityY -300→-140, lifetime 1.0→2.5, angularVelocity 0.0→9.0 (dłuższy, wirujący burst) |

Formaty bez zmian (`.ptex` = 80 B nagłówka + surowe RGBA, dźwięk = AAC 44100
mono) — silnik wczytuje je jak oryginały, więc animacje otwierania wbudowane w
grę (rozlot wieka, wybuch konfetti, odsłonięcie nagrody) grają teraz na
grafikach case'ów. Edycja krzywych ruchu (`.panims`) nie jest możliwa z poziomu
danych — animacje są referencjonowane po ID w binarnym katalogu.

Dekompilacja/analiza (`scripts/`):
- `inspect_game.py`, `inspect_sprites.py`, `inspect_code.py` — parser binarnego
  katalogu `project.pgame` (obiekty = `[len][klucz][8B id][typ][len][wartość]`),
  mapowanie nazwa→plik, własności sprite'ów i cząstek.
- `parse_panimations.py`, `sprite_boxes.py` — format `.panims` (definicje
  sprite'ów: texGroup, `.ptex`, kwanty UV, `fps=60`), prostokąty pasów.
- `csgo_art.py` — rysuje 5 sprite'ów case'ów do atlasów (half-res + nearest ×2).
- `csgo_sounds.py` — syntezuje tyknięcia i otwarcie case'a (numpy → WAV → AAC).
- `csgo_weapons.py` — ikony broni rarity w kole fortuny.
- `patch_catalog_fx.py` — tuning emiterów konfetti w katalogu (same-length, offsets bez zmian).
- `apply_roulette.py` — wstrzykiwanie overlay ruletki CS:GO do zdekodowanego APK.

Efekt w grze: koło fortuny = ruletka broni CS:GO (13 wariantów tyknięć),
kapsuła/prezent = otwierany case (wieko odlatuje, taca ze świecącą nagrodą),
konfetti wiruje i opada dłużej. Krzywe ruchu `.panims` pozostają natywne —
animacje referencjonowane są po binarnych ID.

Gotowe assety są w repo (`work/csgo_assets/`) i wchodzi je build przez
`--assets-dir work/csgo_assets`; verify sprawdza ich SHA-256 w gotowym APK.
