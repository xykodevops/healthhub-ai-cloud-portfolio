# AWS · Laboratório com oito serviços de IA

Testes curtos em Python, um por serviço, para conhecer o comportamento e os limites de cada um. Os recursos temporários são apagados pelo próprio script. A etapa AWS do projeto (Translate + Polly na HealthHub) está em [`healthhub/`](../healthhub/).

| Serviço | O que testei | O que observei |
|---|---|---|
| Translate | Um guia técnico do inglês para o português | Texto com codificação corrompida gera sujeira na tradução: o defeito estava no arquivo, não no serviço |
| Comprehend | Idioma, sentimento, entidades e dados pessoais | A detecção de dados pessoais recusou português; o contorno foi traduzir antes |
| Transcribe | Um áudio em português gerado pelo Polly | 94,1% de confiança média; todas as palavras certas |
| Rekognition | Duas fotos, com objetos e posições | `Parents` é uma lista de categorias, não uma hierarquia em ordem |
| Textract | Uma ficha médica fictícia com campos e tabela | Leu todos os campos; os alinhados também vieram como tabela, em duplicidade |
| Polly | Vozes, motores e SSML | As marcações SSML não contam como caracteres cobrados |
| Lex V2 | Um bot de agendamento criado por código | Com uma única intenção, o bot aceitou uma pergunta fora do assunto |
| Bedrock | Extração em JSON e resposta restrita ao texto | Admitiu que a dose não constava, mas ignorou a instrução de não usar markdown |

## Arquivos

- [`scripts/`](scripts/): um teste por serviço. O Translate aparece em `comprehend.py` e `polly.py`.
- [`amostras/`](amostras/): a ficha fictícia e as duas fotos (CC0, da biblioteca scikit-image).

Para rodar, é preciso Python com `boto3` e credenciais da AWS. As chamadas são cobradas, em geral centavos:

```bash
python scripts/textract.py amostras/ficha-ficticia.png
python scripts/rekognition.py amostras/cafe.jpg amostras/gato.jpg
```

## Evidências

![Translate](imagens/01-translate.png)

*Translate: duas linhas com defeito na execução antiga, nenhuma depois de corrigir a codificação.*

![Comprehend](imagens/02-comprehend.png)

*Comprehend: idioma e sentimento de cinco frases, e dados pessoais mascarados.*

![Transcribe](imagens/03-transcribe.png)

*Transcribe: o texto falado e o transcrito.*

![Rekognition](imagens/04-rekognition.png)

*Rekognition: objetos, confiança e posição. O sinal `<` do print separa categorias, sem ordem entre elas.*

![Textract](imagens/05-textract.png)

*Textract: campos e tabela da ficha fictícia.*

![Polly](imagens/06-polly.png)

*Polly: as vozes em português e os áudios gerados.*

![Lex](imagens/07-lex.png)

*Lex V2: a conversa completa, os dados na primeira frase e a pergunta fora do assunto.*

![Bedrock](imagens/08-bedrock.png)

*Bedrock: extração de dados, resposta restrita ao texto e corte por limite de tokens.*
