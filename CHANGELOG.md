# Changelog — Spetion Exam

Har bir versiyada nima qo'shilgani va tuzatilgani. Texnik tafsilotlar `CLAUDE.md` da.
Versiya raqamlari ish bosqichlariga qarab qo'yilgan (rasmiy release tag emas).

**Holat:** v1.0 jonli (https://exam.spetion.uz). v1.1 dan keyingilari lokal qurilgan va tekshirilgan; VPS'ga deploy qilinishi alohida qadam (backend `alembic upgrade head` + `pip install -r requirements.txt`, frontend `dist/`).

---

## Maktab admini (direktor) va tashkilotlarni ajratish (2026-11-29)
- **Maktab admini**: `users.school_id` (migratsiya `e8a3f5c1d9b7`). Maktabi bor admin = o'sha maktab direktori: sinflar, o'quvchilar, ustozlar, imtihonlar, natijalar, reytinglar va bosh sahifa faqat o'z maktabi bo'yicha (`app/core/scope.py`). Boshqa maktab ma'lumoti unga «topilmadi» (404) bo'lib ko'rinadi. Maktabsiz admin — bosh administrator (founder), hammasini ko'radi.
- Direktor yaratgan ustoz o'sha maktabniki (`users.school_id`); boshqa maktab sinfiga biriktira olmaydi, o'quvchini boshqa maktab sinfiga o'tkaza olmaydi.
- Faqat bosh admin: maktab yaratish, fan nomini o'zgartirish/o'chirish (fanlar umumiy), chorak sanalari (umumiy).
- **Reyting aralashmaydi**: parallel («8-sinflar») va «butun maktab» reytingi endi bitta maktab ichida (`school_id`); avval hamma tashkilot o'quvchilari bitta ro'yxatga tushardi. Bosh admin reyting sahifasida maktab tanlaydi.
- Tuzatildi: `GET /admin/classes/{id}/subjects/{id}/performance` sinfga ruxsatni tekshirmasdi.
- Sarlavhada direktor maktabi nomi; `/auth/me` da `school_id`/`school_name`.
- Direktor hisobi: `python -m scripts.create_admin <login> <parol> "<Ism>" --school "<Maktab>"` (yoki mavjud admin: `<login> --set-school "<Maktab>"`).
- Tuzatildi: fayl yuklagan ustozni o'chirishda 500 (exam_uploads FK) — endi imtihonsiz qolgan yuklamalari o'chadi, imtihonga bog'langani bo'lsa 409.
- 6 yangi test (`test_school_admin.py`); exam-new'da API orqali to'liq sinov (direktor -> ustoz -> DOCX -> nashr -> o'quvchi -> baho -> reyting, ikki maktab ajratilishi): 31/31.

## Ko'p tashkilotli exam + ERP integratsiyasi (2026-11-22, lokal)
- **Ko'p tashkilot**: bitta platformada bir nechta maktab/o'quv markaz (`schools`); har sinf (va u orqali imtihon, natija) o'z maktabiga tegishli. Migratsiya kerak emas (jadval va `school_id` avvaldan bor).
- `GET/POST /api/v1/admin/schools`; `POST /admin/classes` ixtiyoriy `school_id` oladi (berilmasa birinchi maktab, avvalgidek); sinf javoblarida `school_id`/`school_name`; bir xil `5-A` boshqa maktabda alohida bo'lishi mumkin.
- O'quvchi kirishida sinf ro'yxati maktab bo'yicha guruhlanadi (bittadan ko'p maktab bo'lsa); admin sinf yaratishda maktab tanlaydi.
- **ERP uchun o'qish API'si** `/api/v1/integration/*` (`ERP_API_KEY`; bo'sh bo'lsa o'chiq): o'quvchilar (maktab bilan) va o'quvchi dinamikasi (reytingsiz).
- Hali yo'q: ustoz/admin ko'rinishini maktab bo'yicha cheklash (hozir admin hamma maktabni ko'radi, ustoz o'z sinflarini).
- Testlar: 245 ta.

---

## v2.3 — Sinf natijalari va dinamikasi (2026-noyabr)
- **Sinf natijalari** sahifasi (`Sinf → Sinf natijalari`): butun sinf bitta jadvalda — o'quvchilar qator, har bir imtihon va fan ustun, Jami %, o'rin, pastda sinf o'rtachasi.
- Davrni tanlash: Bugun, oxirgi 7 kun, 1–4-chorak, butun yil yoki sanadan–sanagacha. Rasm sifatida yuklab olish (Telegram uchun) va chop etish.
- **Sinf dinamikasi** (alohida tab): sinfning umumiy darajasi "boshida → hozir", 70%+/50–70%/50%− bo'yicha o'quvchilar soni, fanlar radari, chorak ustunlari, vaqt chizig'i, fan × oy xaritasi, fanlar jadvali va har bir o'quvchining "boshida → hozir" o'zgarishi (saralanadi, ism bosilsa shaxsiy dinamika ochiladi).
- **Kim nimani ko'radi:** fan ustozi faqat o'z fanini; sinf rahbari va admin hamma fanni. Jami, o'rin va o'rtachalar ham faqat ko'rinadigan fanlar bo'yicha hisoblanadi.
- **Kunlik natijalar** sahifasida endi sana tanlash bor va u ham fan bo'yicha cheklanadi (avval sinfga ulangan hamma ustoz hamma fanni ko'rardi).

## v2.2 — Iqtisod yo'nalishi uchun choraklik shablon (2026-noyabr)
- Choraklik shablonda **bitta fan ham asosiy, ham majburiy** bo'lishi mumkin (masalan iqtisod: asosiy fanlar Matematika va Ingliz tili, majburiylari Matematika, Tarix, Ona tili). Faqat bir xil fan + bir xil tur ikki marta qo'shilmaydi.
- Ikki "Matematika" bloki chalkashmasligi uchun nomlari "Matematika (asosiy)" / "Matematika (majburiy)" ko'rinishida chiqadi (faqat fan takrorlansa).
- O'quvchi portfoliosi va dinamikada bir imtihondagi ikki Matematika bloki **bitta natija** bo'lib birlashadi.
- Matematika ustozi ikkala Matematika blokini yozadi.

## v2.1 — O'zlashtirish dinamikasi (2026-noyabr)
- Har bir o'quvchi uchun bitta sahifa: yil boshidan hozirgacha barcha imtihonlar (nazorat, choraklik, har qanday fan). O'quvchi, ustoz va admin uchun bir xil.
- Umumiy daraja halqasi, "yil boshida → hozir" o'zgarishi, fanlar radari (animatsiya bilan), chorak-chorak ustunlari, vaqt chizig'i (sinf o'rtachasi bilan), fan × oy issiqlik xaritasi, fanlar bo'yicha kartalar.
- Sinfdagi o'rin **faqat ustoz/admin** ko'radi, o'quvchi ko'rmaydi.
- Ota-onalar uchun **A4 PDF hisobot** (logotip bilan, 2 sahifa, PDF kutubxonasiz).
- Qatnashmagan imtihon 0 deb hisoblanmaydi; tekshirilmagan yozma javob belgilanadi.
- Eski fanlar bo'yicha profil kartalari shu sahifa bilan almashtirildi.
- Tuzatish: telefonda ustoz sahifasida gorizontal siljish.
- Ma'lum kamchilik: tekshirilmagan yozma javob 0% sifatida chiziqqa ta'sir qiladi.

## v2.0 — Choraklik imtihonlar va tahlil (2026-noyabr)
- **Choraklik imtihon** (oliy ta'lim testi uslubida): 2 asosiy + 3 majburiy fan, masalan 189 ball, 180 daqiqa; 8-sinfdan yuqori sinflar; har bir blokni o'sha fan ustozi yozadi. Shablonlar, blok "tayyor" belgisi, admin nashr qiladi.
- Choraklik natijalar portfolioda "Choraklik" belgisi bilan; umumiy reytingda Hammasi / Nazorat / Choraklik filtri.
- Imtihon topshirish sahifasi qayta yozildi: kirish ekrani, savollar navigatori, bloklar, xavfsiz javob saqlash (qayta urinish), topshirishdan oldin tasdiq.
- **"O'quvchi ko'zi bilan ko'rish"** — imtihonni o'quvchi ekranida oldindan ko'rish.
- Savollar tahlili (qaysi savol qiyin, qaysi variant tanlangan), natijalarni CSV'ga eksport, chop etish.
- Imtihon ro'yxati endi **joriy chorak** bo'yicha (arxivlash o'rniga); chorak kalendari admin panelda tahrirlanadi (1-chorak 1.09–5.11, 2-chorak 6.11–11.01, 3-chorak 12.01–7.04, 4-chorak 8.04–1.07).
- **Parser qayta ishlandi** (3 ta haqiqiy fayl bilan): 15/14/0 → 20/20/20 savol. Bir qatorda bir nechta variant, qalin harf bilan belgilangan javob, jadval, pastki/yuqori indekslar, PDF darajalari.
- Yuklash endi saytni qotirmaydi (fon vazifasi).
- AI baholay olmagan yozma javob "ustoz tekshiradi" holatida (0 emas).
- O'zgarish: bitta qalin variant endi "ishonchli" (yuqori) deb hisoblanadi.

## v1.2 — Muallifga qulaylik, tezlik, boy matn (2026-oktyabr)
- Xatolar va tasdiqlar ekranda ko'rinadigan toast bilan (oldin sahifa tepasida yo'qolib qolardi).
- Parser: `20.Savol`, `A.Insert` kabi bo'shliqsiz belgilar; Word avto-raqamlash; kutilgan savollar soni ogohlantirishi.
- Tezlik: N+1 so'rovlar tuzatildi, dashboard bitta so'rov, route bo'yicha lazy yuklash, shriftlar o'zimizda.
- Qidiruv ko'rinishi (SEO): meta, sitemap, robots, manifest; chop etiladigan parol varaqlarida QR.
- **Boy matn va formulalar** (TipTap + KaTeX) savol/variantlarda, sanitizatsiya bilan.
- **Imtihon himoyasi** (maktab kompyuterlari): to'liq ekran, chiqib ketsa ogohlantirish, nusxalashni bloklash.
- **Arxiv** (bayroq sifatida), filtrlanadigan va sahifalanadigan imtihon ro'yxati, kunlar bo'yicha guruhlash.
- `Exam.status` hech qachon "active" bo'lmasligi sababli yolg'on belgilar tuzatildi — endi hisoblanadigan `phase` (draft/upcoming/live/finished).

## v1.1 — Birinchi demodan keyingi ishlar (2026-sentyabr–oktyabr)
- **Portfolio**: har fan bo'yicha chiziqli grafik (o'quvchi va ustoz uchun).
- **Sinf kunlik natijalari**: bitta jadval, rasm sifatida yuklab olib Telegramda ulashish (bot emas).
- **Umumiy reyting**: sinf, parallel sinflar (sinf darajasi) va maktab bo'yicha.
- **Past/yuqori o'zlashtiruvchilarni ko'rish** va natijalar sahifasini chop etish.
- **Imtihonni parallel sinflarga nusxalash**.
- **AI baholaydigan qisqa javob** (Haiku 4.5), ustoz o'zgartira oladi; ustoz etalon javob beradi.
- **Skrinshot qo'yish** (Ctrl+V) savol va variantlarga; variantlar soni 2 dan boshlab.
- Skanerlangan PDF/matematika testlari bilan ishlash: ikkita haqiqiy parser xatosi topilib tuzatildi, OCR cheklovi qabul qilindi.
- Qo'lda imtihon kiritish rejimi (faylsiz).
- Javob matni natijada imtihon oynasi yopilgandan keyin ochiladi (o'quvchilar bir-biriga aytib bermasligi uchun).
- Admin: to'liq tahrirlash/o'chirish (sinf, fan, o'quvchi, ustoz), sinf rahbari, ommaviy o'quvchi import, sinf bo'yicha parol almashtirish, parolni ko'rsatish tugmasi.
- Dashboard "Hozir jonli" bloki; chap yon panel; sinflar/ustozlar qidiruvi; keng ekran.
- Tuzatishlar: qorong'i rejimda belgilangan javob o'qilmasligi, natija sahifasidagi noto'g'ri savol tartibi, tugma ichida tugma, qora-qora raqamlar.
- Tahrirlash: imtihonni hech kim boshlamaguncha nashrdan keyin ham tahrirlash mumkin.

## v1.0 — Birinchi ishga tushirish
- O'quvchi sinfini tanlab kiradi, jadval bo'yicha imtihon topshiradi; server vaqt nazorati (`deadline_at`), avtomatik topshirish.
- Ustoz PDF/DOCX yuklaydi → parser savollarga ajratadi → ustoz tekshiradi → jadval qo'yib nashr qiladi.
- Avtomatik baholash, sinf bo'yicha reyting, fan bo'yicha statistika.
- UZ/RU interfeys, yorug/qorong'i rejim, parolni o'zgartirish.
- FastAPI + PostgreSQL + React (Vite/TypeScript); DigitalOcean VPS'da deploy: https://exam.spetion.uz.
- Maktab strukturasi (25 sinf, 20 fan, 48 ustoz) import qilingan.

---

## Keyingi rejalar (hal qilinmagan)
- Mavzu bo'yicha tahlil (savollarga mavzu belgisi kerak).
- Chorak ballini oldindan taxmin qilish.
- Natija sahifasida rasmli savollarni ko'rsatish.
- Sinf reytingida sinfdoshlar ismini yashirish (maktab qarori).
- Telefondan imtihon boshlashni taqiqlash (qaror qilinmagan).
