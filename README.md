# Workflow Automation | Monitor de Melhorias

Sistema web de acompanhamento de protocolos e prazos contratuais, desenvolvido com apoio de inteligência artificial para automatizar atividades operacionais de uma equipe de SLA (Service Level Agreement).

**O sistema está em produção, hospedado no servidor interno da empresa e utilizado pela equipe no acompanhamento das demandas de melhorias.**

## Contexto e objetivo

O projeto surgiu da necessidade de acompanhar protocolos, prazos, situações e sinalizações de forma centralizada. A rotina exigia consultas recorrentes ao BI, conferência de informações e controles manuais para identificar demandas que precisavam de atenção.

Desenvolvi uma aplicação que integra a coleta automatizada de dados ao acompanhamento operacional, permitindo que a equipe consulte as informações pelo navegador, identifique prioridades e concentre seu tempo na análise e no tratamento das demandas, em vez de repetir consultas e organizar registros manualmente.

## Sistema em produção

![Interface do Monitor de Melhorias em produção](docs/monitor-melhorias.png)

*Captura da aplicação corporativa em produção, com identificações internas ocultadas.*

A aplicação reúne:

- Indicadores de protocolos em aberto, próximos do vencimento e vencidos.
- Pesquisa, filtros por cliente, situação e estado do prazo.
- Acompanhamento de protocolos estancados, orçamentos e sinalizações da equipe.
- Atualização automatizada das informações a partir do BI e identificação de mudanças nos registros.
- Armazenamento centralizado de informações operacionais e histórico de atualizações.

## Automação e arquitetura

A integração com o BI é realizada por um robô desenvolvido em Python com Playwright, responsável por automatizar a navegação, aplicar filtros e extrair informações dos protocolos. Os dados passam por validações antes de serem publicados para consumo da aplicação.

O sistema corporativo é hospedado em Windows Server com IIS e acesso via HTTPS. O frontend é desenvolvido em HTML, CSS e JavaScript, com um backend em Python para processamento das informações e operações da aplicação.

Utilizei SQLite para persistir informações compartilhadas, configurações e registros operacionais no servidor. O fluxo de atualização também conta com mecanismos de integridade, backups e proteção dos arquivos internos, evitando a publicação de dados inconsistentes.

```text
BI corporativo
     |
     v
Python + Playwright: coleta e tratamento
     |
     v
Validação e publicação dos dados
     |
     v
Persistência e estado da aplicação (SQLite / arquivos de dados)
     |
     v
Backend Python <--> Interface web (HTML, CSS e JavaScript)
                         |
                         v
                Acompanhamento pela equipe
```

## Alertas e notificações

O acompanhamento de prazos inclui regras para sinalização de demandas que precisam de atenção. O projeto também contempla a configuração de alertas individualizados por protocolo, com antecedência de vencimento e múltiplos destinatários de e-mail, permitindo direcionar notificações às pessoas responsáveis pelo acompanhamento.

A implementação disponível neste repositório apresenta a lógica de configuração, geração e deduplicação de alertas, tanto na interface quanto em uma caixa de saída de e-mail de demonstração, sem disparos SMTP reais.

## Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Python | Backend, automação e regras de negócio |
| Playwright | Navegação automatizada e extração de dados do BI |
| SQLite | Persistência de registros, histórico e configurações de alertas |
| HTML, CSS e JavaScript | Interface web e comunicação com a API |
| Windows Server, IIS e HTTPS | Hospedagem e acesso ao sistema corporativo |
| Git e GitHub | Versionamento e documentação da implementação de portfólio |

## Inteligência artificial aplicada ao desenvolvimento

Utilizei ferramentas de IA como apoio durante o desenvolvimento, desde a estruturação da aplicação até a investigação de falhas e evolução das funcionalidades. Entre as aplicações estão a exploração de soluções técnicas, aprendizado de bibliotecas, construção e revisão de código, interpretação de logs, análise de erros e preparação de testes.

A utilização de IA foi combinada com a análise das necessidades da equipe, testes de comportamento e validação dos resultados. O robô em execução utiliza código e regras determinísticas, sem depender de um modelo de linguagem para processar os protocolos.

## Participação e impacto operacional

Minha atuação envolveu a identificação do problema, o desenvolvimento do frontend e do backend, a automação das consultas ao BI, a integração entre os componentes, os testes, a implantação e a manutenção do sistema.

A principal contribuição do projeto é transformar um processo recorrente de consulta e conferência manual em um fluxo automatizado e centralizado. Isso facilita a identificação de demandas prioritárias, reduz atividades repetitivas e retrabalho e libera tempo da equipe para atividades de análise e acompanhamento. Não foram realizadas medições que permitam quantificar a economia de tempo neste portfólio.

## Código e execução

Por confidencialidade, este repositório contém uma implementação independente de portfólio, reconstruída com apoio do ChatGPT, com dados de exemplo e sem acesso ao ambiente corporativo. A captura acima documenta o sistema original. A versão pública executa localmente e não deve ser exposta como serviço público.

### Estrutura

| Arquivo | Responsabilidade |
| --- | --- |
| `app.py` | API HTTP e servidor local |
| `workflow/collector.py` | Coleta automatizada via Playwright |
| `workflow/store.py` | Persistência em SQLite e regras de negócio |
| `web/index.html` | Dashboard e integração com a API |
| `run_collection.py` | Disparo da coleta pelo terminal |
| `tests/test_store.py` | Testes automatizados |

### Como executar

Requisitos: Python 3.10 ou superior e acesso à internet para instalar as dependências e o Chromium. Execute os comandos na raiz do repositório.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe app.py
```

**Linux/macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python app.py
```

Com a aplicação em execução, abra `http://127.0.0.1:8765` no navegador. O banco SQLite é criado automaticamente na pasta `runtime/`.

### Roteiro de execução

1. Selecione **Coleta padrão** e execute o robô para carregar os oito registros de exemplo.
2. Configure um alerta para DEMO-102, com antecedência de três dias, na interface e por e-mail (`equipe@example.com`).
3. Verifique os alertas novamente para observar a prevenção de duplicidade.
4. Execute o cenário de mudança de situação para visualizar o histórico de DEMO-101.
5. Execute o cenário de coleta incompleta para verificar a rejeição dos dados e a preservação do estado anterior.

### Testes

```bash
python -m unittest discover -s tests -v
```

Os quatro testes unitários foram aprovados. A extração de registros via Playwright foi verificada separadamente com HTML local. A execução integrada pelo navegador/API ainda precisa ser confirmada em um ambiente que permita ao Chromium acessar o servidor local.
