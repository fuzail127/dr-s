"""The three faces of the same engine. The Dr S app (phone + inbox) is the product as built; the
patient portal and the EHR workspace are illustrative mock-ups of how it would look once integrated
into a hospital's patient portal and EHR (SMART on FHIR). Same pipeline, same rules, same state."""

APP = {"name": "app", "frame": "phone.html", "pbase": "/patient", "back_path": "", "ibase": "/inbox"}
PORTAL = {"name": "portal", "frame": "portal_frame.html", "pbase": "/portal", "back_path": "/medications",
          "ibase": "/ehr"}
EHR = {"name": "ehr", "ibase": "/ehr"}

# Shown on every integration screen: a mock-up, not a real EHR or portal product.
MOCKUP_NOTE = ("Illustrative integration mock-up: how Dr S would appear inside a hospital EHR and patient "
               "portal (SMART on FHIR). Not a real EHR or portal product; synthetic patients only.")

# Portal chrome text (menus and headings, not clinical content), English and Arabic.
PORTAL["text"] = {
    "org": {"en": "Demo Hospital", "ar": "مستشفى تجريبي"},
    "portal": {"en": "Patient Portal", "ar": "بوابة المريض"},
    "home": {"en": "Home", "ar": "الرئيسية"},
    "messages": {"en": "Messages", "ar": "الرسائل"},
    "medications": {"en": "Medications", "ar": "الأدوية"},
    "results": {"en": "Test results", "ar": "نتائج الفحوصات"},
    "appointments": {"en": "Appointments", "ar": "المواعيد"},
    "welcome": {"en": "Welcome", "ar": "أهلاً"},
    "new_messages": {"en": "messages from your care team", "ar": "رسائل من فريق الرعاية"},
    "appt_requested": {"en": "Your doctor has asked to see you", "ar": "طلب طبيبك رؤيتك"},
    "team_will_call": {"en": "Our team will contact you to arrange it", "ar": "سيتواصل معك فريقنا لترتيبه"},
    "med_help": {"en": "Need a refill, or having a problem with a medicine?", "ar": "تحتاج إعادة صرف أو عندك مشكلة مع دواء؟"},
    "pick_med": {"en": "Choose the medicine below", "ar": "اختر الدواء من القائمة"},
    "dose": {"en": "Dose", "ar": "الجرعة"},
    "last_filled": {"en": "Last filled", "ar": "آخر صرف"},
    "latest": {"en": "Latest result", "ar": "آخر نتيجة"},
    "date": {"en": "Date", "ar": "التاريخ"},
    "none": {"en": "Nothing here yet", "ar": "لا يوجد شيء بعد"},
    "from_team": {"en": "From your care team", "ar": "من فريق الرعاية"},
    "powered": {"en": "Medication requests are handled by the Dr S assistant and reviewed by your doctor",
                "ar": "يتولى مساعد Dr S طلبات الأدوية ويراجعها طبيبك"},
    "within_days": {"en": "Requested", "ar": "مطلوب"},
}
