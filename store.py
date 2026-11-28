"""Validação, comparação de estados e fila persistente em uma transação SQLite."""
import json
import sqlite3
from datetime import datetime, timezone, timedelta


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.executescript('''
      CREATE TABLE IF NOT EXISTS state (
        id TEXT PRIMARY KEY, group_name TEXT NOT NULL, status TEXT NOT NULL,
        due TEXT NOT NULL, revision INTEGER NOT NULL
      );
      CREATE TABLE IF NOT EXISTS outbox (
        event_id TEXT PRIMARY KEY, payload TEXT NOT NULL,
        sent_at TEXT, attempts INTEGER NOT NULL DEFAULT 0
      );
      CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY, collected_at TEXT NOT NULL, count INTEGER NOT NULL,
        changes INTEGER NOT NULL, alerts INTEGER NOT NULL
      );
    ''')
    return db


def as_utc(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Data sem fuso horário')
    return dt.astimezone(timezone.utc)


def validate(rows, total):
    if total <= 0 or len(rows) != total:
        raise ValueError('Coleta incompleta; estado anterior preservado')
    ids = set()
    normalized = []
    for row in rows:
        key = row['id'].strip()
        if not key or key in ids or not row['group'].strip():
            raise ValueError('ID duplicado ou campo obrigatório vazio')
        if row['state'] not in {'ATIVO', 'ESTANCADO'}:
            raise ValueError('Situação inválida')
        ids.add(key)
        normalized.append({**row, 'id': key, 'due': as_utc(row['due']).isoformat()})
    return normalized


def publish(db, rows, total, now, horizon_hours=24):
    if now.tzinfo is None or horizon_hours <= 0:
        raise ValueError('Relógio ou janela inválida')
    rows = validate(rows, total)
    changes = alerts = 0
    # BEGIN IMMEDIATE serializa a publicação; não mantém a transação durante a coleta.
    db.execute('BEGIN IMMEDIATE')
    try:
        previous = {r['id']: r for r in db.execute('SELECT * FROM state')}
        # Neste BI sintético o conjunto de IDs é fixo. Não é uma regra universal de BI.
        if previous and set(previous) != {r['id'] for r in rows}:
            raise ValueError('Conjunto de IDs inesperado; publicação cancelada')
        for row in rows:
            old = previous.get(row['id'])
            changed = old is not None and old['status'] != row['state']
            revision = (old['revision'] if old else 0) + int(changed)
            changes += int(changed)
            db.execute('''INSERT INTO state VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET group_name=excluded.group_name,
                status=excluded.status,due=excluded.due,revision=excluded.revision''',
                (row['id'], row['group'], row['state'], row['due'], revision))
            remaining = as_utc(row['due']) - now
            if (changed and old['status'] == 'ESTANCADO' and row['state'] == 'ATIVO'
                    and timedelta(0) <= remaining <= timedelta(hours=horizon_hours)):
                event_id = f"{row['id']}:{revision}"
                payload = {'id': row['id'], 'group': row['group'], 'due': row['due'],
                           'previous': old['status'], 'current': row['state']}
                db.execute('INSERT INTO outbox(event_id,payload) VALUES (?,?)',
                           (event_id, json.dumps(payload, ensure_ascii=False)))
                alerts += 1
        db.execute('INSERT INTO runs(collected_at,count,changes,alerts) VALUES (?,?,?,?)',
                   (now.isoformat(), len(rows), changes, alerts))
        db.commit()
    except BaseException:
        db.rollback()
        raise
    return {'records': len(rows), 'changes': changes, 'alerts': alerts}
