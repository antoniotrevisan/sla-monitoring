"""Notificação simulada por padrão; webhook real exige opção e segredo externos."""
import json
import os
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def chat_text(event_id, payload):
    return (f"[DEMO] SLA — {payload['id']} ({payload['group']})\n"
            f"{payload['previous']} → {payload['current']}\n"
            f"Vencimento UTC: {payload['due']}\nEvento: {event_id}")


def make_sender(live=False):
    if not live:
        return lambda text: print('[SIMULAÇÃO GOOGLE CHAT]\n' + text, flush=True)
    url = os.getenv('GOOGLE_CHAT_WEBHOOK', '')
    parts = urlsplit(url)
    if (parts.scheme != 'https' or parts.netloc != 'chat.googleapis.com'
            or not parts.path.startswith('/v1/spaces/') or not parts.path.endswith('/messages')
            or not parts.query or parts.fragment):
        raise ValueError('Configure GOOGLE_CHAT_WEBHOOK com um webhook válido de teste')
    opener = build_opener(NoRedirect())
    def send(text):
        request = Request(url, data=json.dumps({'text': text}).encode('utf-8'),
                          headers={'Content-Type': 'application/json; charset=utf-8'}, method='POST')
        # Não registrar URL nem corpo de erros: o webhook contém segredo na query.
        with opener.open(request, timeout=10) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError('Webhook retornou erro')
    return send


def drain(db, send):
    """Um único worker de envio. Falhas ficam pendentes para a próxima execução."""
    sent = failed = 0
    for row in db.execute('SELECT * FROM outbox WHERE sent_at IS NULL ORDER BY rowid').fetchall():
        try:
            send(chat_text(row['event_id'], json.loads(row['payload'])))
        except Exception as exc:
            failed += 1
            print('Notificação pendente:', row['event_id'], type(exc).__name__, flush=True)
            with db:
                db.execute('UPDATE outbox SET attempts=attempts+1 WHERE event_id=?', (row['event_id'],))
            continue
        with db:
            db.execute('UPDATE outbox SET attempts=attempts+1, sent_at=? WHERE event_id=?',
                       (datetime.now(timezone.utc).isoformat(), row['event_id']))
        sent += 1
    return {'sent': sent, 'failed': failed}
