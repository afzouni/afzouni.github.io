---
title: از قدم‌های تصادفی تا منحنی زنگوله‌ای
description: مدل ریاضی انیمیشن گالتون، ارتباط توزیع دوجمله‌ای با نرمال و پیاده‌سازی سبک آن در سایت.
---

این نوشته مدل ریاضی پس‌زمینهٔ متحرک سایت و ارتباط آن با تختهٔ گالتون را توضیح می‌دهد. ابتدا از توزیع دوجمله‌ای به تقریب نرمال می‌رسیم، سپس نشان می‌دهیم همین ایده چگونه به حرکت و تجمع کاراکترها تبدیل شده است.

## ۱. چرا تعداد حرکت‌های راست دوجمله‌ای است؟

فرض کنیم یک ذره در هر مرحله، مستقل از مرحله‌های قبلی، یکی از دو جهت چپ یا راست را انتخاب کند. احتمال هر جهت برابر با یک‌دوم است.

برای مرحلهٔ <span dir="ltr">i</span> متغیر <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>B</mi><mi>i</mi></msub></mrow></math> را تعریف می‌کنیم:

- اگر حرکت به راست باشد، <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>B</mi><mi>i</mi></msub><mo>&#x0003D;</mo><mn>1</mn></mrow></math>.
- اگر حرکت به چپ باشد، <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>B</mi><mi>i</mi></msub><mo>&#x0003D;</mo><mn>0</mn></mrow></math>.

هر <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><msub><mi>B</mi><mi>i</mi></msub></mrow></math> یک متغیر برنولی با پارامتر <span dir="ltr">۱/۲</span> است. تعداد حرکت‌های راست پس از <span dir="ltr">n</span> مرحله برابر است با:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>R</mi><mo>&#x0003D;</mo><msubsup><mo>&#x02211;</mo><mrow><mi>i</mi><mo>&#x0003D;</mo><mn>1</mn></mrow><mrow><mi>n</mi></mrow></msubsup><msub><mi>B</mi><mi>i</mi></msub></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>R</mi><mi>&#x0007E;</mi><mo>Binomial</mo><mo stretchy="false">&#x00028;</mo><mi>n</mi><mo>&#x0002C;</mo><mstyle displaystyle="false" scriptlevel="0"><mfrac><mrow><mn>1</mn></mrow><mrow><mn>2</mn></mrow></mfrac></mstyle><mo stretchy="false">&#x00029;</mo></mrow></math></div>

برای اینکه دقیقاً k حرکت راست داشته باشیم، باید k مرحله از n مرحله را برای حرکت راست انتخاب کنیم. تعداد این انتخاب‌ها <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>C</mi><mo stretchy="false">&#x00028;</mo><mi>n</mi><mo>&#x0002C;</mo><mi>k</mi><mo stretchy="false">&#x00029;</mo></mrow></math> است. احتمال هر دنبالهٔ مشخص نیز <math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo stretchy="false">&#x00028;</mo><mstyle displaystyle="false" scriptlevel="0"><mfrac><mn>1</mn><mn>2</mn></mfrac></mstyle><msup><mo stretchy="false">&#x00029;</mo><mi>n</mi></msup></mrow></math> است؛ بنابراین:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>P</mi><mo stretchy="false">&#x00028;</mo><mi>R</mi><mo>&#x0003D;</mo><mi>k</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mo minsize="2.047em" maxsize="2.047em">&#x00028;</mo><mfrac linethickness="0"><mrow><mi>n</mi></mrow><mrow><mi>k</mi></mrow></mfrac><mo minsize="2.047em" maxsize="2.047em">&#x00029;</mo><msup><mrow><mo stretchy="true" fence="true" form="prefix">&#x00028;</mo><mstyle displaystyle="false" scriptlevel="0"><mfrac><mrow><mn>1</mn></mrow><mrow><mn>2</mn></mrow></mfrac></mstyle><mo stretchy="true" fence="true" form="postfix">&#x00029;</mo></mrow><mi>n</mi></msup></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo minsize="2.047em" maxsize="2.047em">&#x00028;</mo><mfrac linethickness="0"><mrow><mi>n</mi></mrow><mrow><mi>k</mi></mrow></mfrac><mo minsize="2.047em" maxsize="2.047em">&#x00029;</mo><mo>&#x0003D;</mo><mfrac><mrow><mi>n</mi><mo>&#x00021;</mo></mrow><mrow><mi>k</mi><mo>&#x00021;</mo><mo stretchy="false">&#x00028;</mo><mi>n</mi><mo>&#x02212;</mo><mi>k</mi><mo stretchy="false">&#x00029;</mo><mo>&#x00021;</mo></mrow></mfrac></mrow></math></div>

نزدیک مرکز، ترتیب‌های بیشتری به یک نتیجه می‌رسند. مثلاً در ۱۲ مرحله، رسیدن به ۶ حرکت راست و ۶ حرکت چپ، ۹۲۴ ترتیب ممکن دارد؛ اما ۱۲ حرکت راست فقط یک ترتیب دارد. پس مرکز بسیار محتمل‌تر از کناره‌هاست.

## ۲. چرا دوجمله‌ای به نرمال نزدیک می‌شود؟

قضیهٔ حد مرکزی می‌گوید مجموع تعداد زیادی متغیر تصادفی مستقل با توزیع یکسان و واریانس محدود، پس از مرکزکردن و مقیاس‌کردن، در توزیع به نرمال استاندارد نزدیک می‌شود. متغیرهای برنولی این شرط‌ها را دارند.

برای R با توزیع دوجمله‌ای و احتمال راست‌رفتن p داریم:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>E</mo><mo stretchy="false">[</mo><mi>R</mi><mo stretchy="false">]</mo><mo>&#x0003D;</mo><mi>n</mi><mi>p</mi></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>Var</mo><mo stretchy="false">&#x00028;</mo><mi>R</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>n</mi><mi>p</mi><mo stretchy="false">&#x00028;</mo><mn>1</mn><mo>&#x02212;</mo><mi>p</mi><mo stretchy="false">&#x00029;</mo></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Z</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>R</mi><mo>&#x02212;</mo><mi>n</mi><mi>p</mi></mrow><mrow><msqrt><mrow><mi>n</mi><mi>p</mi><mo stretchy="false">&#x00028;</mo><mn>1</mn><mo>&#x02212;</mo><mi>p</mi><mo stretchy="false">&#x00029;</mo></mrow></msqrt></mrow></mfrac></mrow></math></div>

وقتی n بزرگ می‌شود و p ثابت و بین صفر و یک است، توزیع Z به نرمال استاندارد N(0,1) میل می‌کند. در حالت متقارن p = ۱/۲:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>E</mo><mo stretchy="false">[</mo><mi>R</mi><mo stretchy="false">]</mo><mo>&#x0003D;</mo><mfrac><mrow><mi>n</mi></mrow><mrow><mn>2</mn></mrow></mfrac></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>Var</mo><mo stretchy="false">&#x00028;</mo><mi>R</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mfrac><mrow><mi>n</mi></mrow><mrow><mn>4</mn></mrow></mfrac></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>Z</mi><mo>&#x0003D;</mo><mfrac><mrow><mi>R</mi><mo>&#x02212;</mo><mfrac><mi>n</mi><mn>2</mn></mfrac></mrow><mrow><mfrac><mrow><msqrt><mi>n</mi></msqrt></mrow><mrow><mn>2</mn></mrow></mfrac></mrow></mfrac></mrow></math></div>

در نتیجه، برای تعداد مرحلهٔ کافی می‌توان نوشت:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>R</mi><mo>&#x02248;</mo><mo>Normal</mo><mrow><mo stretchy="true" fence="true" form="prefix">&#x00028;</mo><mfrac><mi>n</mi><mn>2</mn></mfrac><mo>&#x0002C;</mo><mfrac><mi>n</mi><mn>4</mn></mfrac><mo stretchy="true" fence="true" form="postfix">&#x00029;</mo></mrow></mrow></math></div>

پارامتر دوم این نمادگذاری واریانس است. چگالی نرمال به‌صورت زیر است:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>f</mi><mo stretchy="false">&#x00028;</mo><mi>x</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mfrac><mrow><mn>1</mn></mrow><mrow><mi>&#x003C3;</mi><msqrt><mrow><mn>2</mn><mi>&#x003C0;</mi></mrow></msqrt></mrow></mfrac><mi>exp</mi><mrow><mo stretchy="true" fence="true" form="prefix">&#x00028;</mo><mo>&#x02212;</mo><mfrac><mrow><mo stretchy="false">&#x00028;</mo><mi>x</mi><mo>&#x02212;</mo><mi>&#x003BC;</mi><msup><mo stretchy="false">&#x00029;</mo><mn>2</mn></msup></mrow><mrow><mn>2</mn><msup><mi>&#x003C3;</mi><mn>2</mn></msup></mrow></mfrac><mo stretchy="true" fence="true" form="postfix">&#x00029;</mo></mrow></mrow></math></div>

عامل نمایی باعث می‌شود بیشترین تراکم نزدیک میانگین باشد و با فاصله‌گرفتن از آن، تراکم به‌طور نرم کاهش یابد؛ همان فرم زنگوله‌ای.

این تبدیل دقیق و ناگهانی نیست: دوجمله‌ای برای هر n محدود، همچنان گسسته است؛ نرمال یک تقریب پیوسته است. برای تقریب احتمال یک ستون، معمولاً تصحیح پیوستگی به کار می‌رود: احتمال R = k را با مساحت نرمال بین k−۱/۲ و k+۱/۲ تقریب می‌زنیم.

### بیشترشدن تعداد ذرات با بیشترشدن تعداد مراحل فرق دارد

دو نتیجهٔ متفاوت داریم:

- با بیشترشدن تعداد مراحل n، توزیع استانداردشدهٔ موقعیت نهایی به نرمال نزدیک‌تر می‌شود؛ این نتیجهٔ قضیهٔ حد مرکزی است.
- با بیشترشدن تعداد ذرات، فراوانی مشاهده‌شده در هر ستون به احتمال نظری آن ستون نزدیک‌تر می‌شود؛ این نتیجهٔ قانون اعداد بزرگ است.

اگر n را روی ۱۲ ثابت نگه داریم، افزایش تعداد ذرات شکل دوجمله‌ای ۱۲مرحله‌ای را واضح‌تر می‌کند؛ آن را دقیقاً نرمال نمی‌کند. در انیمیشن نیز باید انتظار یک زنگولهٔ تقریبی و متغیر را داشت، نه یک نمودار آماری صاف و دقیق.

## ۳. تبدیل این مدل به موقعیت افقی

هر حرکت راست را +s و هر حرکت چپ را −s می‌گیریم. اگر R بار به راست برویم، تعداد حرکت‌های چپ n−R است. پس جابه‌جایی نهایی برابر است با:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>X</mi><mo>&#x0003D;</mo><msub><mi>X</mi><mn>0</mn></msub><mo>&#x0002B;</mo><mi>s</mi><mo stretchy="false">[</mo><mi>R</mi><mo>&#x02212;</mo><mo stretchy="false">&#x00028;</mo><mi>n</mi><mo>&#x02212;</mo><mi>R</mi><mo stretchy="false">&#x00029;</mo><mo stretchy="false">]</mo></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>X</mi><mo>&#x0003D;</mo><msub><mi>X</mi><mn>0</mn></msub><mo>&#x0002B;</mo><mi>s</mi><mo stretchy="false">&#x00028;</mo><mn>2</mn><mi>R</mi><mo>&#x02212;</mo><mi>n</mi><mo stretchy="false">&#x00029;</mo></mrow></math></div>

X₀ موقعیت شروع و s طول گام افقی است. اگر موقعیت شروع ثابت باشد:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>E</mo><mo stretchy="false">[</mo><mi>X</mi><mo stretchy="false">]</mo><mo>&#x0003D;</mo><msub><mi>X</mi><mn>0</mn></msub></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>Var</mo><mo stretchy="false">&#x00028;</mo><mi>X</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>n</mi><msup><mi>s</mi><mn>2</mn></msup></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>SD</mo><mo stretchy="false">&#x00028;</mo><mi>X</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>s</mi><msqrt><mi>n</mi></msqrt></mrow></math></div>

در نسخهٔ فعلی n = ۱۲ است. محل شروع در محدوده‌ای باریک به عرض ۱۲ پیکسل پیرامون مرکز صفحه انتخاب می‌شود؛ بنابراین خود X₀ نیز کمی تصادفی است. اگر این پراکندگی یکنواخت و مستقل باشد، واریانس آن ۱۲ پیکسل مربع است و به ns² اضافه می‌شود. نقش آن جلوگیری از هم‌مسیرشدن کامل کاراکترهاست.

طول گام با عرض صفحه تنظیم می‌شود:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>s</mi><mo>&#x0003D;</mo><mo>min</mo><mo stretchy="false">&#x00028;</mo><mn>0.065</mn><mi>&#x000D7;</mi><mo>viewportWidth</mo><mo>&#x0002C;</mo><mn>52</mn><mo>px</mo><mo stretchy="false">&#x00029;</mo></mrow></math></div>

عرض معمول پراکندگی نهایی، بدون پراکندگی کوچک ورودی، حدود s√۱۲ است. اندازهٔ فونت و نوع کاراکتر در تصمیم‌های چپ و راست نقشی ندارند.

## ۴. مدل حرکت و تجمع در انیمیشن

### حرکت نرم بین تصمیم‌ها

تصمیم‌های تصادفی ابتدا مسیر ۱۲مرحله‌ای هر کاراکتر را می‌سازند. برای جلوگیری از پرش، کاراکتر بین دو موقعیت پیاپی نرم حرکت می‌کند. اگر u پیشرفت بین دو مرحله باشد، از تابع زیر استفاده می‌کنیم:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>smoothstep</mo><mo stretchy="false">&#x00028;</mo><mi>u</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mn>3</mn><msup><mi>u</mi><mn>2</mn></msup><mo>&#x02212;</mo><mn>2</mn><msup><mi>u</mi><mn>3</mn></msup></mrow></math><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mi>x</mi><mo stretchy="false">&#x00028;</mo><mi>u</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><msub><mi>x</mi><mrow><mrow><mi mathvariant="normal">s</mi><mi mathvariant="normal">t</mi><mi mathvariant="normal">a</mi><mi mathvariant="normal">r</mi><mi mathvariant="normal">t</mi></mrow></mrow></msub><mo>&#x0002B;</mo><mo stretchy="false">&#x00028;</mo><msub><mi>x</mi><mrow><mrow><mi mathvariant="normal">e</mi><mi mathvariant="normal">n</mi><mi mathvariant="normal">d</mi></mrow></mrow></msub><mo>&#x02212;</mo><msub><mi>x</mi><mrow><mrow><mi mathvariant="normal">s</mi><mi mathvariant="normal">t</mi><mi mathvariant="normal">a</mi><mi mathvariant="normal">r</mi><mi mathvariant="normal">t</mi></mrow></mrow></msub><mo stretchy="false">&#x00029;</mo><mo>smoothstep</mo><mo stretchy="false">&#x00028;</mo><mi>u</mi><mo stretchy="false">&#x00029;</mo></mrow></math></div>

شیب این تابع در ابتدا و انتهای بازه صفر است. در نتیجه تغییر جهت‌ها نرم دیده می‌شوند. این نرم‌سازی احتمال انتخاب چپ و راست را تغییر نمی‌دهد.

چرخش نیز صرفاً بصری است:

<div class="math-formula" dir="ltr"><math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mo>angle</mo><mo stretchy="false">&#x00028;</mo><mi>t</mi><mo stretchy="false">&#x00029;</mo><mo>&#x0003D;</mo><mi>sin</mi><mo stretchy="false">&#x00028;</mo><mn>4</mn><mi>&#x003C0;</mi><mi>t</mi><mo stretchy="false">&#x00029;</mo><mi>&#x000D7;</mi><mfrac><mrow><mi>&#x003C0;</mi></mrow><mrow><mn>18</mn></mrow></mfrac></mrow></math></div>

t پیشرفت کل مسیر بین صفر و یک است و π/۱۸ رادیان برابر ۱۰ درجه است. کاراکتر تا حدود ۱۰ درجه به هر سمت متمایل می‌شود و هنگام فرود دوباره زاویهٔ صفر دارد. اندازهٔ آن در طول مسیر ثابت می‌ماند.

### فرود و تشکیل زنگوله

موقعیت نهایی مسیر به یکی از ستون‌های نامرئی با فاصلهٔ ۲۶ پیکسل نسبت به مرکز صفحه نگاشت می‌شود. کاراکتر جدید بالای بالاترین خانهٔ اشغال‌شدهٔ همان ستون می‌نشیند. مقصد عمودی از ارتفاع همان ستون محاسبه می‌شود تا کاراکتر ابتدا به کف نرود و سپس به بالای کاراکتر قبلی نپرد.

در ۱۵٪ پایانی مسیر، موقعیت افقی نیز آرام به مرکز خانهٔ مقصد نزدیک می‌شود. این کار چیدمان تجمع را مرتب و فاصلهٔ کاراکترهای نشسته را قابل کنترل می‌کند.

چون مسیرهای نزدیک مرکز محتمل‌ترند، ستون‌های مرکزی معمولاً کاراکترهای بیشتری دریافت می‌کنند. این تفاوت فراوانی فرودها منشأ فرم زنگوله‌ای است؛ منحنی نرمال آماده‌ای به‌عنوان پس‌زمینه رسم نمی‌شود.

### ماندگاری، محوشدن و محدودیت‌ها

کاراکترهای نشسته حدود ۱۴۰ ثانیه با شفافیت پایین باقی می‌مانند، سپس طی ۱۰۰ تا ۱۳۰ ثانیه محو می‌شوند. ورودهای جدید در کنار خروج تدریجی قدیمی‌ها، یک تجمع زنده می‌سازد.

محدودیت‌های فعلی عبارت‌اند از:

| ویژگی | دسکتاپ | موبایل |
| --- | --- | --- |
| کاراکترهای در حرکت | حداکثر ۲۲ | حداکثر ۱۰ |
| کاراکترهای تجمع‌یافته | حداکثر ۷۲ | حداکثر ۳۲ |
| ارتفاع تجمع | حداکثر ۶ ردیف | حداکثر ۴ ردیف |
| اندازهٔ ثابت هر کاراکتر | ۱۶ تا ۲۲ پیکسل | ۱۴ تا ۱۸ پیکسل |

این محدودیت‌ها به‌همراه محوشدن، گردکردن موقعیت فرود و تعداد کم نمونه‌ها، توزیع دیده‌شده را از دوجمله‌ای نظری منحرف می‌کنند. به‌ویژه ستون پُر، ورود جدید را نمی‌پذیرد. بنابراین تضمین نمی‌کنیم در هر لحظه یک زنگولهٔ کامل دیده شود؛ مدل، الهام آماری این فرم را دارد و برای یک پس‌زمینهٔ کم‌تراکم تنظیم شده است.

## ۵. پیاده‌سازی در سایت

منطق در `assets/ambient.js` و تنظیمات آن در ابتدای همان فایل قرار دارد. قالب مشترک در `scripts/build.py` یک Canvas را به همهٔ صفحه‌ها اضافه می‌کند. سبک آن در `assets/style.css` تعریف شده است.

همهٔ کاراکترها روی یک Canvas دوبعدی رسم می‌شوند؛ برای هر کاراکتر عنصر DOM جدا نداریم و کتابخانه یا فونت تازه‌ای اضافه نشده است. پس‌زمینه مشکی می‌ماند و کاراکترها از رنگ اصلی نوشته‌ها با شفافیت پایین استفاده می‌کنند. پشت محدودهٔ محتوا نیز محوتر رسم می‌شوند.

### زمان و مصرف منابع

رندر حداکثر ۲۴ فریم در ثانیه است، اما موقعیت از زمان سپری‌شده محاسبه می‌شود؛ بنابراین سرعت حرکت به تعداد فریم‌های دستگاه وابسته نیست. زمان پایهٔ عبور ۴۸ تقسیم بر ۱٫۳ ثانیه است و برای تنوع هر کاراکتر ضریبی بین ۰٫۸۵ و ۱٫۱۵ می‌گیرد. تقسیم زمان بر ۱٫۳ یعنی سرعت نسبت به زمان پایه ۳۰٪ بیشتر است.

نسبت پیکسل Canvas حداکثر ۱٫۵ است. با پنهان‌شدن تب یا خارج‌شدن Canvas از دید، حلقه متوقف می‌شود و هنگام بازگشت، زمان قبلی باعث جهش نمی‌شود. با فعال‌بودن `prefers-reduced-motion`، انیمیشن غیرفعال است. Canvas کلیک و فوکوس نمی‌گیرد و برای فناوری‌های کمکی پنهان است.

### ادامهٔ انیمیشن بین صفحه‌ها

سایت از صفحه‌های مستقل ساخته شده است. هنگام ترک صفحه، وضعیت مسیرها، سن کاراکترها، تجمع و زمان‌بندی در `sessionStorage` همان تب ذخیره می‌شود. صفحهٔ بعد آن را بازیابی می‌کند تا تجمع پاک نشود و حرکت از وضعیت قبلی ادامه پیدا کند.

این ماندگاری مخصوص همان تب و همان مبدأ سایت است. اگر مرورگر ذخیره‌سازی را محدود کند یا دادهٔ نشست پاک شود، انیمیشن از ابتدا آغاز می‌شود. زمان سپری‌شده هنگام تعویض صفحه شبیه‌سازی نمی‌شود؛ وضعیت قبلی ادامه می‌یابد.

هنگام حذف Canvas، حلقه، observerها و listenerهای مربوط پاک‌سازی می‌شوند. رفتار بازگشت از حافظهٔ تاریخچهٔ مرورگر نیز در چرخهٔ صفحه در نظر گرفته شده است.
