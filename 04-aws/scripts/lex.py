import boto3, json, time, uuid

R, LOC = 'us-east-1', 'pt_BR'
iam = boto3.client('iam')
lex = boto3.client('lexv2-models', region_name=R)
rt = boto3.client('lexv2-runtime', region_name=R)
nome = f"tcb-revisao-lex-{uuid.uuid4().hex[:8]}"
bot = None

def msg(t):
    return {'messageGroups': [{'message': {'plainTextMessage': {'value': t}}}], 'maxRetries': 2}

def falar(sessao, texto):
    r = rt.recognize_text(botId=bot, botAliasId='TSTALIASID', localeId=LOC, sessionId=sessao, text=texto)
    i = r['sessionState']['intent']
    slots = {k: v['value'].get('interpretedValue') for k, v in (i.get('slots') or {}).items() if v}
    print(f"Paciente: {texto}")
    for m in r.get('messages', []):
        print(f"Bot     : {m['content']}")
    print(f"          [{i['name']} | {i['state']} | {slots}]")

trust = {'Version': '2012-10-17', 'Statement': [{'Effect': 'Allow', 'Principal': {'Service': 'lexv2.amazonaws.com'}, 'Action': 'sts:AssumeRole'}]}
arn = iam.create_role(RoleName=nome, AssumeRolePolicyDocument=json.dumps(trust))['Role']['Arn']
try:
    time.sleep(10)
    bot = lex.create_bot(botName=nome, roleArn=arn, dataPrivacy={'childDirected': False}, idleSessionTTLInSeconds=300)['botId']
    lex.get_waiter('bot_available').wait(botId=bot)
    base = dict(botId=bot, botVersion='DRAFT', localeId=LOC)
    lex.create_bot_locale(**base, nluIntentConfidenceThreshold=0.4)
    lex.get_waiter('bot_locale_created').wait(**base)

    tipo = lex.create_slot_type(**base, slotTypeName='TipoEspecialidade',
        valueSelectionSetting={'resolutionStrategy': 'TopResolution'},
        slotTypeValues=[{'sampleValue': {'value': v}, 'synonyms': [{'value': s}]} for v, s in
                        (('Cardiologia', 'cardiologista'), ('Neurologia', 'neurologista'), ('Pediatria', 'pediatra'))])['slotTypeId']
    intent = lex.create_intent(**base, intentName='AgendarConsulta')['intentId']
    ids = [lex.create_slot(**base, intentId=intent, slotName=n, slotTypeId=t,
                           valueElicitationSetting={'slotConstraint': 'Required', 'promptSpecification': msg(p)})['slotId']
           for n, t, p in (('Especialidade', tipo, 'Qual especialidade?'), ('Data', 'AMAZON.Date', 'Para qual dia?'))]
    lex.update_intent(**base, intentId=intent, intentName='AgendarConsulta',
        sampleUtterances=[{'utterance': u} for u in ('quero marcar uma consulta', 'agendar consulta', 'preciso de um {Especialidade}',
                                                     'quero marcar {Especialidade} para {Data}')],
        slotPriorities=[{'priority': n + 1, 'slotId': s} for n, s in enumerate(ids)],
        intentConfirmationSetting={'promptSpecification': msg('Confirma {Especialidade} em {Data}?')})
    lex.build_bot_locale(**base)
    lex.get_waiter('bot_locale_built').wait(**base)
    print("Bot criado e compilado")

    print("\n--- 1. Conversa completa")
    for t in ('quero marcar uma consulta', 'cardiologista', 'amanhã', 'sim'):
        falar('s1', t)
    print("\n--- 2. Dados ja na primeira frase")
    falar('s2', 'quero marcar neurologista para sexta-feira')
    print("\n--- 3. Fora do assunto")
    falar('s3', 'qual a cotação do dólar?')
finally:
    for rotulo, apagar in (('bot', lambda: bot and lex.delete_bot(botId=bot, skipResourceInUseCheck=True)),
                           ('role', lambda: iam.delete_role(RoleName=nome))):
        try:
            apagar()
            print(f"Limpeza: {rotulo} {nome} apagado")
        except Exception as e:
            print(f"ATENCAO, apagar a mao: {rotulo} {nome}: {e}")
