"""Read a dedicated mailbox of opted-in alerts, without publishing private text."""
import email.policy
import imaplib
import os
import re
import ssl
from datetime import timedelta
from email.parser import BytesParser
from html.parser import HTMLParser
from urllib.parse import urlsplit

from app.services.schedules import activity

PROVIDERS = {
    "linkedin": ("LinkedIn", "linkedin.com", r"/(?:comm/)?jobs/view/([a-zA-Z0-9-]*?)(\d{7,})/?"),
    "workana": ("Workana", "workana.com", r"/(?:[a-z]{2}/)?job/([\w-]+)/?"),
    "upwork": ("Upwork", "upwork.com", r"/freelance-jobs/apply/([\w-]+_~[\w]+)/?"),
    "99freelas": ("99Freelas", "99freelas.com.br", r"/project/([\w-]+-\d+)/?"),
}
LOOKBACK = timedelta(days=7)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.urls.append(href)


def canonical(url):
    try:
        parsed = urlsplit(url.strip())
    except ValueError:
        return None
    if parsed.scheme != "https" or parsed.username or parsed.password or not parsed.hostname:
        return None
    for key, (name, host, pattern) in PROVIDERS.items():
        if not (parsed.hostname == host or parsed.hostname.endswith("." + host)):
            continue
        match = re.fullmatch(pattern, parsed.path, re.ASCII)
        if not match:
            return None
        slug = match[1]
        if key == "linkedin":
            path = "/jobs/view/" + match[2]
        elif key == "workana":
            path = "/job/" + slug
        else:
            path = parsed.path.rstrip("/")
        title = re.split(r"_~|-\d+$", slug)[0].replace("-", " ").strip()
        return key, name, "https://www." + host + path, title[:150] or "Oportunidade no " + name
    return None


def from_message(raw, now):
    message = BytesParser(policy=email.policy.default).parsebytes(raw)
    extracted = []
    for part in message.walk():
        if part.get_content_disposition() == "attachment":
            continue
        try:
            if part.get_content_type() == "text/html":
                parser = Links()
                parser.feed(part.get_content())
                extracted.extend(parser.urls)
            elif part.get_content_type() == "text/plain":
                extracted.extend(re.findall(r"https://[^\s<>]+", part.get_content()))
        except (UnicodeError, LookupError, TypeError):
            continue
    for url in extracted:
        identified = canonical(url.rstrip(".,)"))
        if not identified:
            continue
        key, name, clean_url, title = identified
        yield key, dict(name=name, via=name, title=title, url=clean_url, area="A confirmar",
                        track="part-time", activity=activity(title), workload="uncertain",
                        schedule="Carga a verificar no anúncio", status="pending", checkedAt=now.isoformat(),
                        note="Recebida em alerta. Confirme se segue aberta, a localização e a carga na fonte.")


def read_mailbox(now):
    host = os.getenv("JOBS_IMAP_HOST")
    username = os.getenv("JOBS_IMAP_USER")
    password = os.getenv("JOBS_IMAP_PASSWORD")
    if not any((host, username, password)):
        return None
    if not all((host, username, password)):
        raise ValueError("Incomplete alert mailbox configuration")
    with imaplib.IMAP4_SSL(host, ssl_context=ssl.create_default_context(), timeout=12) as client:
        client.login(username, password)
        if client.select("INBOX", readonly=True)[0] != "OK":
            raise RuntimeError("Mailbox unavailable")
        since = (now - LOOKBACK).strftime("%d-%b-%Y")
        status, result = client.uid("SEARCH", None, "SINCE", since)
        if status != "OK":
            raise RuntimeError("Mailbox search failed")
        ids = result[0].split()
        if len(ids) > 500:
            raise RuntimeError("Too many notifications in mailbox")
        by_provider = {key: {} for key in PROVIDERS}
        for start in range(0, len(ids), 35):
            group = b",".join(ids[start:start+35])
            status, records = client.uid("FETCH", group, "(BODY.PEEK[])")
            if status != "OK":
                raise RuntimeError("Mailbox download failed")
            for record in records:
                if isinstance(record, tuple):
                    for provider, row in from_message(record[1], now):
                        by_provider[provider].setdefault(row["url"], row)
    return by_provider


def collect(previous, now, enabled=True):
    error = ""
    try:
        alerts = read_mailbox(now) if enabled else None
        if alerts is None:
            error = "Caixa de alertas não conectada"
    except (OSError, imaplib.IMAP4.error, ValueError, RuntimeError):
        alerts = None
        error = "Falha na coleta de alertas"
    boards = {}
    for key, (name, host, _) in PROVIDERS.items():
        board_key = "alerts:" + key
        items = list(alerts[key].values()) if alerts is not None else (
            previous.get(board_key, {}).get("items", []) if enabled else [])
        boards[board_key] = dict(name=name + " · alertas", url="https://www." + host,
                                 checked=now.isoformat() if alerts is not None else previous.get(board_key, {}).get("checked",""),
                                 error=error, total=len(items), items=items)
    return boards
