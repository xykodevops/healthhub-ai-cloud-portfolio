import boto3

polly = boto3.client('polly', region_name='us-east-1')
tr = boto3.client('translate', region_name='us-east-1')

print("\n--- 1. Vozes pt-BR")
for v in polly.describe_voices(LanguageCode='pt-BR')['Voices']:
    print(f"{v['Id']:<10} {v['Gender']:<8} motores: {', '.join(v['SupportedEngines'])}")

def gerar(arquivo, texto, voz, motor, tipo='text'):
    r = polly.synthesize_speech(Text=texto, TextType=tipo, VoiceId=voz, Engine=motor, OutputFormat='mp3')
    dados = r['AudioStream'].read()
    with open(arquivo, 'wb') as f:
        f.write(dados)
    print(f"{arquivo:<22} {voz}/{motor:<9} {r['RequestCharacters']:>4} caracteres cobrados  {len(dados) / 1024:.0f} KB")

print("\n--- 2. Audios")
frase = "Olá, Maria. Sua consulta é amanhã, às 14 horas. Chegue 15 minutos antes."
gerar('1-standard.mp3', frase, 'Vitoria', 'standard')
gerar('2-neural.mp3', frase, 'Camila', 'neural')
gerar('3-ssml.mp3', '<speak>Olá, Maria.<break time="1s"/> Sua consulta é amanhã, '
      '<prosody rate="slow">às 14 horas.</prosody> Chegue 15 minutos antes.</speak>', 'Camila', 'neural', 'ssml')

print("\n--- 3. Translate + Polly")
en = "Take one tablet every eight hours, after meals. Come back in seven days."
pt = tr.translate_text(Text=en, SourceLanguageCode='en', TargetLanguageCode='pt')['TranslatedText']
print("Ingles   :", en)
print("Portugues:", pt)
gerar('4-traduzido.mp3', pt, 'Camila', 'neural')
