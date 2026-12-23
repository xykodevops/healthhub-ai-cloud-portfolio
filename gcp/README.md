# Google Cloud · Cinco laboratórios de IA

Cinco serviços de IA do Google Cloud, todos num projeto pessoal e apagados no fim. A etapa Google Cloud do projeto (análise de raio-X com o Cloud Vision) está em [`healthhub/`](../healthhub/).

| Laboratório | O que fiz | O que observei |
|---|---|---|
| Text-to-Speech | App Flask de uma página: texto ou SSML → MP3 com voz WaveNet em português | Funciona bem; a tela de síntese do console, usada na aula, foi removida |
| Speech-to-Text | Transcrevi o próprio MP3 gerado no laboratório anterior (ida e volta), pelo console e pela API v2 | Português perfeito, mas termos em inglês falharam: "The Cloud Bootcamp" virou **"declau de boticão"**. A confiança por palavra apontou exatamente esses trechos (0,18 a 0,20) |
| Dialogflow ES | Agente de pedido de pizza com entidades, intenções e o widget Messenger | Pedido simples funciona; **duas pizzas numa frase** não: a anotação automática em português marca "pizzas" como lugar e "gentileza" como pessoa |
| AI Applications (antigo Agent Builder) | Busca num site, busca em 3 PDFs num bucket e chat com respostas geradas | Site e PDFs indexados e encontrados; o chat com LLM ficou configurado e não ativou (ver abaixo) |
| Assistente de código | Uma aplicação gerada por agente e depois redesenhada em Material Design | O agente criou um app de 1.084 linhas em 41 segundos para um pedido de "app simples" |

## O que mudou desde a aula

- **Console de síntese de voz removido.** O próprio console aponta para o Vertex Media Studio. Fiz a síntese pela API, num app Flask de um arquivo.
- **Speech-to-Text já na API v2.** A V1 da aula não aparece mais no console. A adaptação de frases (dicas como "The Cloud Bootcamp") foi aceita sem erro e ignorada pelo modelo `long`.
- **Gemini Code Assist gratuito descontinuado no VS Code.** A extensão avisa que o plano individual migrou para o Antigravity; no editor do Cloud Shell só aparecem as edições pagas. Fiz o laboratório com a extensão **Google Antigravity**, no plano gratuito.
- **"Agent Builder" virou "AI Applications".** Duas surpresas:
  - O assistente de criação de data store a partir do Cloud Storage travou em "Missing required permissions: storage.objects.get", mesmo com as permissões dadas. Criei o data store e importei os PDFs pela **API Discovery Engine** (`curl`), e o console passou a enxergá-lo.
  - O chat (respostas geradas e perguntas de seguimento) exige a edição Enterprise e o complemento de LLM. Liguei os dois pela tela e confirmei pela API, mas por mais de 15 minutos o Gemini respondeu `400 FAILED_PRECONDITION — Large Language Model add-on is enabled`. Ficou registrado como configurado e sem efeito.
- **Busca não é RAG.** Sem o complemento de LLM, o app devolve o PDF certo e um trecho, mas não redige a resposta. O RAG feito na Azure, com o mesmo material, redigia a resposta e citava a fonte.

## Arquivos

- [`scripts/text_to_speech.py`](scripts/text_to_speech.py): app Flask (um arquivo) com escolha de voz e SSML.
- [`scripts/speech_to_text.py`](scripts/speech_to_text.py): transcrição em lote pela API v2, com confiança por palavra e teste de adaptação de frases.

## Evidências

![Text-to-Speech](imagens/01-tts-app.png)

*Text-to-Speech: o app de uma página, com a voz WaveNet em português.*

![Speech-to-Text no console](imagens/02-stt-console.png)

*Speech-to-Text no console (API v2, modelo long): "Hands ou uma" e "declau de boticão".*

![Speech-to-Text pela API](imagens/03-stt-python.png)

*A mesma transcrição pela API, com as palavras de baixa confiança listadas.*

![Dialogflow](imagens/04-dialogflow-parametros.png)

*Dialogflow: a intenção certa, mas a quantidade num parâmetro errado e as anotações automáticas (lugar, pessoa) atrapalhando.*

![Busca em PDFs](imagens/05-busca-pdfs.png)

*AI Applications: três perguntas, os três PDFs certos.*

![Busca no site](imagens/06-busca-site.png)

*AI Applications: o site indexado, 38 resultados para "bootcamp AI Cloud".*

![Antigravity](imagens/07-antigravity.png)

*O app gerado pelo agente, depois do pedido de Material Design.*
