# ExtraIncomeJobs AI

Primeiro candidato de release para a evolução do TaskRadar AI. O novo catálogo usa uma pesquisa pública, datada e revisável, com vagas reais de part-time, freelance e tarefas de IA.

## Usar

Abra index.html. Busca, filtros, visualização de detalhes, favoritos e status de candidatura funcionam no navegador. Confira o anúncio na fonte. O status é registrado manualmente e fica em armazenamento local. O catálogo não contém perfis ou candidaturas de usuários.

## Atualizar o catálogo

O coletor consulta os painéis públicos de Meridial, Welo Data, RWS, Mindy, TSMG, Appen, G2i, Anyone AI, Terac, Mercor e Clera, além dos feeds de trabalho remoto da Remotive e da [Jobicy](https://github.com/Jobicy/remote-jobs-api), com atribuição e links para a fonte. Aproveita o snapshot legado do AI Training Lab, separa anúncios com Brasil indicado dos globais e une os resultados à seleção editorial de jobs.js. A Jobicy apresenta vagas recentes em uma janela móvel. As vagas que saem dessa janela têm o status verificado pela API e só são descartadas por encerramento confirmado ou expiração.

Execute na pasta do projeto com Python 3.11 ou superior.

```powershell
python -X utf8 -m unittest discover -s tests -v
python -X utf8 -m app.main
python -X utf8 -m app.main --offline
python -X utf8 -m app.main --pages
```

Uma resposta válida atualiza o painel e retira vagas ausentes naquela fonte. Falhas preservam o último resultado marcado para nova checagem. A interface mostra os anúncios únicos, a quantidade com Brasil indicado e a última coleta por fonte. Global significa que o anúncio exige verificação do país. O coletor não deduplica títulos traduzidos ou anúncios replicados em domínios independentes.

O [workflow na raiz do repositório](../.github/workflows/pages.yml) executa todo dia às 06h17 UTC, em pushes para main e sob demanda. A coleta usa GitHub Actions, com GitHub Pages para hospedar o aplicativo em [ai-training-lab/extra-income-jobs-ai/](https://brenoverdi.github.io/ai-training-lab/extra-income-jobs-ai/). O fluxo preserva a publicação anterior se nenhuma fonte entregar anúncios recém-verificados. Depois da ativação na nuvem, o computador pode permanecer desligado.

## LinkedIn, Workana, Upwork e 99Freelas

Use uma caixa dedicada, com acesso IMAP sobre TLS. Configure os alertas ou encaminhe apenas notificações e links individuais dessas plataformas. O leitor usa a caixa em modo somente leitura e examina os últimos sete dias. Ele extrai links públicos, remove parâmetros de rastreamento e mantém os itens em verificação. E-mails, remetentes, texto da mensagem e anexos ficam fora do catálogo. Links que passam exclusivamente por redirecionadores não são seguidos.

| Fonte | Entrada |
|---|---|
| LinkedIn | [Alertas diários por e-mail](https://www.linkedin.com/help/linkedin/answer/a508396). Faça buscas salvas de software remoto part-time, tradução/localização e freelance no Brasil. |
| Workana | [Notificações de projetos](https://help.workana.com/hc/pt/articles/360042101293-Como-configurar-as-notifica%C3%A7%C3%B5es-de-projetos-recebidos-por-e-mail). Filtre pelos interesses de tecnologia e tradução. |
| Upwork | [Buscas salvas e notificações](https://support.upwork.com/hc/en-us/articles/52052528243731-RSS-deprecation). O digest por e-mail depende do perfil. Quando indisponível, encaminhe o link público de uma vaga selecionada. |
| 99Freelas | Encaminhe links públicos de projetos e notificações individuais que tragam o link do projeto. Um feed público diário de descoberta ainda não foi confirmado. |

As variáveis locais e os secrets do GitHub Actions são `JOBS_IMAP_HOST`, `JOBS_IMAP_USER` e `JOBS_IMAP_PASSWORD`. Use credenciais da caixa dedicada, fornecidas diretamente ao executor. Em Pages, o workflow só lê a caixa e inclui os links se a variável de repositório `JOBS_PUBLISH_ALERTS` estiver em `true`. Habilite-a apenas se os links públicos dessas buscas puderem aparecer no catálogo publicado. Sem essa configuração, a coleta pública funciona e os quatro canais aparecem como não conectados. Confirme a origem, o país e as horas na página da vaga antes de promover um alerta à curadoria verificada.

## Como o filtro semanal funciona

Área e carga semanal são filtros independentes. Até 20 h/semana inclui vagas com horas explícitas de 20 ou menos, faixas com teto de 20 e limites declarados de até 20. Jornada aproximada, mínimo sem teto, contrato sem carga e projeto por entrega ficam fora desse filtro. A interface indica a evidência utilizada, e alertas aguardam verificação. A classificação automática pode ser revisada comparando com a fonte.

## Evolução do TaskRadar

O protótipo TaskRadar-AI.html permanece no diretório de entregas. O inventário encontrou a chave de estado local studio27 do estúdio de protótipos e nenhuma publicação pública para os nomes TaskRadar AI e ExtraIncomeJobs AI na conta consultada. A versão usa armazenamento próprio. Migração de dados de uma instalação anterior depende da confirmação do repositório, do domínio e do formato dos registros.
