# Azure · Cinco laboratórios de IA

Cinco serviços de IA da Azure, cada um num grupo de recursos próprio, criado no plano gratuito (F0) quando existia e apagado no fim. A etapa Azure do projeto (transcrição com o Azure AI Speech) está em [`healthhub/`](../healthhub/).

| Laboratório | O que fiz | O que observei |
|---|---|---|
| Document Intelligence | Modelo próprio de extração de faturas (Template, 5 documentos) | Leu data, número e total da fatura de teste com 80–99% de confiança, mas a quantidade "12,00" virou **1200**: vírgula decimal é ponto de atenção em documentos brasileiros |
| Content Safety | Moderação de texto e imagem no Studio, lista de bloqueio e testes por Python | A severidade depende de dano explícito, não do tema: uma frase sobre tumulto com "força letal" saiu com Violence 0; uma agressão direta, 4 |
| Language | Dados pessoais, idioma, resumo extrativo e abstrativo, resumo de conversa | Reconhece **CPF** (0,85). O resumo extrativo escolheu títulos como frases; o abstrativo escorregou no idioma ("crescimiento") |
| Custom Vision | Classificador de pizza, omelete e hambúrguer com 15 imagens | 100% no treino, mas um **cone de trânsito virou pizza com 89%**: classificação multiclasse sempre escolhe uma das classes, e sem exemplos fora do domínio erra com confiança |
| Azure OpenAI + AI Search | RAG sobre 3 PDFs: trechos, embeddings, índice vetorial, busca híbrida e resposta com fonte | As 6 perguntas certas, cada uma com o arquivo de origem; pergunta fora dos documentos respondida com "não encontrei" |

## O que mudou desde a aula

- **Studios migrando para o AI Foundry.** O Language Studio recusou login com conta pessoal; o Document Intelligence novo não abre o recurso clássico. Os testes do Language foram feitos pelo SDK, e o Document Intelligence pelo Studio clássico.
- **Modelo da aula em descontinuação.** O `gpt-4o-mini` ainda aparecia na lista, mas a implantação falhou (`ServiceModelDeprecating`). Usei o `gpt-4.1-mini`.
- **Sem "Add your data" no Foundry novo.** O playground de chat com dados próprios, usado na aula, não existe mais. Montei o mesmo fluxo em [`scripts/rag_azure.py`](scripts/rag_azure.py), que também deixa cada etapa do RAG visível.
- **Papel com outro nome.** "Cognitive Services User" não aparece mais na busca do IAM; usei "Cognitive Services Data Contributor (Preview)".
- **Rótulos automáticos que quebram o treino.** O auto label do Document Intelligence marcou a mesma área em dois campos, e o treino falhou com "duplicated BoundingBoxes". Mantive só os quatro campos necessários.
- **Recursos criados pela CLI.** O portal mudou demais em relação às aulas; criar e apagar pelo Cloud Shell (`az`) foi mais rápido e reproduzível.

## Arquivos

- [`scripts/content_safety.py`](scripts/content_safety.py): texto analisado por categoria e severidade.
- [`scripts/linguagem.py`](scripts/linguagem.py): dados pessoais, idioma e resumo de conversa.
- [`scripts/resumir.py`](scripts/resumir.py): resumo extrativo e abstrativo do mesmo texto.
- [`scripts/rag_azure.py`](scripts/rag_azure.py): RAG completo com Azure OpenAI (`text-embedding-ada-002` + `gpt-4.1-mini`) e Azure AI Search (índice vetorial com analisador em português, busca híbrida).

Os scripts leem endpoint e chave de variáveis de ambiente. O cabeçalho de cada um mostra como rodar.

## Evidências

![Document Intelligence](imagens/01-docint-teste.png)

*Document Intelligence: a fatura de teste, com os campos extraídos e a quantidade lida como 1200.*

![Content Safety](imagens/02-contentsafety-texto.png)

*Content Safety: texto com erros de grafia ainda bloqueado por violência, e o termo da lista de bloqueio encontrado.*

![Language](imagens/03-language-sdk.png)

*Language: CPF, endereço, e-mail e telefone mascarados; idiomas detectados; resumos e resumo de conversa.*

![Custom Vision](imagens/04-customvision-treino.png)

*Custom Vision: 100% de precisão no treino, com cinco imagens por classe.*

![Cone classificado como pizza](imagens/05-customvision-cone.png)

*O mesmo modelo diante de um cone de trânsito: pizza, 89,3%.*

![RAG com Azure OpenAI](imagens/06-openai-rag.png)

*RAG: 29 trechos indexados, as respostas com a fonte e a pergunta fora do domínio recusada.*
