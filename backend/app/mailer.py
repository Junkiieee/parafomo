"""E-posta gönderimi. SMTP ayarlıysa gönderir; değilse linki loglar (geliştirme).

SMTP hesabı gelene kadar şifre sıfırlama linki sunucu loguna düşer — akış test
edilebilir, canlıda kullanıcı SMTP verince otomatik e-postaya döner.
"""
from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage

from . import eposta
from .config import get_settings

logger = logging.getLogger("parafomo.mailer")
_settings = get_settings()


def send_email(to: str, subject: str, body: str, html_body: str | None = None) -> bool:
    """E-postayı gönderir (düz metin + istenirse HTML). SMTP kapalıysa loglar ve False döner."""
    if not _settings.smtp_enabled:
        logger.warning(
            "SMTP kapalı — e-posta gönderilemedi. Alıcı=%s Konu=%s\n%s",
            to, subject, body,
        )
        return False

    msg = EmailMessage()
    msg["From"] = _settings.smtp_from
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    if html_body:
        msg.add_alternative(html_body, subtype="html")

    try:
        with smtplib.SMTP(_settings.smtp_host, _settings.smtp_port, timeout=20) as server:
            if _settings.smtp_starttls:
                server.starttls()
            if _settings.smtp_user:
                server.login(_settings.smtp_user, _settings.smtp_password)
            server.send_message(msg)
        return True
    except (smtplib.SMTPException, OSError):
        logger.exception("SMTP gönderimi başarısız (alıcı=%s)", to)
        return False


def send_password_reset(to: str, reset_url: str) -> bool:
    subject = "Parafomo şifreni sıfırla"
    body = (
        "Merhaba,\n\n"
        "Parafomo portföy hesabın için şifre sıfırlama talebi aldık. "
        "Aşağıdaki bağlantıya tıklayarak yeni şifreni belirleyebilirsin:\n\n"
        f"{reset_url}\n\n"
        "Bağlantı 1 saat geçerlidir. Bu talebi sen yapmadıysan bu e-postayı "
        "yok sayabilirsin; hesabın güvende.\n\n"
        "Parafomo"
    )
    h = eposta.kalip(
        "<p style='margin:0'>Portföy hesabın için şifre sıfırlama talebi aldık.</p>"
        + eposta.dugme(reset_url, "Yeni şifremi belirle")
        + "<p style='margin:0'>Bağlantı 1 saat geçerli. Talebi sen yapmadıysan bir şey yapmana gerek yok, hesabın güvende.</p>",
        "Parafomo, parafomo.com", "Bağlantı 1 saat geçerli.")
    return send_email(to, subject, body, h)


# Onay e-postalarında ÇIKIŞ BAĞLANTISI YOK (2026-11-18): onaylanmadan kayıt yok; Outlook Safe Links gibi her
# bağlantıyı açan tarayıcılar onay + çıkışı birlikte açıp yeni kaydı "ayrıldı"ya düşürebiliyordu. Gerçek
# bülten/alarm e-postalarında çıkış bağlantısı + List-Unsubscribe (One-Click POST) var.
# 2026-12-24: düz metin + uzun bağlantı yerine tek düğmeli HTML (düz metin sürümü duruyor). Neden: zam alarmına iki kez
# yazılıp hiç onaylamayan kişi görüldü; çıplak uzun bağlantı şüpheli posta gibi duruyordu.
def send_zam_alarm_confirm(to: str, confirm_url: str) -> bool:
    """Zam alarmı kaydı (2026-11-17, Kaan: "asıl istediğim kaydolmaları"): haftalık bülten DEĞİL; yalnız açıklama günleri."""
    subject = "Tek adım kaldı: zam alarmını onayla"
    body = (
        "Merhaba,\n\n"
        "Parafomo zam alarmına kaydolmak istediğini aldık. Onaylamak için aşağıdaki bağlantıya tıkla:\n\n"
        f"{confirm_url}\n\n"
        "Ne zaman e-posta gelir? Yalnız resmî rakam açıklandığı günlerde: asgari ücret (Aralık sonu), Aralık "
        "enflasyonuyla kesinleşen emekli ve memur zammı (Ocak başı). Her seferinde tek e-posta: kesin oran ve "
        "kendi maaşınla hesaplayabileceğin bağlantı. Haftalık bülten ya da reklam yok.\n\n"
        "Bu talebi sen yapmadıysan hiçbir şey yapmana gerek yok; onaylamadıkça e-posta gönderilmez.\n\n"
        "Parafomo, parafomo.com"
    )
    h = eposta.kalip(
        "<h1 style='font-size:24px;line-height:1.2;letter-spacing:-.02em;margin:0 0 10px'>Zam açıklanınca haberin olsun</h1>"
        "<p style='margin:0'>Aşağıdaki düğmeye bas, kaydın tamamlansın.</p>"
        + eposta.dugme(confirm_url, "Kaydımı onayla")
        + "<p style='margin:0 0 10px'>Yalnız resmî rakam açıklandığı gün yazarız: kesin oran ve kendi maaşınla hesaplayacağın "
          "bağlantı. Reklam yok, haftalık bülten yok.</p>"
          "<p style='margin:0'>Bu talebi sen yapmadıysan bir şey yapmana gerek yok; onaylamadıkça e-posta gelmez.</p>",
        "Parafomo, parafomo.com", "Düğmeye bas, zam açıklandığı gün yazalım.")
    return send_email(to, subject, body, h)


def send_newsletter_confirm(to: str, confirm_url: str) -> bool:
    subject = "Tek adım kaldı: bülteni onayla"
    body = (
        "Merhaba,\n\n"
        "Parafomo haftalık bültenine abone olmak istediğini aldık. "
        "Onaylamak için aşağıdaki bağlantıya tıkla:\n\n"
        f"{confirm_url}\n\n"
        "Her hafta: bu hafta yatacak ödemeler, açıklanan zam ve oranlar, altın/dolar/borsanın kısa özeti ve yeni sayfalar. "
        "Yatırım tavsiyesi değil; veri.\n\n"
        "Bu talebi sen yapmadıysan hiçbir şey yapmana gerek yok; onaylamadıkça "
        "sana bülten gönderilmez. Her bültenin altında tek tıkla abonelikten çıkma bağlantısı olur.\n\n"
        "Parafomo, parafomo.com"
    )
    h = eposta.kalip(
        "<h1 style='font-size:24px;line-height:1.2;letter-spacing:-.02em;margin:0 0 10px'>Haftada bir e-posta, paran için</h1>"
        "<p style='margin:0'>Aşağıdaki düğmeye bas, aboneliğin başlasın.</p>"
        + eposta.dugme(confirm_url, "Aboneliğimi onayla")
        + "<p style='margin:0 0 10px'>Her hafta: yatacak ödemeler, açıklanan zam ve oranlar, altın, dolar ve borsanın kısa özeti.</p>"
          "<p style='margin:0'>Bu talebi sen yapmadıysan bir şey yapmana gerek yok; onaylamadıkça bülten gelmez.</p>",
        "Parafomo, parafomo.com", "Düğmeye bas, aboneliğin başlasın.")
    return send_email(to, subject, body, h)
