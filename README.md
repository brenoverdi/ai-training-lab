# AI Training Lab

[Abrir o aplicativo](https://brenoverdi.github.io/ai-training-lab/) · [Acompanhar a coleta](https://github.com/brenoverdi/ai-training-lab/actions/workflows/pages.yml)

[ExtraIncomeJobs AI](https://brenoverdi.github.io/ai-training-lab/extra-income-jobs-ai/) reúne vagas de desenvolvimento, tradução, freelance e tarefas de IA. Os dois aplicativos têm catálogos próprios e são publicados pelo mesmo workflow. Veja a [documentação do ExtraIncomeJobs AI](extra-income-jobs-ai/README.md).

Radar de trabalho remoto para residentes no Brasil. A seleção diária reúne até quatro oportunidades técnicas, duas microtarefas digitais e duas de casa e robótica. O catálogo também mostra ofertas globais, inscrições em programas e oportunidades que ainda exigem confirmação de país.

## Atualização na nuvem

O [workflow](.github/workflows/pages.yml) executa nos servidores do GitHub todos os dias às **06h17 UTC (03h17 de Brasília)**, a cada push em main e sob demanda. A execução pode entrar em fila. O computador do usuário pode permanecer desligado.

1. O GitHub Actions prepara Python 3.13 em Linux, roda os testes e recupera o cache de data/boards.json. Se o cache expirou, a base versionada serve de ponto de partida.
2. O comando `python -m app.publish` consulta Meridial, Welo Data, RWS, Mindy, TSMG, Appen, G2i, Anyone AI, Terac e Mercor. Normaliza os anúncios, remove duplicatas e combina os resultados com a curadoria do repositório.
3. Uma fonte indisponível gera aviso. Os registros antigos ficam identificados e fora da seleção. Se nenhum painel entregar anúncios utilizáveis ou se os testes falharem, o fluxo interrompe a publicação e mantém a versão anterior.
4. O GitHub Pages recebe site/index.html para o AI Training Lab e os arquivos estáticos em site/extra-income-jobs-ai para o ExtraIncomeJobs AI. O job de publicação usa as permissões pages:write e id-token:write. Não há servidor permanente, token pessoal no projeto nem commit automático. A versão publicada pode ser mais recente que o HTML versionado.

**Reexecutar** — Em Actions, escolha “Catálogo diário e GitHub Pages”, depois “Run workflow” na branch main. Confira os logs de collect e publish e compare a data no site com “Fontes e coleta”. Para reverter uma alteração, reverta o commit em main e acompanhe a nova publicação. Em repositórios públicos, o GitHub pode desativar rotinas agendadas após 60 dias sem atividade. Reative em Actions e rode manualmente se necessário.

**Limite da automação** — A coleta automática cobre os dez painéis. As ofertas complementares de data/curated.json exigem revisão e envio ao GitHub para atualizar o site. O boletim do Codex é separado da publicação e não é necessário para o funcionamento do site. Favoritos da versão online ficam no navegador do visitante.

## Versão local

Abra [index.html](index.html) com dois cliques. O catálogo funciona offline. Links de candidatura exigem conexão. Favoritos usam armazenamento do navegador, dependem do caminho e podem desaparecer ao limpar dados ou se o anúncio sair do catálogo. Reabra ou recarregue a página após cada atualização.

## Operação

Python 3.11+ sem pacotes adicionais. Execute na raiz do repositório.

```powershell
python -X utf8 -m app.main
python -X utf8 -m unittest discover -s tests -v
python -X utf8 -m app.main --offline
```

A primeira instrução atualiza os painéis e reconstrói o HTML. A última recompila com os dados locais e preserva as datas de consulta. O horário da edição indica a geração do HTML. A janela de 48 horas usa o horário de cada fonte. Saída 2 indica falha parcial. Abra “Fontes e coleta” para identificar o painel. O cache mantém a data anterior e fica fora da seleção. Uma resposta válida vazia remove os resultados daquele painel.

Para testar o fluxo de produção localmente, rode `python -m app.publish` e abra site/index.html. Para trabalhar sem internet, use a recompilação offline.

## Fontes e limites

[Greenhouse](https://developers.greenhouse.io/job-board.html), [Lever](https://github.com/lever/postings-api) e [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) alimentam dez painéis em app/clients/boards.py. A interface aponta para cada consulta pública. O coletor filtra por localização, modalidade e termos de atividade. Para a Meridial usa o painel de projetos e a localização. Unifica títulos iguais por painel e região, depois URLs iguais. Pode agrupar especialidades similares ou omitir vagas sem localização explícita. Termos técnicos incluem especialistas em ciências. Microtarefas incluem contratos de avaliação contínua. Um anúncio global pode exigir outro idioma ou ter exclusões locais. O símbolo $ é preservado quando a moeda não é explicitada. O detector automático cobre formatos horários comuns e pode omitir outras unidades. A seleção não estima renda.

## Curadoria diária

1. Reabra cada URL de data/curated.json. Confirme candidatura, residência, requisitos e remuneração. Remova encerradas. Se o acesso falhar, preserve a data e informe a pendência. Não contorne login. Confira também as páginas de destino dos destaques automáticos.
2. Para uma oferta adicional, use name, title, url HTTPS, area (Brasil, Global ou A confirmar), cat (0 técnico, 1 microtarefas, 2 casa), pay (vazio se desconhecido), note, checked em ISO 8601 com fuso, pool verdadeiro para cadastro e rank numérico por prioridade. Domínios novos precisam de revisão da lista HOSTS. Para enriquecer uma oferta automática use patch verdadeiro, url idêntica, title, note e rank. Um patch só aparece enquanto a URL existir no painel. Revise as notas quando o anúncio mudar.
3. Ordene pelos requisitos, elegibilidade, clareza de pagamento e atualidade. Revise se o valor é teto, estimativa, hora trabalhada, mídia aprovada ou entrega. Recompile offline e verifique seleção, links e contagens. Não salve currículos, áudios ou credenciais.

## Estrutura

app/main.py coordena coleta e geração. app/services/catalog.py normaliza e seleciona. data/boards.json armazena a última coleta por painel. web contém os arquivos editáveis da interface. index.html é gerado. Veja [escopo e aceite](PRODUTO.md).
