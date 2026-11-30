# SLA Monitoring

Robô de monitoramento de prazos e mudanças de situação, desenvolvido com Python, Playwright e SQLite. Projeto de portfólio inspirado em uma necessidade real de uma equipe de SLA, com apoio de inteligência artificial.

> Este repositório contém uma implementação demonstrativa independente, construída com auxílio de IA e dados inteiramente fictícios. Não contém o código original, os dados, as credenciais ou as integrações privadas do ambiente corporativo.

## Contexto e objetivo

No ambiente corporativo, o acompanhamento de chamados e prazos contratuais exigia consultas recorrentes ao BI e verificações manuais das situações dos registros. Como integrante da equipe de SLA, identifiquei a oportunidade de automatizar parte desse acompanhamento, sinalizando mudanças que demandavam atenção e reduzindo a necessidade de consultas repetitivas.

O objetivo do robô é comparar coletas sucessivas, identificar mudanças relevantes e encaminhar notificações à equipe, auxiliando na gestão de prazos. Diferentemente de um dashboard de gestão, o foco deste projeto é a execução periódica e a comunicação proativa de ocorrências.

## Experiência corporativa e escopo da demonstração

| Experiência no projeto corporativo | Implementação neste repositório |
| --- | --- |
| Consultas recorrentes ao BI com Python e Playwright | Página de BI fictícia com filtro e tabela HTML |
| Comparação de situações e prazos | Comparação de snapshots consecutivos em SQLite |
| Alertas para demandas que voltam a ficar ativas | Regra demonstrativa para transição ESTANCADO → ATIVO |
| Notificações pelo Google Chat | Mensagens simuladas no terminal; webhook de teste opcional |
| Execução periódica | Intervalo configurável pela linha de comando |
| Investigação de Docker e Azure para execução independente de um PC | Dockerfile de exemplo, ainda não validado |

O protótipo não reproduz contratos, filtros ou regras específicas de clientes. A migração corporativa para a nuvem não é apresentada como concluída.

## Registro do projeto corporativo

![Alertas de retorno do estancamento no Google Chat, com dados ocultados](docs/alertas-sla.png)

*Captura do sistema corporativo de notificações, com identificação dos chamados e situações ocultadas. A imagem documenta a experiência profissional que motivou o projeto; não é uma saída gerada por este repositório. Os prazos, a formatação e as regras da demonstração são simplificados e podem diferir dos alertas corporativos.*

## Como funciona

```text
BI demonstrativo → Playwright → Validação
                                    │
                  Inválida ─────────┴──── Válida
                      │                     │
              Preserva estado         SQLite: compara estados
                                            │
                                   Reativação no prazo?
                                   │                 │
                                  Não               Sim
                                   │                 │
                            Atualiza estado     Fila persistente
                                                     │
                                             Simulação / webhook
                                               │            │
                                            Sucesso       Falha
                                               │            │
                                             Enviado     Pendente
```

A primeira coleta estabelece uma referência e não dispara alertas. Nas coletas seguintes, o sistema verifica se um registro passou de ESTANCADO para ATIVO e se o vencimento está dentro da janela configurada (24 horas por padrão, sem incluir prazos já vencidos).

A publicação de estados e a criação de eventos ocorrem na mesma transação SQLite. Os eventos possuem identificadores únicos por transição, e a fila de notificações registra tentativas e envios. A coleta incompleta é rejeitada antes de alterar o estado anterior.

## Tecnologias

| Tecnologia | Aplicação |
| --- | --- |
| Python | Orquestração, processamento e regras de negócio |
| Playwright | Interação automatizada com a interface de BI fictícia |
| SQLite / SQL | Estados, fila de notificações e histórico de coletas |
| HTML e JavaScript | Simulação da interface de consulta |
| JSON | Estrutura de dados e mensagens do webhook |
| Google Chat / Webhook | Canal de notificação, simulado por padrão |
| Docker | Exemplo de empacotamento para execução isolada |
| Microsoft Azure | Tecnologia explorada no projeto corporativo |
| Git e GitHub | Versionamento e documentação |

## Uso de inteligência artificial

Utilizei IA como apoio ao desenvolvimento do projeto corporativo, especialmente na estruturação de automações, exploração de alternativas de integração, investigação de erros, interpretação de logs e aprendizado de novas tecnologias.

Nesta demonstração de portfólio, a IA também auxiliou na criação de uma implementação independente e na elaboração dos testes. As regras do robô são determinísticas: não é necessário um modelo de linguagem durante a execução. O objetivo é demonstrar o uso de IA no processo de construção e resolução de problemas, sem confundir automação convencional com um agente de IA.

## Desafios técnicos

- Gerenciamento de sessões e autenticação em ferramentas de BI no contexto corporativo.
- Aplicação de filtros e coleta consistente dos registros.
- Detecção de alterações relevantes entre consultas sucessivas.
- Persistência de estados entre execuções.
- Redução de notificações repetidas e tratamento de falhas de envio.
- Investigação de alternativas para execução periódica sem depender de um computador pessoal.
- Proteção de credenciais, registros e configurações privadas.

## Impacto esperado

A automação foi desenvolvida para auxiliar a equipe de SLA, reduzir verificações manuais e retrabalho e melhorar a identificação de demandas próximas ao vencimento. Não são apresentados indicadores quantitativos de economia de tempo ou produtividade sem medição validada.

## Executar a demonstração

Requisitos: Python 3.10 ou superior e acesso à instalação do Chromium do Playwright. No Windows, abra a pasta do projeto no VS Code e execute no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe monitor.py --demo --db runtime/demo.sqlite3
```

No Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python monitor.py --demo --db runtime/demo.sqlite3
```

A opção `--demo` executa três coletas sucessivas no mesmo banco e requer um banco novo. Para repetir, escolha outro nome de banco em `--db`.

Resultado esperado:

| Ciclo | Registros | Mudanças de situação | Novos alertas | Enviados (simulação) |
| --- | ---: | ---: | ---: | ---: |
| Referência inicial | 4 | 0 | 0 | 0 |
| Mudança de situação | 4 | 3 | 1 | 1 |
| Repetição | 4 | 0 | 0 | 0 |

Para verificar a rejeição de uma coleta incompleta após a demonstração:

```powershell
.\.venv\Scripts\python.exe monitor.py --scenario incomplete --db runtime/demo.sqlite3
```

A execução deve encerrar com código 1, sem substituir o estado anterior. Nesta demonstração, o conjunto de IDs é fixo: a inclusão ou remoção de registros também é rejeitada após a primeira coleta. Uma integração real exigiria distinguir mudanças legítimas de coletas incompletas.

### Execução periódica

```powershell
.\.venv\Scripts\python.exe monitor.py --scenario changed --interval 900 --db runtime/periodic.sqlite3
```

O comando executa a consulta a cada 15 minutos após o fim do ciclo anterior. Para encerrar, use Ctrl+C. Como a fonte é sintética e o cenário é fixo, os ciclos seguintes não produzem novas transições. Para observar mudanças de cenário, utilize `--demo`.

### Testes automatizados

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

Os testes verificam a ausência de alertas na primeira coleta, a regra de reativação, a janela de prazo, a rejeição de IDs duplicados e coletas incompletas, a prevenção de novos alertas para o mesmo estado e a recuperação de falhas no envio.

### Google Chat e segurança

O padrão é **simulação no terminal**: nenhum dado é enviado a um serviço externo. O módulo `notifier.py` contém uma opção de envio para um espaço de teste no Google Chat. Para utilizá-la, é necessário configurar a variável de ambiente `GOOGLE_CHAT_WEBHOOK` com um webhook próprio de teste e informar `--send-live`, usando um banco exclusivo para os testes reais (diferente dos bancos de simulação). Nunca publique o valor do webhook.

O envio real não foi testado nesta demonstração. Execute apenas uma instância por banco. Uma falha entre o aceite da mensagem pelo serviço externo e a confirmação local pode causar reenvio; a fila não oferece garantia de entrega exatamente uma vez.

### Docker e Azure

O Dockerfile demonstra uma alternativa de empacotamento, ainda não validada neste ambiente. Uma implantação em nuvem exigiria configuração de segredos, armazenamento persistente para SQLite, controle de instância única, monitoramento e adaptação da fonte de dados. Nenhuma implantação Azure é realizada por este repositório.

## Estrutura

```text
sla-monitoring/
  README.md          Documentação do projeto
  docs/
    alertas-sla.png  Captura corporativa com dados ocultados
  monitor.py         Orquestração e execução periódica
  collector.py       Coleta com Playwright
  store.py           Validação, estados e fila SQLite
  notifier.py        Notificações e tratamento de falhas
  demo_bi.html       Interface de BI com dados fictícios
  test_monitor.py    Testes automatizados
  requirements.txt   Dependências
  Dockerfile         Exemplo de empacotamento
  .dockerignore      Exclusões do contexto Docker
  .gitignore         Exclusões de dados e configurações locais
```

## Validação da demonstração

- Sete testes unitários aprovados na revisão do ZIP publicado em 30/11/2026.
- Coleta com Chromium/Playwright e execução dos três cenários do modo `--demo` verificadas em Linux.
- A coleta incompleta foi testada com o navegador e rejeitada sem alteração dos registros.
- Envio real via Google Chat, build Docker e execução no Windows ainda não validados.

## Privacidade

O projeto é destinado a estudo e portfólio profissional. O código e os dados executáveis não utilizam nomes de clientes, chamados reais, URLs corporativas, credenciais ou códigos originais de terceiros. A captura corporativa na documentação tem seus identificadores e situações ocultados. As regras e os registros desta demonstração são simplificados para permitir uma reprodução independente.
