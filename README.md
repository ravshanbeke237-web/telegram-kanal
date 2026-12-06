# Biologiya kanali — avtomatik postlar

Kanalga har kuni **08:47** va **18:47** (Toshkent vaqti) postlar avtomatik chiqadi.

| Fayl | Vazifasi |
|---|---|
| `kontent.json` | Barcha postlar: haftalar → kunlar → ertalab/kechqurun |
| `post.py` | Bugungi postlarni Telegram'ga yuboradi |
| `.github/workflows/kunlik-post.yml` | Jadval (cron) |
| `.github/workflows/telegram.yml` | Faqat qo'lda ulanish sinovi |

## Post turlari (`kontent.json`)

```json
{ "tur": "matn", "matn": "<b>Qalin</b> matn..." }
{ "tur": "quiz", "savol": "...", "variantlar": ["to'g'ri", "b", "c", "d"], "togri": 0, "izoh": "..." }
{ "tur": "sorovnoma", "savol": "...", "variantlar": ["a", "b"] }
```

- Quiz variantlari yuborishda aralashtiriladi, `togri` — to'g'ri javobning ro'yxatdagi o'rni (0 dan).
- Cheklovlar: savol ≤ 300, variant ≤ 100, izoh ≤ 200 belgi. `kontent.json` push qilinganda avtomatik tekshiriladi.

## Yangi hafta qo'shish
`haftalar` ro'yxatiga yangi hafta obyektini qo'shing (`dushanba` … `yakshanba`). Kontent tugasa, Actions qizil bo'lib eslatadi.

## Qo'lda yuborish
**Actions → Kunlik postlar → Run workflow** → slot va sanani tanlang.
