from client_demos.multilingual_fallback import multilingual_fallback


SERVICES = "- Prescription Refill & OTC Medicine — From GHS 20\n- Same-Day Kumasi Rider Delivery — GHS 25"


def _reply(message):
    return multilingual_fallback("Kumasi Care", SERVICES, [{"content": message}], [])


def test_english_send_does_not_trigger_twi_fallback():
    reply = _reply("Can you send me the price?")
    assert reply.startswith("Thank you for reaching out")
    assert not reply.startswith("Akwaaba!")


def test_arabic_detection_handles_arabic_letters_outside_old_sample():
    assert _reply("كيف السعر؟").startswith("مرحباً بك!")


def test_supported_ghanaian_and_international_language_markers():
    assert _reply("Wòezɔ").startswith("Wòezɔ!")
    assert _reply("bonjour").startswith("Bonjour !")
    assert _reply("wetin you get?").startswith("We dey for you!")
