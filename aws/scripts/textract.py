import boto3, sys

tx = boto3.client('textract', region_name='us-east-1')
with open(sys.argv[1], 'rb') as f:
    r = tx.analyze_document(Document={'Bytes': f.read()}, FeatureTypes=['FORMS', 'TABLES'])
blocos = {b['Id']: b for b in r['Blocks']}

def filhos(b, tipo):
    return [blocos[i] for rel in b.get('Relationships', []) if rel['Type'] == tipo for i in rel['Ids']]

def texto(b):
    return ' '.join(w['Text'] for w in filhos(b, 'CHILD') if w['BlockType'] == 'WORD')

linhas = [b for b in blocos.values() if b['BlockType'] == 'LINE']
print(f"\n--- 1. Texto puro: {len(linhas)} linhas, confianca minima {min(b['Confidence'] for b in linhas):.1f}%")

print("\n--- 2. Formulario (chave -> valor)")
for b in blocos.values():
    if b['BlockType'] == 'KEY_VALUE_SET' and 'KEY' in b['EntityTypes']:
        valor = ' '.join(texto(v) for v in filhos(b, 'VALUE'))
        print(f"{texto(b):<22} {valor:<32} {b['Confidence']:.1f}%")

print("\n--- 3. Tabela")
for t in (b for b in blocos.values() if b['BlockType'] == 'TABLE'):
    celulas = {(c['RowIndex'], c['ColumnIndex']): texto(c) for c in filhos(t, 'CHILD') if c['BlockType'] == 'CELL'}
    for l in range(1, max(k[0] for k in celulas) + 1):
        print(' | '.join(f"{celulas.get((l, c), ''):<22}" for c in range(1, max(k[1] for k in celulas) + 1)))
