"""Coleta com Playwright de uma página HTML sintética, sem rede ou credenciais."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

FIXTURE = Path(__file__).with_name('demo_bi.html')

def collect(scenario, reference):
    with sync_playwright() as p:
        options = {'headless': True}
        if os.getenv('CHROMIUM_PATH'):
            options['executable_path'] = os.environ['CHROMIUM_PATH']
        browser = p.chromium.launch(**options)
        try:
            page = browser.new_page()
            # A página local simula o filtro e a tabela de uma ferramenta de BI.
            page.route('**/*', lambda route: route.abort())
            page.set_content(FIXTURE.read_text(encoding='utf-8'))
            page.locator('#scenario').select_option(scenario)
            page.locator('#reference').fill(reference.isoformat())
            page.locator('#apply').click()
            page.locator('#ready').wait_for(state='visible', timeout=10000)
            total = int(page.locator('#total').inner_text())
            rows = []
            for tr in page.locator('#records tbody tr').all():
                fields = tr.locator('td').all_text_contents()
                if len(fields) != 4:
                    raise ValueError('Estrutura inesperada na tabela')
                rows.append(dict(zip(('id', 'group', 'state', 'due'), (v.strip() for v in fields))))
            return rows, total
        finally:
            browser.close()
