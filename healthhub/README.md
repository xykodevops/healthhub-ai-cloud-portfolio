# HealthHub · O projeto

Uma aplicação de saúde serverless na AWS (portal de médicos e pacientes) que ganha um serviço de IA por etapa, cada um de uma nuvem diferente.

![Arquitetura da HealthHub](imagens/arquitetura.png)

## As quatro etapas

| Etapa | Serviço de IA | O que o médico faz | O que a paciente vê |
|---|---|---|---|
| AWS | Amazon Translate + Amazon Polly | Escreve uma orientação e escolhe o idioma | A orientação em áudio, traduzida, no prontuário |
| Azure | Azure AI Speech | Envia a gravação da consulta (WAV) | A transcrição no prontuário |
| Google Cloud | Cloud Vision | Envia um raio-X e pede a análise | A imagem com os rótulos e a confiança de cada um |
| RAG | OpenAI (`gpt-4o-mini`) | — | Um assistente que lista os médicos e agenda a consulta |

A base é a mesma nas quatro: frontend em React (Vite), API Gateway, funções Lambda publicadas com o Serverless Framework (uma stack do CloudFormation por serviço), DynamoDB, S3 e Cognito.

## Etapa AWS · orientação em voz e em outro idioma

![Arquitetura da etapa AWS](imagens/arquitetura-etapa-aws.png)

1. O médico escolhe a paciente e o idioma, escreve a orientação e pede a conversão.
2. A Lambda `textToSpeech` chama o Translate, que detecta o idioma de origem e traduz, e depois o Polly, que devolve um MP3.
3. O arquivo vai para o S3. O médico ouve antes de salvar, e a Lambda `createInteraction` grava no DynamoDB o texto e o endereço do áudio.
4. A paciente abre o prontuário e ouve.

![Medical Records](imagens/aws-01-medical-records.png)

*A paciente com duas orientações em áudio: português → inglês e inglês → português.*

![AI Speech](imagens/aws-02-ai-speech.png)

*A tela do médico: texto em português, áudio em inglês.*

## Etapas Azure, Google Cloud e RAG · uma publicação para as três

A versão do projeto com as três etapas tem sete serviços. Uma publicação só serviu para as três evidências.

1. **Preparar** ([`deploy/preparar-backend.sh`](deploy/preparar-backend.sh)): baixa o projeto, troca o runtime `nodejs18.x` por `nodejs22.x`, fixa o Serverless 3.40.0 em cada serviço e lista o que falta configurar. Não publica nada.
2. **Configurar** ([`deploy/configurar-chaves.sh`](deploy/configurar-chaves.sh)): coloca a chave e a região do Azure Speech, a credencial da service account do Google (só com o papel do Cloud Vision) e a chave da OpenAI, sem imprimir nenhuma. Também remove o `ASSISTANT_ID` e a função `runThread()`, da Assistants API, que a OpenAI descontinuou. Confere se o `gpt-4o-mini` ainda existe e, se não existir, usa o `gpt-4.1-mini`.
3. **Publicar:** `npm run deploy`, 7 serviços e 39 funções em cerca de 11 minutos.
4. **Testar** pelo navegador, com túnel SSH e sem abrir porta na EC2: médico e paciente fictícios, um WAV de 8 segundos em português, um raio-X de exemplo e uma conversa com o assistente.
5. **Remover** ([`deploy/remover-backend.sh`](deploy/remover-backend.sh)): esvazia o bucket de áudios e remove os sete serviços, com o `user-service` por último. Depois, confiro que não sobrou stack, bucket nem tabela.

### Azure · transcrição da consulta

![O médico transcrevendo a consulta](imagens/azure-01-medico-transcricao.png)

*O médico envia o WAV, escolhe português e salva no prontuário: "Olá Maria. Sua consulta é amanhã às 14:00, chegue 15 minutos antes." Frase inteira, sem erro.*

### Google Cloud · análise do raio-X

![O médico analisando o raio-X](imagens/gcp-01-medico-raio-x.png)

*O Cloud Vision classifica a imagem como Radiography (93,0%), X-ray (92,8%), Medical imaging (88,7%), Radiology (88,0%) e Medical (78,8%). São rótulos gerais de imagem, não um diagnóstico.*

![O prontuário da paciente](imagens/paciente-medical-records.png)

*O prontuário da paciente: a transcrição da Azure e o raio-X analisado pelo Google, lado a lado.*

### RAG · assistente que agenda consultas

![Virtual Assistant](imagens/rag-01-virtual-assistant.png)

*A paciente pede uma consulta. O assistente consulta os médicos cadastrados, confirma o Dr. David Lee, de Radiologia, e agenda para 24/12/2026 às 15h.*

## O que deu errado e como resolvi

- **O runtime já não tinha suporte.** Todos os serviços usavam Node.js 18. Passei para o 22. O Serverless 3.40 avisa que não conhece esse runtime, mas publica normalmente.
- **A versão do Serverless mudava sozinha.** O `npm install` trazia o Serverless v4, que exige login, porque o plugin `serverless-webpack` o aceita como dependência. Fixar a versão resolveu.
- **Uma API da OpenAI tinha sido descontinuada.** O código ainda trazia a Assistants API. Retirei a função e a variável, como a própria aula passou a orientar, e o assistente seguiu com o Chat Completions.
- **A sessão antiga do navegador.** O frontend guardava o login de um teste anterior, de um banco que já não existia. Bastou sair e cadastrar de novo.
- **A remoção tem ordem certa.** O `user-service` cria a API que os outros usam. Removendo-o por último, nenhuma stack precisou ser apagada à mão.

## O que eu mudaria em produção

Esta versão é de laboratório e só recebeu dados fictícios. Antes de qualquer dado real de paciente:

- **Exigir autenticação na API.** O Cognito faz o login, mas as rotas não têm autorizador: a interface separa médico e paciente, a API não.
- **Tirar as chaves do `serverless.yml`.** Hoje elas viram variável de ambiente em texto. O caminho é o Secrets Manager ou o Parameter Store, lidos pela Lambda.
- **Parar de publicar arquivos.** Os áudios ficam com leitura pública no S3. O caminho é bucket privado e URL pré-assinada com prazo curto.
- **Reduzir as permissões das Lambdas,** que alcançam todas as tabelas do DynamoDB da conta, e migrar do AWS SDK v2, que saiu de suporte, para o v3.
- **Limitar o assistente.** Ele agenda direto, sem confirmação de identidade nem checagem de disponibilidade do médico.
- **Não chamar o raio-X de diagnóstico.** O Cloud Vision dá rótulos genéricos. Análise clínica exige um modelo próprio para imagens médicas, validado.

## Arquivos

- [`deploy/`](deploy/): preparo, chaves e remoção.
- [`imagens/`](imagens/): arquitetura e evidências.
