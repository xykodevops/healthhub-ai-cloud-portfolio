import boto3, json, time, uuid
from difflib import SequenceMatcher

R = 'us-east-1'
s3, polly, tr = (boto3.client(x, region_name=R) for x in ('s3', 'polly', 'transcribe'))
sufixo = uuid.uuid4().hex[:8]
bucket = job = f"tcb-revisao-transcribe-{sufixo}"
texto = ("Bom dia, doutora. Estou com dor de cabeça há três dias e tomei dipirona ontem à noite. "
         "A dor piora quando fico muito tempo no computador.")

s3.create_bucket(Bucket=bucket)
try:
    audio = polly.synthesize_speech(Text=texto, OutputFormat='mp3', VoiceId='Camila', Engine='neural')
    s3.put_object(Bucket=bucket, Key='consulta.mp3', Body=audio['AudioStream'].read())
    tr.start_transcription_job(TranscriptionJobName=job, LanguageCode='pt-BR', MediaFormat='mp3',
                               Media={'MediaFileUri': f's3://{bucket}/consulta.mp3'}, OutputBucketName=bucket)
    inicio = time.time()
    while True:
        j = tr.get_transcription_job(TranscriptionJobName=job)['TranscriptionJob']
        if j['TranscriptionJobStatus'] in ('COMPLETED', 'FAILED') or time.time() - inicio > 300:
            break
        time.sleep(5)
    print(f"Job: {j['TranscriptionJobStatus']} em {time.time() - inicio:.0f}s")
    if j['TranscriptionJobStatus'] == 'COMPLETED':
        res = json.loads(s3.get_object(Bucket=bucket, Key=f'{job}.json')['Body'].read())['results']
        saida = res['transcripts'][0]['transcript']
        conf = [float(i['alternatives'][0]['confidence']) for i in res['items'] if i['type'] == 'pronunciation']
        print("Falado     :", texto)
        print("Transcrito :", saida)
        print(f"Confianca media: {sum(conf) / len(conf):.1%} | Semelhanca com o original: {SequenceMatcher(None, texto, saida).ratio():.1%}")
    else:
        print("Motivo:", j.get('FailureReason', 'tempo esgotado'))
finally:
    for o in s3.list_objects_v2(Bucket=bucket).get('Contents', []):
        s3.delete_object(Bucket=bucket, Key=o['Key'])
    s3.delete_bucket(Bucket=bucket)
    try:
        tr.delete_transcription_job(TranscriptionJobName=job)
        print("Limpeza: bucket e job apagados")
    except Exception as e:
        print("Limpeza: bucket apagado; job nao:", e)
