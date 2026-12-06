# Skill kütüphanesi

Bu klasördeki skill'ler **yüklenmez**: Claude Code yalnızca `.claude/skills/` içindekileri
görür. Dosyalar silinmedi, burada yedekte duruyor.

## Birini kullanmak için
- Konuşmada adını söyle ("`pathfinder` skill'ini kullan"): Claude `skills-library/<ad>/SKILL.md`
  dosyasını okur ve yönergelerini uygular.
- Kalıcı olarak yüklemek için klasörü `.claude/skills/` altına taşı:
  `git mv skills-library/<ad> .claude/skills/<ad>`

## Notlar
- Birbirine bağlı skill'ler vardır (ör. `to-spec` → `to-tickets` → `implement-spec`,
  `setup-matt-pocock-skills` bunların kurulumudur). Birini taşırken zincirdekileri de taşı.
- `caveman-compress` ve diğer caveman skill'leri çalışmak için `caveman` skill'ini bekler.
- Kaynaklar ve lisanslar: `third_party_licenses/`.
