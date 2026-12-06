# claude-repos

Yiğit'in (fizyoterapi öğrencisi, Türkçe konuşur, kodlama geçmişi yok, az manuel iş ister) çalışma reposu.
İki işi var: **@posturlab** Shorts kanalı ve Claude Code skill koleksiyonu. Kısa, sade Türkçe yaz; teknik şeyi
sade anlat. Dışarıya bir şey yayınlamadan önce her zaman onay iste.

## Yapı
- `shorts/`: video üreticiler (`mannequin_short.py` boyun, `bel_short.py`, `kambur_short.py`), `make_music.py`,
  `audio/`, `out/` (bitmiş videolar), **`PLAN.md`** (takvim, kanal ID'leri, konu sırası).
- `.claude/skills/`: yüklenen 30 skill. `posturlab-video` = haftalık video akışı, burada tarif edilmiştir.
- `skills-library/`: yüklenmeyen 47 skill (yedek). Gerekirse adıyla iste ya da `.claude/skills/`'e taşı.
- `third_party_licenses/`: kopyalanan skill'lerin lisansları (Apache-2.0 / MIT).
- `.claude/settings.json`: yalnızca ElevenLabs ses indirmesine (curl) izin verir.

## @posturlab
- YouTube Shorts + TikTok: Buffer bağlayıcısıyla, Salı / Perşembe / Pazar 18:00 (İstanbul), herkese açık,
  yapay zekâ etiketi yok. Instagram: Yiğit kendisi paylaşır (profesyonel hesabı yok); açıklamayı ona ver.
- Yeni video için `posturlab-video` skill'ini kullan. Hareketleri Yiğit onaylamadan yayınlama.
- Repo **herkese açık**: gizli bilgi, anahtar, şifre yazma. Buffer videoyu buradan çeker (`raw.githubusercontent.com`).
- ElevenLabs kredi harcar: her ses için tek take. Ücretsiz plan ~10.000 karakter/ay.
- Haftalık hazırlık zamanlanmış görevi (Pzt/Çrş/Cmt 11:47) **"Posturlab otomasyon" konuşmasına** bağlıdır;
  onay isteği orada gelir. O konuşmayı silme veya arşivleme.

## Çalışma kuralları
- Yeni skill ekleyince lisansı `third_party_licenses/`'e koy, aynı adlı skill varsa üzerine yazma.
- Commit mesajlarını İngilizce yaz, yalnızca ilgili dosyaları `git add` et.
