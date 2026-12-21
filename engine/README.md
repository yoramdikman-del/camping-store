# מנוע סרטוני ספק – גרסה 1 (21.12.2026)

בונה ריל 9:16 מסרטון ספק לפי ערכת מותג, מפת קטעים ותסריט מאושר.

## שימוש
1. pip install numpy pillow  (ו-ffmpeg מותקן)
2. ב-brand/camping/kit.py לשנות את FONTS לנתיב התיקייה brand/fonts/
3. ב-spec לעדכן src (סרטון הספק), kit_dir, workdir, out
4. python3 build_video_reel.py specs/spec_X.json
5. בקרת איכות: python3 qa_ends.py <workdir> qa.jpg  (פריים ראשון ואחרון של כל קטע)

## שדות ב-spec
- layout: full (פריסה א, ברירת מחדל) | square / frame (פריסה ב: סרטון ברוחב מלא במרכז)
- segments: t=[מ,עד] בשניות, cx=מרכז החיתוך, zoom (להסתרת כתוביות ספק בתחתית), speed,
  hook=[שורה1,שורה2], hook_hold, cap=כתובית, cap_hold
- keyword: מילת הקוד לכרטיס הסיום
- cta_mode: site (לטיקטוק – "הכתובת להקלדה") + site
- music_style/prog/bpm/transpose/seed: מוזיקה מקורית שנוצרת בקוד (בלי זכויות יוצרים)

## ערכת מותג – קמפינג
ירוק לילה (14,31,26), כתום מדורה (255,138,31), Rubik Black לכותרות, Heebo Bold לכתוביות.
סיום קבוע: "אהבתם? תעקבו אחרינו לעוד תוכן מעניין".
