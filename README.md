# HealthHub · Serviços de IA da AWS, Azure, Google Cloud e OpenAI numa aplicação de saúde

**Artigo:** [HealthHub: quatro serviços de IA, três nuvens e a OpenAI numa aplicação de saúde serverless](https://medium.com/@xyko/healthhub-quatro-servi%C3%A7os-de-ia-tr%C3%AAs-nuvens-e-a-openai-numa-aplica%C3%A7%C3%A3o-de-sa%C3%BAde-serverless-7d61dbaaeb69)

![HealthHub: voz e tradução na AWS, transcrição na Azure, análise de imagem no Google Cloud e assistente com OpenAI](imagens/capa.png)

*AI Cloud case study: one serverless healthcare application on AWS that gains one managed AI service per stage — speech and translation on AWS, transcription on Azure, medical image analysis on Google Cloud and a virtual assistant with OpenAI — plus twenty hands-on labs across the three clouds and the main LLM APIs.*

**Papel:** Cloud AI Engineer · **Stack:** AWS (Lambda, API Gateway, DynamoDB, S3, Cognito, Translate, Polly) · Azure AI (Speech, Document Intelligence, Content Safety, Language, Custom Vision, OpenAI, AI Search) · Google Cloud (Vision, Speech, Dialogflow, AI Applications) · OpenAI · Gemini · Groq · LangChain · Streamlit · Serverless Framework · Node.js · Python

> Publiquei, adaptei e testei uma aplicação de saúde fictícia que ganha um serviço de IA por etapa, cada um de uma nuvem diferente. Em paralelo, fiz os laboratórios de cada nuvem e das APIs de modelos de linguagem. Os cursos e consoles mudaram muito desde a gravação das aulas: parte do trabalho foi achar o caminho atual e registrar o que mudou. Tudo foi criado na minha conta e destruído depois do uso.

## O que está aqui

| Bloco | O que é | Pasta |
|---|---|---|
| **HealthHub** | O projeto: a mesma aplicação serverless com voz e tradução (AWS), transcrição (Azure), análise de raio-X (Google Cloud) e assistente que agenda consultas (OpenAI) | [`healthhub/`](healthhub/) |
| **AWS** | Laboratório com oito serviços de IA: Translate, Comprehend, Transcribe, Rekognition, Textract, Polly, Lex V2 e Bedrock | [`aws/`](aws/) |
| **Azure** | Cinco laboratórios: Document Intelligence, Content Safety, Language, Custom Vision e RAG com Azure OpenAI + AI Search | [`azure/`](azure/) |
| **Google Cloud** | Cinco laboratórios: Text-to-Speech, Speech-to-Text, Dialogflow, AI Applications (busca e chat) e assistente de código | [`gcp/`](gcp/) |
| **RAG e LLMs** | Cinco laboratórios: OpenAI API, LangChain com OpenAI, Gemini e Groq, e uma interface em Streamlit | [`rag/`](rag/) |

## A arquitetura do projeto

![Arquitetura da HealthHub: base serverless na AWS e um serviço de IA por etapa](healthhub/imagens/arquitetura.png)

## Resultados

- **As quatro etapas funcionando no mesmo prontuário:** orientação em áudio traduzido, consulta transcrita, raio-X analisado e consulta agendada pelo assistente.
- **Sete serviços e 39 funções Lambda** publicados em cerca de 11 minutos e removidos no mesmo dia, sem sobras na conta.
- **Projeto de 2024 no ar em 2026:** runtime do Node.js 18 para o 22, versão do Serverless fixada e a Assistants API da OpenAI (descontinuada) retirada do código.
- **Vinte laboratórios em três nuvens e três provedores de LLM**, com os limites e as surpresas de cada serviço anotados.
- **Os modelos das aulas saíram do ar:** `gpt-3.5-turbo`, `gemini-1.5-pro` e `llama3-70b` foram trocados pelos atuais, e o motivo de cada troca está registrado.

## Evidências

| O que mostra | Print |
|---|---|
| O prontuário da paciente com a transcrição (Azure) e o raio-X analisado (Google Cloud) | ![Medical Records](healthhub/imagens/paciente-medical-records.png) |
| O assistente virtual agendando uma consulta (OpenAI) | ![Virtual Assistant](healthhub/imagens/rag-01-virtual-assistant.png) |

Os demais prints estão no README de cada bloco.

## Como trabalhei

- **Revisar antes de publicar.** Li o código e as configurações antes de cada deploy; foi assim que runtime vencido, versão de ferramenta e API descontinuada apareceram sem custo na conta.
- **Chaves fora do repositório.** As chaves de Azure, Google e OpenAI ficaram num diretório local com permissão restrita e foram para a estação de trabalho só durante o teste. Nenhuma aparece aqui.
- **Aviso antes de gastar.** Recursos pagos (Azure OpenAI, AI Search, AI Applications) só foram criados com o preço conferido e apagados no mesmo dia.
- **Quando a tela trava, a API resolve.** Onde o console mudou ou falhou, criei e apaguei recursos pela CLI (`az`, `gcloud`) ou pela API REST do serviço.
- **Com um agente de IA como par.** Usei o Claude para ler as aulas, revisar o código e escrever os scripts. Eu executei cada passo nas minhas contas e conferi os resultados.

## O que eu aprendi

- Serviço gerenciado de IA resolve rápido o caso comum. O trabalho está nas bordas: idioma não aceito, vírgula decimal, termo em inglês no meio do português, objeto fora do domínio.
- Material de curso de IA envelhece em meses: modelos são descontinuados, consoles mudam de nome e de lugar. Saber ler a documentação atual vale mais do que o passo a passo.
- Busca não é RAG: devolver o documento certo é diferente de redigir a resposta citando a fonte.
- Em saúde, o ponto crítico não é o modelo, é quem pode ver o resultado. Os limites desta versão estão em [O que eu mudaria em produção](healthhub/#o-que-eu-mudaria-em-produção).

## Sobre o código

O código da aplicação é do curso e não está neste repositório. Aqui estão o estudo de caso, os scripts de preparo, chaves e remoção, os scripts dos laboratórios (escritos ou adaptados por mim, com os modelos atuais) e as evidências.

---

Construído na prática durante o Bootcamp AI Cloud (The Cloud Bootcamp).

**Portfólio completo:** [Cloud, DevOps e Agentes de IA](https://medium.com/@xyko/portf%C3%B3lio-cloud-devops-e-agentes-de-ia-5ae8948780c5) — todos os projetos, com artigos e repositórios.

**Francisco Corrêa (Xyko)** · [LinkedIn](https://www.linkedin.com/in/francisco-corr%C3%AAa) · [Medium](https://medium.com/@xyko) · [GitHub](https://github.com/xykodevops)
