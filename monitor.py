"""CLI do monitor. Rode uma instância por banco; o agendamento externo é opcional."""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from collector import collect
from store import connect, publish
from notifier import make_sender, drain


def cycle(db, scenario, reference, send, horizon):
    now = datetime.now(timezone.utc)
    rows, total = collect(scenario, reference)
    result = publish(db, rows, total, now, horizon)
    result.update(drain(db, send))
    print(json.dumps(result, ensure_ascii=False), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description='Monitor SLA - dados fictícios')
    parser.add_argument('--db', default='runtime/sla.sqlite3')
    parser.add_argument('--scenario', choices=['baseline', 'changed', 'incomplete'], default='changed')
    parser.add_argument('--demo', action='store_true', help='Executa baseline, mudança e repetição')
    parser.add_argument('--interval', type=int, default=0, help='Segundos entre ciclos; zero executa uma vez')
    parser.add_argument('--horizon', type=int, default=24)
    parser.add_argument('--send-live', action='store_true', help='Envia apenas para webhook de teste configurado')
    args = parser.parse_args()
    if args.interval < 0 or args.horizon <= 0 or (args.demo and args.interval):
        parser.error('Parâmetros incompatíveis ou inválidos')
    # Evita que uma fila de simulação seja confundida com uma fila de envio real.
    if args.send_live and args.db == 'runtime/sla.sqlite3':
        parser.error('Use um banco separado para o webhook de teste, via --db')
    send = make_sender(args.send_live)
    path = Path(args.db)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = connect(path)
    try:
        reference = datetime.now(timezone.utc)
        if args.demo:
            if db.execute('SELECT 1 FROM state LIMIT 1').fetchone():
                parser.error('Use um banco novo para a demonstração (--db)')
            for scenario in ('baseline', 'changed', 'changed'):
                print('Cenário:', scenario, flush=True)
                cycle(db, scenario, reference, send, args.horizon)
        else:
            while True:
                try:
                    cycle(db, args.scenario, reference, send, args.horizon)
                except Exception as exc:
                    # Não imprime segredos ou páginas inteiras em logs.
                    print('Ciclo interrompido:', type(exc).__name__, flush=True)
                    if not args.interval:
                        return 1
                if not args.interval:
                    break
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print('Monitor encerrado.')
    finally:
        db.close()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
