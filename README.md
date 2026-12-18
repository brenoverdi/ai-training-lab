# AI Training Lab

Abra [index.html](index.html) com dois cliques. O catálogo funciona offline. Links de candidatura exigem conexão. Favoritos usam armazenamento do navegador, dependem do caminho e podem desaparecer ao limpar dados ou se o anúncio sair do catálogo. Reabra ou recarregue a página após cada atualização.

## Operação

Python 3.11+ sem pacotes adicionais. Execute na raiz do repositório.

```powershell
python -X utf8 -m app.main
python -X utf8 -m unittest discover -s tests -v
python -X utf8 -m app.main --offline
```

A primeira instrução atualiza os painéis e reconstrói o HTML. A última recompila com os dados locais e preserva as datas de consulta. O horário da edição indica a geração do HTML. A janela de 48 horas usa o horário de cada fonte. Saída 2 indica falha parcial. Abra “Fontes e coleta” para identificar o painel. O cache mantém a data anterior e fica fora da seleção. Uma resposta válida vazia remove os resultados daquele painel.

A rotina local do Codex “AI Training Lab · Melhores vagas do dia” roda diariamente às 09h de Berlim, pesquisa fontes adicionais e envia o boletim nesta conversa. Requer o ambiente local disponível e o perfil profissional autorizado. Clonar o Git não instala a automação. Para recuperação manual, execute os comandos acima. Para desfazer uma edição, compare o diff com o último commit e restaure somente os arquivos afetados após guardar alterações próprias.

## Fontes e limites

[Greenhouse](https://developers.greenhouse.io/job-board.html), [Lever](https://github.com/lever/postings-api) e [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) alimentam dez painéis em app/clients/boards.py. A interface aponta para cada consulta pública. O coletor filtra por localização, modalidade e termos de atividade. Para a Meridial usa o painel de projetos e a localização. Unifica títulos iguais por painel e região, depois URLs iguais. Pode agrupar especialidades similares ou omitir vagas sem localização explícita. Termos técnicos incluem especialistas em ciências. Microtarefas incluem contratos de avaliação contínua. Um anúncio global pode exigir outro idioma ou ter exclusões locais. O símbolo $ é preservado quando a moeda não é explicitada. O detector automático cobre formatos horários comuns e pode omitir outras unidades. A seleção não estima renda.

## Curadoria diária

1. Reabra cada URL de data/curated.json. Confirme candidatura, residência, requisitos e remuneração. Remova encerradas. Se o acesso falhar, preserve a data e informe a pendência. Não contorne login. Confira também as páginas de destino dos destaques automáticos.
2. Para uma oferta adicional, use name, title, url HTTPS, area (Brasil, Global ou A confirmar), cat (0 técnico, 1 microtarefas, 2 casa), pay (vazio se desconhecido), note, checked em ISO 8601 com fuso, pool verdadeiro para cadastro e rank numérico por prioridade. Domínios novos precisam de revisão da lista HOSTS. Para enriquecer uma oferta automática use patch verdadeiro, url idêntica, title, note e rank. Um patch só aparece enquanto a URL existir no painel. Revise as notas quando o anúncio mudar.
3. Ordene pelos requisitos, elegibilidade, clareza de pagamento e atualidade. Revise se o valor é teto, estimativa, hora trabalhada, mídia aprovada ou entrega. Recompile offline e verifique seleção, links e contagens. Não salve currículos, áudios ou credenciais.

## Estrutura

app/main.py coordena coleta e geração. app/services/catalog.py normaliza e seleciona. data/boards.json armazena a última coleta por painel. web contém os arquivos editáveis da interface. index.html é gerado. Veja [escopo e aceite](PRODUTO.md).
