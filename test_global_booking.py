from urllib.parse import parse_qs, urlsplit

from client_demos.global_booking import build_whatsapp_link, normalize_international_phone
import global_booking as deploy_booking


def test_normalize_international_phone_accepts_ghana_and_international_numbers():
    assert normalize_international_phone("055 404 4168") == "233554044168"
    assert normalize_international_phone("+44 20 7946 0958") == "442079460958"
    assert normalize_international_phone("123") == ""


def test_build_whatsapp_link_encodes_full_message_and_validates_number():
    message = "Hi there & thanks/see you at 10:30"
    link = build_whatsapp_link("055 404 4168", message)

    parsed = urlsplit(link)
    assert parsed.netloc == "wa.me"
    assert parsed.path == "/233554044168"
    assert parse_qs(parsed.query)["text"] == [message]
    assert build_whatsapp_link("123", message) == ""
    packaged_link = deploy_booking.build_whatsapp_link("055 404 4168", message)
    assert parse_qs(urlsplit(packaged_link).query)["text"] == [message]
