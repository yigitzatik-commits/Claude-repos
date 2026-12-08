# @posturlab yayın planı

Adım adım üretim akışı için `posturlab-video` skill'ine bak (`.claude/skills/posturlab-video/SKILL.md`).

## Takvim
- Yayın: **Salı, Perşembe, Pazar 18:00** (Europe/Istanbul)
- Hazırlık: yayından bir gün önce (Pazartesi, Çarşamba, Cumartesi) öğlen
- Video kullanıcı onaylamadan Buffer'a gönderilmez. Yayın günü 17:00'ye kadar onay
  gelmezse o video atlanır, sıradaki hazırlıkta kaldığı yerden devam edilir.

## Platformlar
| Platform | Nasıl | Ayarlar |
|---|---|---|
| YouTube (Posturlab) | Buffer, kanal `6b1383a68541f09ecb4f4b17` | type `short`, privacy `public`, categoryId `26`, madeForKids `false`, isAiGenerated `false` |
| TikTok (posturlab_) | Buffer, kanal `6b1383e08541f09ecb4f4d23` | herkese açık, isAiGenerated `false` |
| Instagram Reels | Kullanıcı kendisi paylaşır (profesyonel hesap yok) | Açıklama hazırlanıp kullanıcıya verilir |

Buffer organizasyonu: `6b138378b7c8bbd58b22f8f3` ("My organization"), ücretsiz plan: en fazla 10 planlanmış gönderi.
Buffer videoyu şu adresten çeker:
`https://raw.githubusercontent.com/yigitzatik-commits/claude-repos/main/shorts/out/<dosya>_muzikli.mp4`
(repo herkese açık; video `main`'e push edilmiş olmalı).

## Üretim
- Karakter ve stil: `mannequin_short.py` (boyun) ve `bel_short.py` örnek alınır; yeni konu için
  `shorts/<konu>_short.py` yazılır, yeni pozlar eklenir, örnek kareler render edilip kontrol edilir.
- Seslendirme: ElevenLabs, ses "Arman Kurt" (`r1r1ppYo40wJjlxE95dP`), model `eleven_v4`,
  **tek take** (`generations_count: 1`). Ücretsiz plan ayda ~10.000 karakter; video başına ~420.
  Dosya: `shorts/audio/<konu>_voice.mp3`. Sahne geçişleri kelime zamanlamalarına göre.
- Müzik: `python3 shorts/make_music.py shorts/out/<konu>.mp4 shorts/out/<konu>_muzikli.mp4`
- Metin kalıbı: kanca ("…mı ağrıyor?") → 3 hareket (tekrar/süre) → "Günde 2 kez tekrarla.
  Ağrın geçmiyorsa bir fizyoterapiste danış." Uzunluk ~30 sn.
- Açıklamalarda tıbbi uyarı her zaman olur; hareketleri kullanıcı (fizyoterapi öğrencisi) onaylar.

## Konu sırası
| # | Konu | Durum |
|---|---|---|
| 1 | Boyun (çene içe çekme, yan germe, omuz çevirme) | yayınlandı |
| 2 | Bel (pelvis eğme, gövde çevirme, ayakta geriye esneme) | yayınlandı |
| 3 | Kambur duruş / üst sırt (kürek kemiği sıkıştırma, göğüs açma, duvar meleği) | planlandı 2026-12-06 18:00 |
| 4 | Bilek ve el (bilek fleksör/ekstansör germe, parmak açma, yumruk aç-kapa) | planlandı 2026-12-10 18:00 |
| 5 | Kalça önü (oturarak kalça fleksörü germe, ayakta lunge germe, köprü) | bekliyor |
| 6 | Sırt üstü hareketliliği (oturarak yan eğilme, kollar yukarı uzanma, kedi-deve) | bekliyor |
| 7 | Bacak dolaşımı (ayak bileği pompası, topuk kaldırma, diz düzleştirme) | bekliyor |
| 8 | Arka bacak (oturarak hamstring germe, ayakta öne uzanma, baldır germe) | bekliyor |
| 9 | Omuz (kapı germe, kol çaprazlama, omuz silkme) | bekliyor |
| 10 | Doğru oturma (3 yaygın hata ve düzeltmesi) | bekliyor |
| 11 | 1 dakikalık ofis mola rutini (karışık 3 hareket) | bekliyor |
| 12 | Gergin trapez (trapez germe, omuz bırakma, nefes) | bekliyor |
