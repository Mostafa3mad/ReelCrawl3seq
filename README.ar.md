<div align="center" dir="rtl">

<img src="static/assets/logo.jpg" alt="ReelCrawl3seq" width="96" height="96" />

# ReelCrawl3seq

**حوّل كتالوج موقع مشاهدة لبيانات JSON منظمة: مسلسلات ومواسم وحلقات وروابط سيرفرات المشاهدة، مع لوحة تحكم في المتصفح تشغّل منها وتتابع كل حاجة لحظة بلحظة.**

### ⚡ ~200,000 طلب HTTP · ~320 حلقة في الدقيقة · 0 أخطاء

| 🌐 الطلبات في السحب الكامل | 🚀 السرعة (6 threads) | 🎬 الحلقات | ⏱️ السحب الكامل | 🔁 التشغيل التاني |
|:-:|:-:|:-:|:-:|:-:|
| **~200,000** | **~12 طلب/ثانية**<br>~320 حلقة/دقيقة | **98,567** | **~5 ساعات** | **دقايق** |

| الخطوة | بتطلب إيه | عدد الطلبات |
|---|---|:-:|
| ١. Sitemap | طلب لكل صفحة لستة | **55** |
| ٢. المسلسلات والحلقات | صفحة المسلسل + 3 لكل موسم زيادة (AJAX، صفحة الحلقة، صفحة الموسم) + صورة | **~5,700** |
| ٣. السيرفرات | صفحة المشاهدة + طلب AJAX لكل سيرفر: **2 لكل حلقة** غالبًا، ولحد 12 | **~200,000** |
| **السحب كامل** | | **~200,000 طلب HTTP** |

> **سريعة وخفيفة من الأساس:** من غير متصفح، طلبات مباشرة لـ AJAX الموقع بعد الـ reverse engineering، thread pool واحد لكل الحلقات، من غير أي مكتبات خارجية، وبتكمّل من مكان ما وقفت.

<!-- Stack -->
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES%20Modules-F7DF1E?logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JSON](https://img.shields.io/badge/Data-JSON-000000?logo=json&logoColor=white)
![REST API](https://img.shields.io/badge/REST-JSON%20API-009688)
![Dependencies](https://img.shields.io/badge/dependencies-zero-success)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

<!-- Techniques -->
![Web Scraping](https://img.shields.io/badge/Web%20Scraping-%E2%9C%94-blueviolet)
![Web Crawling](https://img.shields.io/badge/Web%20Crawling-%E2%9C%94-blueviolet)
![Reverse Engineering](https://img.shields.io/badge/Reverse%20Engineering-AJAX%20%26%20JS-critical)
![JS Analysis](https://img.shields.io/badge/JS-Deobfuscation%20%26%20Analysis-orange)
![Automation](https://img.shields.io/badge/Automation-Pipeline-informational)
![Multithreading](https://img.shields.io/badge/Concurrency-Multithreaded-blue)
![No Headless Browser](https://img.shields.io/badge/Headless%20browser-not%20needed-success)

<!-- Scale -->
![Requests](https://img.shields.io/badge/HTTP%20requests-~200K%20per%20full%20crawl-red)
![Episodes](https://img.shields.io/badge/episodes%20indexed-98%2C567-brightgreen)
![Series](https://img.shields.io/badge/series-1%2C072-brightgreen)
![Speed](https://img.shields.io/badge/speed-~12%20req%2Fs%20on%206%20threads-yellow)
![Mobile](https://img.shields.io/badge/dashboard-mobile%20ready-ff69b4)

<!-- Contact -->
[![Hire me](https://img.shields.io/badge/Hire%20me-custom%20scrapers%20%26%20automation-e11d48?style=for-the-badge)](#اشتغل-معايا)

[English](README.md) · [العربية](README.ar.md)

<img src="docs/screenshots/dashboard.png" alt="لوحة التحكم" width="900" />

</div>

<div dir="rtl">

## نبذة

**ReelCrawl3seq** أداة بتلف على كتالوج مسلسلات موقع 3seq، وبتبني عندك مكتبة محلية منظمة فيها:

- كل **مسلسل** بالبوستر والقصة والمعلومات (الأبطال، النوع، سنة الإنتاج، البلد…)
- كل **موسم** وليه صورة لوحده
- كل **حلقة** بالعنوان والوصف والمدة
- كل **سيرفرات المشاهدة** لكل حلقة (اسم السيرفر ← رابط الـ embed)

البيانات بتتحفظ ملفات JSON سهلة القراية مع صور الغلاف، فولدر لكل مسلسل وموسم، وجاهزة تستخدمها في تطبيقك أو موقعك أو قاعدة بياناتك.

الأداة معمولة للشغل الطويل على آلاف الصفحات: بتشتغل بالتوازي، **بتكمّل** من مكان ما وقفت، وتقدر **توقفها مؤقتًا أو نهائيًا** بأمان، و**تعيد** الناقص بس. تشغّلها من لوحة التحكم أو من الـ terminal.

> **من غير أي مكتبات خارجية:** Python standard library بس، والواجهة HTML/CSS/JS عادي. مفيش `pip install` ولا `npm` ولا build.

## قوة الأداة

| | |
|---|---|
| 🗂️ **بتسحب كتالوج كامل** | **55 صفحة ← 1,072 مسلسل ← 2,007 موسم ← 98,567 حلقة**، كلهم من رابط بداية واحد |
| ⚡ **سريعة ومن غير متصفح** | حوالي **12 طلب في الثانية** بـ 6 threads بس، يعني حوالي **320 حلقة في الدقيقة**، بطلبات مباشرة لـ AJAX الموقع |
| 🔁 **عمرك ما هتبدأ من الأول** | وقّفها، اقفل الجهاز، وارجع بكرة: هتكمّل من مكانها وتجيب الجديد أو الناقص بس |
| 🎛️ **تحكم كامل ولحظي** | شغّل أو وقّف أو كمّل أي خطوة من اللوحة أو الـ terminal، وتابع التقدم والـ log كل ثانية |
| 🔎 **بتلاقي الناقص وتصلحه** | فلتر المسلسلات الناقصة، وشوف بالظبط أنهي حلقة ملهاش سيرفرات، وأعدها بضغطة |
| 📦 **بيانات جاهزة للاستخدام** | كل موسم ليه `info.json` و`cover.jpg` جاهزين لتطبيق أو قاعدة بيانات أو بوت أو Excel |

</div>

<p align="center">
  <img src="docs/screenshots/library.png" alt="المكتبة" width="900" />
  <br/><sub><b>المكتبة بعد سحبة واحدة:</b> 921 مسلسل بالصور ونسبة الاكتمال، مع بحث وفلترة.</sub>
</p>

<p align="center">
  <img src="docs/screenshots/servers.png" alt="سيرفرات الحلقة" width="900" />
  <br/><sub><b>كل سيرفرات الحلقة:</b> افتح أو انسخ الرابط بضغطة، والحلقة دي ليها 11 سيرفر.</sub>
</p>

<p align="center">
  <img src="docs/screenshots/mobile-dashboard.jpg" alt="الموبايل" width="240" />
  &nbsp;
  <img src="docs/screenshots/mobile-library.jpg" alt="الموبايل" width="240" />
  &nbsp;
  <img src="docs/screenshots/mobile-series.jpg" alt="الموبايل" width="240" />
  <br/><sub><b>شغالة على الموبايل:</b> تابع السحب الطويل من تليفونك.</sub>
</p>

<div dir="rtl">

## معمولة لمين

| لو انت… | هتستخدمها علشان… |
|---|---|
| **مطوّر بيعمل موقع أو تطبيق أو بوت مشاهدة** | تاخد بيانات JSON جاهزة بالمسلسلات والحلقات وروابط السيرفرات وتبني عليها |
| **بتجمع بيانات أو بتعمل أرشيف** | تحتفظ بنسخة محلية محدّثة من الكتالوج والصور، وتحدّث الجديد بس |
| **بتدير محتوى موقع** | تشوف بسرعة الحلقات اللي سيرفراتها ناقصة أو بايظة وتعيد استخراجها بضغطة |
| **محلل بيانات أو باحث** | تدرس الكتالوج: الأنواع، البلاد، سنين الإنتاج، المدبلج والمترجم، عدد الحلقات… |
| **بتتعلم** | تذاكر مثال حقيقي لـ scraper نضيف ومتقسّم: HTTP، parsing، تخزين، شغل في الخلفية، ولوحة تحكم، كل حاجة في ملف لوحدها |

## مين محتاج الشغل ده

المشروع ده مثال على مهارة أكبر: **إنك تطلّع بيانات منظمة من مواقع ملهاش API، وتعمل automation للشغل اللي حواليها.** ونفس الفكرة بتنفع في أي مجال تقريبًا:

| المجال | الاحتياج |
|---|---|
| 🎬 **مواقع وتطبيقات المشاهدة** | تبني كتالوج محتوى وتحدّثه أول بأول: عناوين وصور وحلقات وروابط |
| 🛒 **التجارة الإلكترونية** | تتابع أسعار المنافسين والمخزون والمنتجات الجديدة، وتزامن كتالوج المورّدين مع متجرك |
| 🏠 **العقارات** | تجمع إعلانات من أكتر من موقع في قاعدة بيانات واحدة |
| 💼 **التوظيف** | تجمع الوظائف أو بيانات الشركات علشان تعمل matching وتحليل للسوق |
| 📈 **التسويق والـ SEO** | تراقب محتوى المنافسين وترتيبهم وتقييماتهم وإعلاناتهم |
| 📰 **الأخبار والأبحاث** | تجمع مقالات أو منشورات أو بيانات عامة للتحليل والأرشفة |
| 🤖 **البوتات والـ automation** | تغذّي بوتات تليجرام وديسكورد والتنبيهات والـ dashboards ببيانات جديدة لوحدها |
| 🧪 **الجودة والتشغيل** | تكتشف اللينكات البايظة والمحتوى الناقص في المواقع الكبيرة |

لو عندك موقع محتاج تاخد منه بيانات، أو شغلانة بتكررها كل يوم بإيدك، فغالبًا تتعمل automation. [كلّمني](#اشتغل-معايا).

## المميزات

### الاستخراج
- **3 خطوات:** sitemap ← المسلسلات والحلقات ← السيرفرات. كل خطوة لوحدها أو كلهم مرة واحدة.
- **مسلسل واحد:** حط رابط مسلسل ينزل بكل مواسمه وسيرفراته.
- **بيفهم المواسم:** كل موسم ليه فولدر وصورة وقصة ومعلومات خاصة بيه.
- **المعلومات كاملة:** العنوان، القصة، البوستر، الأبطال، النوع، السنة، البلد، اللغة، الحالة…
- **تفاصيل الحلقة:** العنوان، الوصف، المدة (`HH:MM:SS`)، ورابط كل سيرفر.
- **توحيد الدومين:** الروابط اللي جاية من دومينات 3seq التانية بتتحوّل للدومين اللي بتسحب منه.

### الاعتمادية
- **تشغيل بالتوازي** من 1 لـ 20 thread.
- **نقطة استكمال:** بيفتكر المسلسلات اللي خلصت، فلو الشغل اتقطع يكمّل من مكانه.
- **تخطّي الجاهز:** الحلقة اللي ليها سيرفرات ومدة ووصف ما بتتسحبش تاني.
- **إيقاف مؤقت / استكمال / إيقاف** في أي وقت من غير ما البيانات تبوظ.
- **حفظ آمن:** الملف بيتكتب في ملف مؤقت الأول، فلو حصل crash ما يفضلش ملف نصه مكتوب.
- **إعادة محاولة تلقائية** لما النت يقطع.
- **ملف log كامل** لكل تشغيل، وتقدر تنزّله من اللوحة.

### لوحة التحكم
- **متابعة لحظية:** نسبة التقدم وعدد اللي خلص ونجح وفشل والوقت والمرحلة الحالية.
- **Console مباشر** بفلاتر (info، success، warn، error).
- **المكتبة:** بوسترات فيها بحث وفلتر (كامل / ناقص) وترتيب وصفحات.
- **صفحة المسلسل:** البوستر والقصة والمعلومات، وتبويبات للمواسم، وسيرفرات كل حلقة بزرار فتح وزرار نسخ.
- **إصلاح بضغطة:** أعد حلقة واحدة، أو كل الحلقات الناقصة في المسلسل.
- **وضع فاتح وغامق** (بيمشي مع جهازك، وفيه زرار تبديل).
- **بتشتغل على الكمبيوتر والتابلت والموبايل.**
- **بتدعم العربي:** العناوين العربي بتتعرض يمين لشمال صح.

### سطر الأوامر
- كل حاجة في اللوحة تقدر تعملها من الـ terminal بنفس الكود ونفس النتيجة.

## التقنيات المستخدمة

| الطبقة | التقنية | بتستخدم في |
|---|---|---|
| **اللغة** | Python 3.10+ | المحرّك والسيرفر كله، من الـ standard library بس |
| **طلبات HTTP** | `urllib.request` | التحميل بـ headers مخصصة وإعادة محاولة |
| **التوازي** | `ThreadPoolExecutor`, `threading` | سحب متوازي، و thread في الخلفية، وإيقاف مؤقت وإيقاف، و locks |
| **التحليل** | `re` (Regex), `html` | استخراج سريع من HTML من غير DOM parser |
| **التخزين** | `json`, `os` | ملفات JSON منظمة وحفظ آمن وصور |
| **السيرفر** | `http.server` | JSON API وملفات الواجهة والصور |
| **سطر الأوامر** | `argparse` | أوامر الـ terminal |
| **الواجهة** | HTML5, CSS3, JavaScript (ES Modules) | لوحة تحكم Single-Page من غير framework ولا build |

**مش محتاجة:** Selenium ولا Playwright ولا Puppeteer ولا BeautifulSoup ولا Requests ولا Scrapy ولا Flask ولا React ولا Node.js.

## الهندسة العكسية (Reverse Engineering)

أغلب البيانات مش موجودة في الـ HTML اللي بيرجع من طلب عادي: المواسم والسيرفرات بيحمّلهم JavaScript الموقع بعد ما الصفحة تفتح. فبدل ما نشغّل متصفح حقيقي ونضغط على الأزرار، **حلّلنا وفكّينا كود الـ JavaScript** بتاع الموقع، وعرفنا الـ AJAX endpoints المستخبية اللي بيكلمها، والأداة بتكلمها مباشرة.

| المطلوب | الموقع بيعمل إيه | الأداة بتعمل إيه |
|---|---|---|
| **سيرفرات المشاهدة** | كل زرار بيشغّل `getServer(el, video)` أو `getServer2(el, video, serverId)` ويجيب iframe بـ AJAX | بتقرا الأرقام دي من الزرار، ومعاها `vo_postID` و`themeDir` من الصفحة، وتكلم `iframe.php` أو `iframe2.php` بنفسها |
| **حلقات المواسم التانية** | تبويب الموسم بيجيب الحلقات بـ AJAX | بتقرا `data-season` وتكلم `seasons.php?seriesID=…` |
| **صفحة كل موسم** | صفحة الحلقة فيها لينك لصفحة موسمها | بتتبعه علشان تجيب بوستر وقصة كل موسم |
| **المدة** | موجودة كـ `itemprop="duration"` بصيغة ISO 8601 | بتتحوّل لـ `HH:MM:SS` |
| **الدومينات** | لينكات لأكتر من دومين لـ 3seq | بتتوحّد على الدومين اللي بنسحب منه |

الـ endpoints دي مش بترد غير على طلب شبه طلبات الموقع نفسه، فكل طلب بيتبعت معاه `Referer` و`X-Requested-With: XMLHttpRequest`.

## الأداء والأرقام

أرقام حقيقية من سحب الكتالوج:

| المقياس | القيمة |
|---|---|
| صفحات اللستة | **55** |
| المسلسلات | **1,072** |
| المواسم | **2,007** |
| الحلقات | **98,567** |
| السيرفرات لكل حلقة | **1 في أغلب المسلسلات، ولحد 11 في الجديدة** |
| سرعة الخطوة ٢ (6 threads) | **~130 مسلسل في الدقيقة** (1,036 مسلسل في 8 دقايق) |
| سرعة الخطوة ٣ (6 threads) | **~320 حلقة في الدقيقة**، حوالي **12 طلب في الثانية** (3,026 حلقة في 9.4 دقيقة على تشغيلتين) |
| الأخطاء في التشغيل ده | **0** |

| الخطوة | عدد الطلبات | تقدير للكتالوج كله |
|---|---|---|
| ١. Sitemap | طلب لكل صفحة | **55** |
| ٢. المسلسلات والحلقات | صفحة المسلسل + 3 لكل موسم زيادة + صورة | **~5,700** |
| ٣. السيرفرات | صفحة المشاهدة + طلب لكل سيرفر: **2 لكل حلقة** غالبًا، ولحد 12 | **~200,000** |
| **السحب كامل** | | **~200,000 طلب HTTP** |

بـ 6 threads، السحب الكامل من الصفر بياخد حوالي 5 ساعات، والتشغيل اللي بعده بياخد دقايق لأنه بيجيب الجديد بس. زوّد `--workers` علشان تسرّع، أو قلّله علشان تخفف على الموقع.

**التحسينات:**
- **من غير متصفح:** طلبات HTTP مباشرة للـ AJAX بدل تشغيل Chromium، فكل طلب بياخد كام KB مش مئات الـ MB من الرام.
- **بالتوازي:** لحد 20 طلب في نفس الوقت.
- **مفيش threads فاضية:** الخطوة ٣ بتحط كل حلقات كل المواسم في thread pool واحد، فمفيش thread بيستنى آخر حلقة في الموسم. ده لوحده خلاها أسرع بحوالي 30% (من 245 لـ 320 حلقة في الدقيقة بنفس الـ 6 threads).
- **كل موسم مرة واحدة:** الموقع بيعرض نفس المسلسل في كذا صفحة (صفحة لكل موسم، مدبلج، مترجم، وأحيانًا بإملاءين)، وكل صفحة فيها كل مواسم المسلسل. المواسم بتتعرف بالـ `season_id`، فكل موسم بيتسحب مرة واحدة بس، في فولدر واحد لكل مسلسل.
- **مفيش طلبات ضايعة:**
  - حلقات الموسم الظاهر بتتقري من الصفحة اللي اتحملت أصلًا.
  - صورة الموسم لو هي نفس البوستر بتتاخد من غير تحميل تاني.
- **تحديث بالجديد بس:** نقطة الاستكمال وتخطّي الحلقات الجاهزة بيخلوا التشغيل التاني يجيب الجديد أو الناقص بس.
- **تحليل خفيف:** Regex على الـ HTML مباشرة من غير ما يبني DOM.
- **حفظ مضمون:**
  - التقدم بيتحفظ كل 10 حلقات وكل 5 مسلسلات.
  - الكتابة آمنة، فالشغل الطويل ما بيضيعش.
- **مستحمل للأخطاء:** إعادة محاولة تلقائية، وحلقة فاشلة ما بتوقفش الشغل.

**سهلة التشغيل:** `git clone` وبعدها `python main.py`، ومن غير أي تسطيب.

## الـ Automation

السحب كله بيشتغل من غير ولا ضغطة، فتقدر تربطه بمهام مجدولة أو سيرفرات أو أدوات تانية.

**حدّث بياناتك لوحدها كل يوم:** تشغيل كل ليلة يجيب الحلقات الجديدة والسيرفرات الناقصة بس.

</div>

*Windows (Task Scheduler):*
```powershell
schtasks /Create /TN "3seq nightly sync" /SC DAILY /ST 03:00 `
  /TR "python C:\path\to\ReelCrawl3seq\main.py full --workers 8"
```

*Linux / macOS (cron):*
```cron
0 3 * * *  cd /path/to/ReelCrawl3seq && python3 main.py full --workers 8 >> data/cron.log 2>&1
```

<div dir="rtl">

**اربطه بسكربتات تانية:** الأداة بترجع `0` لو كله نجح و`2` لو فيه حاجة فشلت.

**شغّله من أي حتة بالـ API:** ابدأ أو وقّف الشغل واقرا التقدم من أي لغة أو بوت أو أداة no-code (n8n، Zapier، Make…).

</div>

```bash
curl -X POST http://127.0.0.1:8765/api/start -H "Content-Type: application/json" -d '{"mode":"full"}'
curl http://127.0.0.1:8765/api/status
```

<div dir="rtl">

> ⚠️ اللوحة **ملهاش تسجيل دخول**. ما تفتحهاش على الإنترنت بـ `--host 0.0.0.0`. خليها على `127.0.0.1` وادخلها بـ SSH tunnel أو VPN أو reverse proxy بباسورد.

## صور

| اللوحة وهي شغالة | صفحة المسلسل |
|---|---|
| <img src="docs/screenshots/dashboard.png" alt="اللوحة" /> | <img src="docs/screenshots/series.png" alt="صفحة المسلسل" /> |
| <img src="docs/screenshots/library-light.png" alt="المكتبة فاتح" /> | <img src="docs/screenshots/series-light.png" alt="صفحة المسلسل فاتح" /> |

## البداية السريعة

**المطلوب:** Python **3.10 أو أحدث**، ومفيش أي حاجة تانية.

</div>

```bash
git clone https://github.com/Mostafa3mad/ReelCrawl3seq.git
cd ReelCrawl3seq
python main.py
```

<div dir="rtl">

اللوحة هتفتح على **http://127.0.0.1:8765**. اضغط **Run full pipeline** أو حط رابط مسلسل في **Single series**.

## الاستخدام

### لوحة التحكم

</div>

```bash
python main.py                  # يفتح اللوحة
python main.py --port 9000      # بورت تاني
python main.py --no-browser     # من غير ما يفتح المتصفح
python main.py --host 0.0.0.0   # من أي جهاز على شبكة البيت بس (مفيش تسجيل دخول)
```

<div dir="rtl">

### سطر الأوامر

</div>

```bash
python main.py sitemap                  # ١. لستة كل المسلسلات      → data/sitemap.json
python main.py episodes                 # ٢. المواسم والحلقات والصور → data/series_download/
python main.py servers                  # ٣. روابط السيرفرات         → جوه كل info.json
python main.py full                     # ١ ← ٢ ← ٣

python main.py series https://u.3seq.cam/video/series/<slug>/
python main.py retry "<اسم فولدر المسلسل>"
python main.py dedupe                   # دمج الفولدرات المتكررة في فولدر واحد لكل مسلسل
```

<div dir="rtl">

**شيل التكرار.** الموقع بيعرض نفس المسلسل في كذا صفحة (صفحة لكل موسم، مدبلج، مترجم، وأحيانًا بإملاءين)، وكل صفحة فيها كل المواسم. التشغيل الجديد بيحفظ كل موسم مرة واحدة أصلًا، وللداتا القديمة:

</div>

```bash
python remove_duplicates.py                        # يعرض اللي هيتغير ويسألك قبل ما يعمل حاجة
python remove_duplicates.py "E:\path\to\data"     # أي فولدر داتا (أو فولدر series_download)
python remove_duplicates.py --dry-run              # عرض بس
python remove_duplicates.py --yes --delete         # من غير سؤال، ويمسح النسخ الزيادة بدل ما ينقلها
```

<div dir="rtl">

بيعمل فولدر واحد لكل مسلسل باسمه، ويحتفظ بأكمل نسخة من كل موسم (والسيرفرات من النسخ التانية بتتدمج فيها، وأوضح بوستر)، والنسخ الزيادة بتتنقل لـ `data/_duplicates/` إلا لو استخدمت `--delete`.

</div>


<div dir="rtl">

| الاختيار | الافتراضي | معناه |
|---|---|---|
| `--workers N` | `6` | عدد الطلبات المتوازية (1–20) |
| `--limit N` | – | أول *N* بس |
| `--no-skip` | مقفول | يعيد الحاجات اللي خلصت |

## بتشتغل إزاي

١. **Sitemap:** بيقرا صفحات لستة المسلسلات ويحفظ رابط وعنوان وبوستر كل مسلسل في `data/sitemap.json`.
٢. **Episodes:** بيفتح صفحة كل مسلسل، يعرف مواسمه (والمواسم التانية بيجيبها من AJAX الموقع)، ويكتب `info.json` و`cover.jpg` لكل موسم.
٣. **Servers:** بيفتح صفحة مشاهدة كل حلقة، يقرا أزرار السيرفرات، يكلم الـ AJAX اللي ورا كل زرار علشان ياخد رابط الـ embed، ويحفظه مع المدة والوصف في `info.json`.

## شكل البيانات

</div>

```
data/
├── sitemap.json
├── state.json                  # نقطة الاستكمال
├── scraper.log                 # السجل الكامل
└── series_download/
    └── <اسم المسلسل>/
        └── <اسم المسلسل> <اسم الموسم>/
            ├── cover.jpg
            └── info.json
```

<div dir="rtl">

مثال كامل لـ `info.json` في [النسخة الإنجليزي](README.md#output-format). السيرفر اللي فشل بيتحفظ `"ERROR: …"` واللي من غير رابط `"N/A"`، علشان المشاكل تفضل باينة.

## تقسيم المشروع

</div>

```
main.py                 نقطة البداية: اللوحة أو أوامر الـ terminal
remove_duplicates.py    دمج فولدرات المسلسلات المتكررة (عرض، تأكيد، تنفيذ)

extractor/              محرّك الاستخراج
  config.py             الإعدادات: رابط الموقع، الـ timeout، الـ threads، المسارات
  http_client.py        تحميل الصفحات مع إعادة المحاولة
  parsers.py            HTML ← بيانات (مفيش نت هنا)
  site.py               بيكلم الموقع: دالة لكل سؤال
  storage.py            الملفات في data/
  pipeline.py           خطوات الاستخراج
  jobs.py               JobManager: التشغيل في الخلفية والتقدم والإيقاف

web/server.py           سيرفر اللوحة: API والملفات والصور
static/                 واجهة اللوحة (HTML/CSS/JS من غير build)
docs/screenshots/       صور الـ README
data/                   البيانات (مش بترفع على GitHub)
```

<div dir="rtl">

| لو عايز… | عدّل في |
|---|---|
| تتعامل مع تغيير في شكل الموقع | `extractor/parsers.py` |
| تغيّر طريقة أو مكان الحفظ | `extractor/storage.py` |
| تضيف خطوة جديدة | دالة `run_…` في `pipeline.py` وسطر في `MODES` في `jobs.py` |
| تضيف API | دالة وسطر في `ROUTES` في `web/server.py` |
| تعدّل صفحة في اللوحة | `static/js/pages/` |
| تغيّر الألوان والشكل | `static/css/app.css` |

تفاصيل الـ API والإعدادات وإزاي تضيف خطوة جديدة موجودة في [النسخة الإنجليزي](README.md#http-api).

## حل المشاكل

| المشكلة | الحل |
|---|---|
| الصفحة بتقول *"Server not running"* | انت فاتح `index.html` مباشرة. شغّل `python main.py` وافتح `http://127.0.0.1:8765` |
| `Address already in use` | فيه نسخة شغالة. اقفلها أو استخدم `--port 9000` |
| *"sitemap.json not found"* | شغّل الخطوة ١ قبل الخطوة ٢ |
| أخطاء `Failed to fetch` كتير | الموقع بيحدّ الطلبات. قلّل `--workers` وشغّل تاني، واللي خلص هيتخطّاه |
| نفس المسلسل موجود في كذا فولدر | داتا من نسخة قديمة. شغّل `python remove_duplicates.py` (أو **Merge duplicates** من الداشبورد): فولدر واحد لكل مسلسل، والنسخ الزيادة بتتنقل لـ `data/_duplicates/` |
| الشغل بيتخطّى كل حاجة | كله خلصان. استخدم **Reset checkpoint** أو `--no-skip` |
| حلقات مكتوب عليها *"No servers extracted yet"* | افتح المسلسل واضغط **Re-extract missing** أو **Retry** |

## الكلمات المفتاحية

`web scraping` · `web crawler` · `reverse engineering` · `AJAX reverse engineering` · `JavaScript deobfuscation` · `JS analysis` · `automation` · `data extraction` · `multithreading` · `regex parsing` · `REST API` · `JSON` · `dashboard` · `Python` · `vanilla JS` · `zero dependencies` · `no Selenium` · `Arabic content` · `RTL` · `CLI`

## اشتغل معايا

<div align="center">

### محتاج بيانات من موقع، أو شغلانة تتعمل automation؟

بعمل **scrapers وcrawlers وأدوات automation** زي دي بالظبط: سريعة ومستقرة ومتوثقة وسهل تستلمها.

</div>

**أقدر أعملك إيه**

| الخدمة | أمثلة |
|---|---|
| 🕷️ **Scrapers وCrawlers مخصوصة** | كتالوجات منتجات، إعلانات، أدلة، مكتبات ميديا، أسعار، تقييمات |
| 🔍 **Reverse engineering للمواقع** | أوصل للـ AJAX/API المستخبي ورا صفحات JavaScript وأكلمه مباشرة من غير متصفح |
| 🧩 **تحليل وفك كود JavaScript** | أفهم الكود المضغوط أو المتشفر وأعرف الموقع بيجيب بياناته منين |
| ⚙️ **Automation ومهام مجدولة** | تحديث يومي، مراقبة التغييرات، تنبيهات، تقارير |
| 📊 **Dashboards ولوحات تحكم** | لوحات متابعة وتحكم زي اللي في المشروع ده |
| 🔌 **APIs وربط** | أحوّل البيانات لـ REST API، أو أبعتها لقاعدة بيانات أو Google Sheets أو تليجرام أو ديسكورد |
| 🧹 **تنظيف وتصدير البيانات** | JSON وCSV وExcel وSQL، من غير تكرار ومتنظّمة |

**تتواصل معايا إزاي**

</div>

<p align="center">
  <a href="mailto:mostafa.3mad.salah@gmail.com"><img src="https://img.shields.io/badge/Email-mostafa.3mad.salah%40gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
  <a href="https://wa.me/201063291206"><img src="https://img.shields.io/badge/WhatsApp-%2B20%20106%20329%201206-25D366?style=for-the-badge&logo=whatsapp&logoColor=white" alt="WhatsApp" /></a>
  <br/>
  <a href="https://www.linkedin.com/in/mostafa--emad"><img src="https://img.shields.io/badge/LinkedIn-mostafa----emad-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="https://x.com/mostafa___emad"><img src="https://img.shields.io/badge/X-%40mostafa______emad-000000?style=for-the-badge&logo=x&logoColor=white" alt="X" /></a>
  <a href="https://www.tiktok.com/@mostafa__3mad"><img src="https://img.shields.io/badge/TikTok-%40mostafa____3mad-000000?style=for-the-badge&logo=tiktok&logoColor=white" alt="TikTok" /></a>
  <a href="https://github.com/Mostafa3mad"><img src="https://img.shields.io/badge/GitHub-Mostafa3mad-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
</p>

<div dir="rtl">

| | |
|---|---|
| 📧 **الإيميل** | [mostafa.3mad.salah@gmail.com](mailto:mostafa.3mad.salah@gmail.com) |
| 💬 **واتساب** | <span dir="ltr">[+20 106 329 1206](https://wa.me/201063291206)</span> |
| 💼 **LinkedIn** | [linkedin.com/in/mostafa--emad](https://www.linkedin.com/in/mostafa--emad) |
| 𝕏 **X (تويتر)** | [@mostafa___emad](https://x.com/mostafa___emad) |
| 🎵 **TikTok** | [@mostafa__3mad](https://www.tiktok.com/@mostafa__3mad) |
| 🐙 **GitHub** | [github.com/Mostafa3mad](https://github.com/Mostafa3mad) |

## إخلاء مسؤولية

المشروع ده **لأغراض تعليمية وبحثية شخصية بس**.

- الأداة **ما بترفعش ولا بتخزّن ولا بتوزّع** أي فيديو. هي بتجمع بيانات وروابط ظاهرة في الصفحات للعامة.
- أسماء المسلسلات والبوسترات والقصص والمحتوى ملك أصحابها.
- انت مسؤول عن استخدامك للأداة وللبيانات. احترم شروط الموقع و`robots.txt`، وخلّي عدد الطلبات معقول، والتزم بقوانين حقوق النشر في بلدك.
- المطوّر ملوش علاقة بموقع 3seq ولا بأي سيرفر من السيرفرات اللي ليها روابط.

---

<div align="center">

تطوير **مصطفى عماد** · لو المشروع فادك، اديله ⭐ على GitHub

</div>

</div>
