# HealthHub · Serviços de IA em uma aplicação de saúde serverless

![HealthHub: do texto do médico à voz para o paciente](imagens/capa.png)

*AI Cloud case study: adding managed AI services to a serverless healthcare application. The AWS stage turns clinical instructions into speech in another language with Amazon Translate and Amazon Polly, on API Gateway, Lambda, DynamoDB, S3 and Cognito.*

**Papel:** Cloud AI Engineer · **Stack:** AWS · Lambda · API Gateway · DynamoDB · S3 · Cognito · Translate · Polly · Serverless Framework · Node.js · Python

> Publiquei, adaptei e testei uma aplicação de saúde fictícia que ganha um serviço de IA por etapa. Na etapa da AWS, o médico escreve uma orientação, escolhe um idioma e o paciente a ouve traduzida no próprio prontuário. Tudo criado do zero na minha conta e destruído depois do uso.

## O problema

A **HealthHub** é um portal em que médicos registram orientações e pacientes as consultam. Uma orientação escrita só ajuda quem consegue ler, e no idioma em que foi escrita.

O desafio era tornar essa informação acessível por voz e em mais de um idioma, sem treinar nem hospedar modelos próprios.

## A arquitetura

![Arquitetura da HealthHub na AWS: gerar, salvar e ouvir o áudio](imagens/arquitetura.png)

- **Gerar:** uma Lambda recebe o texto, traduz com o Translate, gera a voz com o Polly e grava o MP3 no S3.
- **Salvar:** depois que o médico confirma, outra Lambda grava no DynamoDB o texto original e o endereço do áudio.
- **Ouvir:** o paciente abre o prontuário e o navegador toca o arquivo direto do S3.

## O que eu fiz

| Etapa | Entrega | Pasta |
|---|---|---|
| Base | A aplicação serverless: cadastro, login, pacientes, médicos e consultas | — |
| AWS | Orientação médica em voz e em outro idioma (Translate + Polly), mais um laboratório com oito serviços de IA | [`04-aws/`](04-aws/) |
| Azure | Transcrição de áudio com o Azure Speech | em andamento |
| Google Cloud | Análise de imagens com o Cloud Vision | em andamento |
| RAG | Assistente virtual com a OpenAI | em andamento |

> **Status (20/12/2026):** base e AWS concluídas.

## Resultados

- **Os dois sentidos funcionando:** texto em português com áudio em inglês, e texto em inglês com áudio em português, os dois no prontuário da paciente de teste.
- **5 serviços e 27 funções Lambda** publicados em cerca de 10 minutos e removidos em poucos minutos, sem sobras na conta.
- **Projeto de 2024 no ar em 2026:** runtime atualizado do Node.js 18 para o 22 e versão do Serverless fixada, sem mexer no código da aplicação.
- **Oito serviços de IA testados** com dados fictícios, com os limites de cada um anotados.

## Evidências

Prints do trabalho real, recortados para não mostrar conta, IPs nem endereços. Pacientes, médicos e documentos são fictícios.

| O que mostra | Print |
|---|---|
| A paciente com duas orientações em áudio | ![Medical Records](imagens/04-01-medical-records.png) |
| O médico convertendo um texto em voz | ![AI Speech](imagens/04-02-ai-speech.png) |

Os demais prints estão no [README da etapa AWS](04-aws/).

## Como trabalhei

- **Revisar antes de publicar.** Li o código e as configurações antes do deploy; foi assim que os dois bloqueios de versão apareceram sem custo na conta.
- **Nada exposto além do necessário.** A interface rodou em uma EC2 e foi acessada por túnel SSH, sem abrir a porta para a internet.
- **Tudo destruído no fim,** com uma conferência de stacks, buckets, funções, tabelas, usuários, APIs e logs.
- **Com um agente de IA como par.** Usei o Claude para revisar o código e escrever os scripts. Eu executei cada passo na minha conta e conferi os resultados.

## O que eu aprendi

- Um serviço gerenciado de IA resolve rápido o caso comum. O trabalho está nas bordas: idioma não aceito, pergunta fora do assunto, formato que não vem como pedido.
- Projeto parado envelhece: runtime e dependências precisam de versão fixada e de revisão.
- Em saúde, o ponto crítico não é o modelo, é quem pode ver o resultado. Os limites desta versão estão em [O que eu mudaria em produção](04-aws/#o-que-eu-mudaria-em-produção).

## Sobre o código

O código da aplicação é do curso e não está neste repositório. Aqui estão o estudo de caso, os scripts de ajuste e remoção, os testes dos serviços de IA e as evidências.

---

Construído na prática durante o Bootcamp AI Cloud (The Cloud Bootcamp).

**Portfólio completo:** [Cloud, DevOps e Agentes de IA](https://medium.com/@xyko/portf%C3%B3lio-cloud-devops-e-agentes-de-ia-5ae8948780c5) — todos os projetos, com artigos e repositórios.

**Francisco Corrêa (Xyko)** · [LinkedIn](https://www.linkedin.com/in/francisco-corr%C3%AAa) · [Medium](https://medium.com/@xyko) · [GitHub](https://github.com/xykodevops)
