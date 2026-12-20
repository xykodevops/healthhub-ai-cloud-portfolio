# Etapa AWS · Orientações médicas em voz e em outro idioma

A HealthHub passa a converter o texto do médico em áudio, no idioma escolhido, com o Amazon Translate e o Amazon Polly.

## Como funciona

![Arquitetura](../imagens/arquitetura.png)

1. O médico escolhe a paciente e o idioma, escreve a orientação e pede a conversão.
2. A Lambda `textToSpeech` chama o Translate, que detecta o idioma de origem e traduz, e depois o Polly, que devolve um MP3.
3. O arquivo vai para o S3 e o endereço volta para a tela. O médico ouve antes de salvar.
4. A Lambda `createInteraction` grava no DynamoDB o texto original e o endereço do áudio.
5. A paciente abre o prontuário e ouve.

## O que fiz

1. Revisei o código e as configurações dos cinco serviços antes de publicar.
2. Atualizei o runtime de `nodejs18.x` para `nodejs22.x` e testei o empacotamento fora da conta.
3. Fixei o Serverless Framework 3.40.0 em cada serviço.
4. Conferi dois pontos na conta antes do deploy: o bloqueio de acesso público do S3 e os códigos de idioma aceitos pelo Translate.
5. Publiquei os cinco serviços, um por vez, e testei a API por `curl` antes de abrir a interface.
6. Cadastrei um médico e uma paciente fictícios e gerei as duas orientações.
7. Removi tudo e conferi que nada ficou na conta.

## O que deu errado e como resolvi

- **O runtime do projeto já não tinha suporte.** Os cinco serviços usavam Node.js 18. Passei para o 22. O Serverless 3.40 avisa que não conhece esse runtime, mas publica normalmente.
- **A versão do Serverless mudava sozinha.** Um `npm install` em cada serviço trazia o Serverless v4, que exige login, porque o plugin `serverless-webpack` o aceita como dependência. Fixar a versão resolveu.
- **A remoção tem ordem certa.** O `user-service` cria a API que os outros quatro usam. Removendo-o por último, nenhuma stack precisou ser apagada à mão.

Os scripts estão em [`deploy/`](deploy/).

## O que eu mudaria em produção

Esta versão é de laboratório e só recebeu dados fictícios. Antes de qualquer dado real de paciente:

- **Exigir autenticação na API.** O Cognito faz o login, mas as rotas não têm autorizador: hoje a interface separa médico e paciente, a API não.
- **Parar de publicar os áudios.** Os MP3 ficam com leitura pública no S3. O caminho é bucket privado e URL pré-assinada com prazo curto.
- **Reduzir as permissões das Lambdas,** que hoje alcançam todas as tabelas do DynamoDB da conta.
- **Migrar do AWS SDK v2,** que já saiu de suporte, para o v3.
- **Definir o motor de voz.** O código não escolhe um, então o Polly usa o `standard`; o `neural` soa mais natural.

## Laboratório: oito serviços de IA

Testes curtos em Python, um por serviço, para conhecer o comportamento e os limites de cada um. Os recursos temporários são apagados pelo próprio script.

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

- [`deploy/`](deploy/): ajuste de versões e remoção em ordem.
- [`scripts/`](scripts/): um teste por serviço. O Translate aparece em `comprehend.py` e `polly.py`.
- [`amostras/`](amostras/): a ficha fictícia e as duas fotos (CC0, da biblioteca scikit-image).

Para rodar, é preciso Python com `boto3` e credenciais da AWS. As chamadas são cobradas, em geral centavos:

```bash
python scripts/textract.py amostras/ficha-ficticia.png
python scripts/rekognition.py amostras/cafe.jpg amostras/gato.jpg
```

## Evidências

![Medical Records](../imagens/04-01-medical-records.png)

*O prontuário da paciente, com as duas orientações em áudio.*

![AI Speech](../imagens/04-02-ai-speech.png)

*A tela do médico: texto em português, áudio em inglês.*

![Translate](../imagens/04-03-translate.png)

*Translate: duas linhas com defeito na execução antiga, nenhuma depois de corrigir a codificação.*

![Comprehend](../imagens/04-04-comprehend.png)

*Comprehend: idioma e sentimento de cinco frases, e dados pessoais mascarados.*

![Transcribe](../imagens/04-05-transcribe.png)

*Transcribe: o texto falado e o transcrito.*

![Rekognition](../imagens/04-06-rekognition.png)

*Rekognition: objetos, confiança e posição. O sinal `<` do print separa categorias, sem ordem entre elas.*

![Textract](../imagens/04-07-textract.png)

*Textract: campos e tabela da ficha fictícia.*

![Polly](../imagens/04-08-polly.png)

*Polly: as vozes em português e os áudios gerados.*

![Lex](../imagens/04-09-lex.png)

*Lex V2: a conversa completa, os dados na primeira frase e a pergunta fora do assunto.*

![Bedrock](../imagens/04-10-bedrock.png)

*Bedrock: extração de dados, resposta restrita ao texto e corte por limite de tokens.*
