import boto3
from botocore.exceptions import ClientError

rt = boto3.client('bedrock-runtime', region_name='us-east-1')
MODELOS = ['us.amazon.nova-2-lite-v1:0', 'us.amazon.nova-lite-v1:0', 'us.amazon.nova-micro-v1:0']
total = {'inputTokens': 0, 'outputTokens': 0}

def perguntar(modelo, sistema, texto, maximo=300, temperatura=0.0):
    r = rt.converse(modelId=modelo, system=[{'text': sistema}],
                    messages=[{'role': 'user', 'content': [{'text': texto}]}],
                    inferenceConfig={'maxTokens': maximo, 'temperature': temperatura})
    for k in total:
        total[k] += r['usage'][k]
    saida = ''.join(c.get('text', '') for c in r['output']['message']['content']).strip()
    return saida, r['stopReason']

modelo = None
for m in MODELOS:
    try:
        perguntar(m, 'Responda só: ok', 'teste', 10)
        modelo = m
        break
    except ClientError as e:
        print(f"{m}: {e.response['Error']['Code']}: {e.response['Error']['Message'][:150]}")
if not modelo:
    raise SystemExit("Nenhum modelo respondeu")
print("Modelo:", modelo)

fala = ("Bom dia, doutora. Estou com dor de cabeça há três dias e tomei dipirona ontem à noite. "
        "A dor piora quando fico muito tempo no computador.")
print("Fala  :", fala)

print("\n--- 1. Extrair dados em JSON")
s, _ = perguntar(modelo, 'Extraia os dados da fala do paciente. Responda só com JSON, sem markdown, com as chaves '
                 'queixa, duracao, medicamento, piora_com. Use null se a informação não aparecer.', fala)
print(s)

print("\n--- 2. Responder só com o que está no texto")
regra = ('Responda em uma frase, usando apenas o texto fornecido. '
         'Se a resposta não estiver nele, diga exatamente: "Não consta no texto."')
for p in ('Quando o paciente tomou o remédio?', 'Qual foi a dose da dipirona?'):
    s, _ = perguntar(modelo, regra, f'Texto: {fala}\n\nPergunta: {p}')
    print(f"P: {p}\nR: {s}")

print("\n--- 3. Limite de tokens")
s, motivo = perguntar(modelo, 'Você é um redator.', 'Explique em 3 parágrafos o que é um prontuário eletrônico.', 30)
print(f"{s}\nstopReason: {motivo}")

print(f"\nTokens no total: {total['inputTokens']} de entrada, {total['outputTokens']} de saida")
