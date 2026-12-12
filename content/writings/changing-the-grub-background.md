---
title: عوض کردن پس‌زمینه‌ی گراب/GRUB لینوکس
source: ویرگول
date: '2023-08-23'
topics:
- technology
kind: local
status: published
order: 40
originalUrl: https://virgool.ir/@afzouni/%D8%B9%D9%88%D8%B6-%DA%A9%D8%B1%D8%AF%D9%86-%D9%BE%D8%B3-%D8%B2%D9%85%DB%8C%D9%86%D9%87-%DB%8C-%DA%AF%D8%B1%D8%A7%D8%A8grub-%D9%84%DB%8C%D9%86%D9%88%DA%A9%D8%B3-qbaitonswmeq
linkLabel: نسخهٔ اصلی در ویرگول
aliases:
- qbaitonswmeq
description: آموزش تغییر تصویر پس‌زمینهٔ GRUB در لینوکس؛ انتخاب عکس مناسب، تنظیم مسیر
  تصویر و به‌روزرسانی پیکربندی بوت‌لودر.
---

این مقاله در مورد آموزش تعویض عکس GRUB لینوکس است. همون صفحه‌ی اولی که برای انتخاب سیستم‌عامل و بوت هست :)

پیشنهاد می‌کنم اگر تمایل به تغییر داشتید، حتما یکبار تا آخر مطالعه کنید.

---

### قدم اول

یک تصویر دلخواه ترجیحا با فرمت PNG انتخاب کنید. توصیه می‌کنم **نسبت** سایز تصویر با تصویر مانیتور یکی باشد. مثلا من یک تصویر با نسبت 16:9 و با لوگوی ویرگول ساختم.

![تصویر PNG با نسبت 16:9](/files/changing-the-grub-background-b2140ef083.png)

*تصویر PNG با نسبت 16:9*

### قدم دوم

تصویر را در یک مسیر دلخواه قرار دهید. مثلا من در همان دایرکتوری boot/ گذاشتم که دسترسی root هم نیاز دارد.

```
/boot/grub-background-virgool.png
```

همچنین توصیه می‌کنم اسم و مسیر فایل شامل فاصله (اسپیس) و کاراکترهایی مثل پرانتز نباشد.

### قدم آخر

از اینجا نیاز به دسترسی root داریم. فایل زیر را با هر ادیتور دلخواه باز کنید (ممکن است اسم فایل grub.cfg باشد):

```
sudo vim /etc/default/grub
```

مقدار زیر را در آن اضافه کنید:

```
GRUB_BACKGROUND=/boot/grub-background-virgool.png
```

دستور زیر را اجرا کنید:

```
sudo update-grub
```

خروجی به شیوه زیر خواهد بود:

```
Sourcing file `/etc/default/grub'
Generating grub configuration file ...
Found background: /boot/grub-background-virgool.png
Found background image: /boot/grub-background-virgool.png
Found linux image: /boot/vmlinuz-5.15.0-78-generic
Found initrd image: /boot/initrd.img-5.15.0-78-generic
Found linux image: /boot/vmlinuz-5.15.0-73-generic
Found initrd image: /boot/initrd.img-5.15.0-73-generic
done
```

#### تمام! و لطفا سیستم را ریستارت کنید.

### چند نکته

- حتما از کانفیگ‌ و فایل‌های grub و boot بک‌آپ تهیه کنید.
- اگر کمی با فتوشاپ کار کرده باشید، وب‌سایت [photopea.com](https://www.photopea.com/) خیلی کمک کننده است.
- بسته به سیستم‌عامل شما، احتمالا دایرکتوری etc/default/grub.d/ را داشته باشید و توصیه می‌کنم آنجا یک فایل ساخته و GRUB_BACKGROUND را در آن قرار دهید.
- این مقاله مسئولیتی در مقابل ترکیدگی سیستم شما ندارد :)
