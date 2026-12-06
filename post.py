"""Kanalga kunlik postlarni yuboradi.

kontent.json dan bugungi kun (Toshkent vaqti) va vaqt oralig'i
(ertalab / kechqurun) uchun postlarni olib, Telegram'ga jo'natadi.

Muhit o'zgaruvchilari:
  TELEGRAM_TOKEN, TELEGRAM_CHAT_ID  - majburiy (tekshiruv rejimidan tashqari)
  SLOT      - "ertalab" yoki "kechqurun" (bo'sh bo'lsa soatga qarab aniqlanadi)
  SANA      - YYYY-MM-DD, sinov uchun boshqa kunni tanlash (ixtiyoriy)
  TEKSHIRUV - "1" bo'lsa hech narsa yubormaydi, faqat kontentni tekshiradi
"""
import datetime as dt
import json
import os
import random
import sys
import time
import urllib.request

TOSHKENT = dt.timezone(dt.timedelta(hours=5))
KUNLAR = ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"]


def tekshir(kontent):
    """Telegram cheklovlarini oldindan tekshiradi."""
    xatolar = []
    for h, hafta in enumerate(kontent["haftalar"], 1):
        for kun, slotlar in hafta["kunlar"].items():
            for slot, postlar in slotlar.items():
                for i, p in enumerate(postlar, 1):
                    joy = f"{h}-hafta/{kun}/{slot}/{i}"
                    if p["tur"] == "matn":
                        if len(p["matn"]) > 4096:
                            xatolar.append(f"{joy}: matn 4096 belgidan uzun")
                    elif p["tur"] in ("quiz", "sorovnoma"):
                        if len(p["savol"]) > 300:
                            xatolar.append(f"{joy}: savol 300 belgidan uzun")
                        if not 2 <= len(p["variantlar"]) <= 10:
                            xatolar.append(f"{joy}: variantlar soni 2-10 bo'lishi kerak")
                        for v in p["variantlar"]:
                            if len(v) > 100:
                                xatolar.append(f"{joy}: variant 100 belgidan uzun: {v}")
                        if p["tur"] == "quiz":
                            if not 0 <= p["togri"] < len(p["variantlar"]):
                                xatolar.append(f"{joy}: 'togri' indeksi noto'g'ri")
                            if len(p.get("izoh", "")) > 200:
                                xatolar.append(f"{joy}: izoh 200 belgidan uzun")
                    else:
                        xatolar.append(f"{joy}: noma'lum tur {p['tur']}")
    return xatolar


def api(token, metod, maydonlar):
    sorov = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{metod}",
        data=json.dumps(maydonlar).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(sorov, timeout=30) as javob:
        natija = json.load(javob)
    if not natija.get("ok"):
        raise RuntimeError(natija)
    return natija


def yubor(token, chat_id, p):
    if p["tur"] == "matn":
        return api(token, "sendMessage", {
            "chat_id": chat_id, "text": p["matn"], "parse_mode": "HTML",
            "link_preview_options": {"is_disabled": True},
        })
    variantlar = list(p["variantlar"])
    maydonlar = {"chat_id": chat_id, "question": p["savol"], "is_anonymous": True}
    if p["tur"] == "quiz":
        togri_javob = variantlar[p["togri"]]
        random.shuffle(variantlar)  # to'g'ri javob har doim A bo'lib qolmasin
        maydonlar.update(type="quiz", correct_option_id=variantlar.index(togri_javob))
        if p.get("izoh"):
            maydonlar["explanation"] = p["izoh"]
    maydonlar["options"] = [{"text": v} for v in variantlar]
    return api(token, "sendPoll", maydonlar)


def main():
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kontent.json")
    with open(yol, encoding="utf-8") as f:
        kontent = json.load(f)

    xatolar = tekshir(kontent)
    if xatolar:
        print("Kontentda xatolar:\n" + "\n".join(xatolar))
        sys.exit(1)
    if os.environ.get("TEKSHIRUV") == "1":
        print("✅ Kontent to'g'ri.")
        return

    hozir = dt.datetime.now(TOSHKENT)
    sana = dt.date.fromisoformat(os.environ["SANA"]) if os.environ.get("SANA") else hozir.date()
    slot = os.environ.get("SLOT") or ("ertalab" if hozir.hour < 14 else "kechqurun")

    boshlanish = dt.date.fromisoformat(kontent["boshlanish"])
    farq = (sana - boshlanish).days
    if farq < 0:
        print(f"Hali boshlanmagan ({kontent['boshlanish']}). Hech narsa yuborilmadi.")
        return
    hafta_raqami = farq // 7
    if hafta_raqami >= len(kontent["haftalar"]):
        print(f"⚠️ {hafta_raqami + 1}-hafta uchun kontent yo'q. kontent.json ga yangi hafta qo'shing.")
        sys.exit(1)

    kun = KUNLAR[sana.weekday()]
    postlar = kontent["haftalar"][hafta_raqami]["kunlar"].get(kun, {}).get(slot, [])
    print(f"{sana} ({kun}), {slot}: {len(postlar)} ta post")

    token = os.environ["TELEGRAM_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    for p in postlar:
        yubor(token, chat_id, p)
        print("  ✓", p["tur"], (p.get("savol") or p.get("matn", ""))[:50].replace("\n", " "))
        time.sleep(3)


if __name__ == "__main__":
    main()
