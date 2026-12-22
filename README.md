# 🤖 Jarvis AI Assistant & Telegram Userbot

**Jarvis** — bu shaxsiy aqlli Telegram assistenti va userbot tizimi. U Termux (Android) va Linux muhitida to'liq avtonom ishlaydi.

---

## 🌟 Asosiy Imkoniyatlar

1. **💬 Tirik va Aqlli Avtojavob (Userbot):**
   - Oflayn vaqtingizda shaxsiy hisobingizga kelgan xabarlarga xuddi tirik insondek tabiiy, muloyim va aqlli javob qaytaradi.
   - Har bir suhbatdosh uchun kunlik limit va kontakt filtrlari (faqat tanlanganlarga yoki tanlanganlardan tashqari hammaga).
   - Suhbat yakunlangach, egasiga 3 soniyada tushunarli **ixcham hisobot** tayyorlab yuboradi.

2. **⚙️ Telegram Boshqaruvi (Telegram API ruxsat bergan doirada):**
   - Profil, bio, ism-familiya, username va fotosuratlar; yangi profil rasmi qo'yish uchun rasmni bot chatiga yuborib, tasdiqlash.
   - Xabarlarni oddiy yoki qalin, kursiv, tagi/ustidan chiziqli, spoiler va kod ko'rinishida yuborish.
   - O'z xabarini tahrirlash, boshqa xabarga javob berish, xabarga emoji reaksiya qo'yish/olish, xabarni kelajak vaqtiga rejalash.
   - Rasm, video, audio va hujjatlarni bot chatiga yuklab, tasdiqdan keyin kontaktga yuborish (Bot API yuklab olish limiti: 20 MB).
   - Maxfiylik va xavfsizlik (2FA holati, seanslar, bloklanganlar).
   - Chat papkalari (folderlar), kanallar, guruhlar, bildirishnomalar va akkaunt TTL boshqaruvi.

3. **🔄 Avtomatik Yangilanish (OTA):**
   - Kodlardagi yangilanishlarni GitHub orqali bot menyusidan bir tugma orqali yoki Termux terminalidan tortib olish.
4. **🎙 Ovozli buyruqlar:**
   - Telegram ovozli xabarlarini telefonda Whisper.cpp orqali o'zbekcha matnga aylantiradi, matnni ko'rsatadi va buyruq sifatida bajaradi. Audio transkripsiya uchun tashqi AI xizmatiga yuborilmaydi; tanilgan matn buyruqni tushunish uchun odatdagidek OpenRouter'ga uzatiladi.

---

## 🚀 O'rnatish (Termux - Android)

### 1. Repositoriyani klon qilish:
```bash
git clone https://github.com/USERNAME/REPO_NAME.git jarvis
cd jarvis
```

### 2. O'rnatish skriptini ishga tushirish:
```bash
bash setup.sh
```
*Skript barcha kerakli paketlarni o'rnatadi, sizdan kerakli kalitlarni so'rab `.env` faylini avtomatik yaratadi.*

### 3. Botni ishga tushirish:
```bash
jarvis
```

---

## 🔄 Yangilanishlarni olish (OTA Update)

Koddagi yangilanishlarni bir zumda tortib olish uchun:
```bash
jarvis update
# yoki
bash update.sh
```
*(Bu buyruq sizning shaxsiy `.env` va sessiyangizga tegmasdan, faqat yangi kodlarni yangilab beradi).*

### Ovozli buyruqlarni birinchi marta sozlash (Termux)

Yangilagandan so'ng loyiha papkasida bir marta ishga tushiring:
```bash
bash install_voice.sh
```
Bu `whisper.cpp` va `ffmpeg`ni o'rnatadi, o'zbek tilida aniqroq tanish uchun `small` modelini (taxminan 466 MB disk va 852 MB xotira) yuklab oladi hamda Telegram OGG audiosini WAV formatiga aylantiradi. Audio tashqi transkripsiya xizmatiga yuborilmaydi, lekin matnni buyruq sifatida tushunish uchun internet va OpenRouter kaliti kerak. Shovqinli audio va ism-shariflarda xato qolishi mumkin; tanilgan buyruqni tekshiring. Xabar yuborish va sozlamani o'zgartirish kabi amallar uchun bot avvalgidek tasdiq so'raydi.

---

## 📌 Foydali Buyruqlar

* `jarvis` — Botni ishga tushirish
* `jarvis update` — GitHub'dan yangilanishlarni olish
* `/menu` — Telegramda boshqaruv menyusini ochish
* `/version` — Versiya va tizim holatini tekshirish
* `/update` — Tizimni yangilash

## 🤖 AI sozlamasi va maxfiylik

- AI so'rovlari OpenRouter'ning `openrouter/free` routeridan o'tadi; u mavjud tekin modellar orasidan tanlaydi. Model, tezlik va limitlar o'zgarishi yoki tekin modellar vaqtincha band bo'lishi mumkin. Pullik Groq provider avtomatik chaqirilmaydi.
- Kalitni `.env` faylidagi `OPENROUTER_API_KEY` maydoniga kiriting; kalitni repo'ga joylamang.
- Suhbat matni javob yaratish uchun OpenRouter'ga yuboriladi. Maxfiy ma'lumotlarni xabarlarga kiritmang.
- Avtojavob o'zini Jarvis — egasining avtomatik yordamchisi deb tanishtirishi kerak; o'zini inson yoki akkaunt egasi deb ko'rsatmasligi lozim.
- Telefon, manzil va boshqa shaxsiy ma'lumot so'rovlari AI'ga yuborilmaydi; avtojavob muloyim tarzda egasidan so'rashni taklif qiladi. Telefon raqami faqat egasi aniq kontakt nomini ko'rsatib ruxsat so'raganda va tasdiqlash tugmasini bosganda ulashilishi mumkin.
- Masalan, `Oydinaga telefon raqamimni bir marta berishga ruxsat ber` deb so'rang. Tasdiqdan keyin ruxsat 24 soat amal qiladi; Oydina telefon raqamini aniq so'raganda, raqam bir marta yuboriladi. Boshqa kontaktlar yoki boshqa shaxsiy ma'lumotlar uchun ruxsat berilmaydi.
- Ruxsatni `telefon raqamimni ulashish ruxsatini bekor qil` deb bekor qiling. Ulashilgan raqam AI suhbat tarixiga, mahalliy avtojavob tarixiga yoki ilova loglariga yozilmaydi; Telegram yuborilgan xabarni o'sha chat tarixida saqlashi mumkin.
- Telegramdagi yuborish yoki sozlamani o'zgartirish kabi tasdiqlash tugmalari 10 daqiqadan keyin yaroqsiz bo'ladi.
- Xabarlarni formatlash faqat yuborilayotgan matnning ko'rinishiga ta'sir qiladi. Telegram ilovasining interfeys shriftini/o'lchamini bot o'zgartira olmaydi; buni Telegram ilovasining o'z Settings > Chat Settings bo'limidan sozlang.
- Media yuborish uchun avval `X faylini Y ga yubor` deb so'rang, so'ng faylni Jarvis bot chatiga yuklang va yuborishni tasdiqlang. Xabarni tahrirlash, reply yoki reaksiya qo'yishda bot mos xabarni aniq topib, bajarishdan oldin tasdiq ko'rsatadi.

