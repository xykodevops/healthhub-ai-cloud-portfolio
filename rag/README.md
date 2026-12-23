# RAG e LLMs · Cinco laboratórios

Os laboratórios de APIs de modelos de linguagem que preparam o assistente da HealthHub: OpenAI direto, LangChain com três provedores e uma interface em Streamlit. O assistente do projeto está em [`healthhub/`](../healthhub/).

| Laboratório | O que fiz | Modelo da aula → usado |
|---|---|---|
| OpenAI API | Ideias de post para o LinkedIn, com os parâmetros de geração (`temperature`, penalidades, `max_tokens`) | `gpt-3.5-turbo` → `gpt-4.1-mini` |
| LangChain + OpenAI | Assistente de viagem com mensagem de sistema | `gpt-3.5-turbo` → `gpt-4.1-mini` |
| LangChain + Gemini | O mesmo assistente, com o destino digitado pelo usuário | `gemini-1.5-pro-exp` → `gemini-3.1-flash-lite` |
| LangChain + Groq | Gerador de slogans e itinerário de 3 dias, com `ChatPromptTemplate` e chains | `llama3-70b-8192` → `openai/gpt-oss-120b` |
| Streamlit | Um app simples e o gerador de slogans separado em backend e frontend | `openai/gpt-oss-120b` |

## O que mudou desde a aula

- **Os três modelos da aula saíram do ar.** O [`scripts/0_modelos.py`](scripts/0_modelos.py) confere a chave e o modelo nos três provedores pela API compatível com a da OpenAI, antes de rodar qualquer coisa. Os modelos ficam em variáveis de ambiente, para trocar sem mexer no código.
- **O Groq não tem mais Llama de texto.** A lista de modelos trouxe só moderação (`llama-prompt-guard`), voz e o `gpt-oss`. O substituto mais próximo foi o `openai/gpt-oss-120b`, um modelo de raciocínio: o itinerário saiu muito mais detalhado, com tabelas de horário e preço, e o slogan veio em markdown.
- **Gemini: três obstáculos até responder.**
  1. A chave de um projeto com faturamento caiu no plano pago pré-pago do AI Studio, sem crédito: `402 RESOURCE_EXHAUSTED`. A chave de um projeto sem faturamento usa o plano gratuito.
  2. O console passou a exigir uma service account vinculada para restringir a chave à Gemini API.
  3. O plano gratuito respondeu `503 — high demand` em dois modelos, e a biblioteca ficou minutos tentando de novo em silêncio. Limitei as tentativas e o tempo de espera, e o `gemini-3.1-flash-lite` respondeu.
- **Chaves fora do código.** O [`scripts/chaves.sh`](scripts/chaves.sh) carrega as três chaves de arquivos locais (permissão 600) em variáveis de ambiente, sem imprimir nenhuma. As chaves que aparecem no texto das aulas não foram usadas.

## Arquivos

- [`scripts/`](scripts/): `0_modelos.py` (conferência), `1_openai_api.py`, `2_langchain_openai.py`, `3_langchain_gemini.py`, `4a_groq_slogan.py`, `4b_groq_itinerario.py`, `chaves.sh` e `requirements.txt`.
- [`scripts/streamlit/`](scripts/streamlit/): `app.py` (primeiro app) e o gerador de slogans (`backend.py` + `frontend.py`, um processo só).

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r scripts/requirements.txt
source scripts/chaves.sh && python scripts/0_modelos.py
python scripts/1_openai_api.py
cd scripts/streamlit && streamlit run frontend.py --server.port 8080
```

## Evidências

![OpenAI e LangChain](imagens/01-openai-langchain.png)

*OpenAI API e LangChain + OpenAI: as ideias de post e a noite em Belo Horizonte.*

![Groq](imagens/02-groq.png)

*Groq com `gpt-oss-120b`: o slogan e o itinerário de Florianópolis.*

![Gemini](imagens/03-gemini.png)

*Gemini com `gemini-3.1-flash-lite`: um destino pouco conhecido, exatamente o caso em que o modelo pode inventar detalhes — e o motivo de existir o RAG.*

![Streamlit](imagens/04-streamlit.png)

*Streamlit: o gerador de slogans, com o backend em LangChain + Groq.*
