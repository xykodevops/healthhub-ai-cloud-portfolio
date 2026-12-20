import boto3, sys

rk = boto3.client('rekognition', region_name='us-east-1')

def analisar(foto, minimo=80):
    with open(foto, 'rb') as f:
        r = rk.detect_labels(Image={'Bytes': f.read()}, MaxLabels=10, MinConfidence=minimo)
    print(f"\n--- {foto} (confianca minima {minimo}%)")
    for l in r['Labels']:
        pais = ', '.join(p['Name'] for p in l['Parents']) or '-'
        print(f"{l['Name']:<18} {l['Confidence']:5.1f}%  objetos: {len(l['Instances'])}  categoria: {pais}")
        for i in l['Instances']:
            b = i['BoundingBox']
            print(f"    caixa: esquerda {b['Left']:.0%}, topo {b['Top']:.0%}, largura {b['Width']:.0%}, altura {b['Height']:.0%}")

for foto in sys.argv[1:]:
    analisar(foto)
