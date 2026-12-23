import boto3
from botocore.exceptions import ClientError

c = boto3.client('comprehend', region_name='us-east-1')
tr = boto3.client('translate', region_name='us-east-1')

t1 = "Patient Mary Sample, phone 555-0100, email mary@example.com, reports a mild headache."
t2 = "Paciente João Exemplo, telefone 555-1234, email joao@example.com, está com muita dor de cabeça."


def mascarar(texto, entidades):
    # De tras para frente, para as posicoes seguintes nao mudarem
    for e in sorted(entidades, key=lambda e: -e['BeginOffset']):
        texto = texto[:e['BeginOffset']] + '[' + e['Type'] + ']' + texto[e['EndOffset']:]
    return texto


def pii(texto, idioma):
    return c.detect_pii_entities(Text=texto, LanguageCode=idioma)['Entities']


for texto in (t1, t2):
    idioma = c.detect_dominant_language(Text=texto)['Languages'][0]['LanguageCode']
    sentimento = c.detect_sentiment(Text=texto, LanguageCode=idioma)['Sentiment']
    print(f"\n[{idioma} | {sentimento}] {texto}")
    try:
        print("PII direto   :", mascarar(texto, pii(texto, idioma)))
    except ClientError as e:
        # A deteccao de PII aceita ingles e espanhol; em portugues, traduz antes
        print("PII direto   : recusado,", e.response['Error']['Code'])
        en = tr.translate_text(Text=texto, SourceLanguageCode=idioma, TargetLanguageCode='en')['TranslatedText']
        print("PII traduzido:", mascarar(en, pii(en, 'en')))
    ents = c.detect_entities(Text=texto, LanguageCode=idioma)['Entities']
    print("Entidades    :", "; ".join(f"{e['Type']}={e['Text']} ({e['Score']:.2f})" for e in ents))
