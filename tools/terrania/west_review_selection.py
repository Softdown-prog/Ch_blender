"""Seleciona somente aprovações novas do push; não executa ou aprova renders."""
import argparse
import json
import os
import subprocess
from pathlib import Path

ALLOWED={'basalt-golem','cliff-draconid','summit-griffin','magma-salamander'}


def select_reviews(repo,before,head):
    repo=Path(repo)
    try:
        subprocess.run(['git','cat-file','-e',before+'^{commit}'],cwd=repo,
                       check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as error:
        raise ValueError('Commit anterior indisponível; buscar o SHA exato, sem adivinhar a base') from error
    names=subprocess.check_output(['git','diff','--diff-filter=A','--name-only',before,head,'--',
        'tools/terrania/reviews/west/*.approval.json'],cwd=repo,text=True).splitlines()
    assets=[]
    for name in names:
        review=json.loads(subprocess.check_output(['git','show',head+':'+name],cwd=repo,text=True))
        asset=review.get('assetId')
        if (asset not in ALLOWED or review.get('proxyReviewed') is not True or
                type(review.get('proxyRunId')) is not int or
                not isinstance(review.get('reviewer'),str) or not review['reviewer'].strip()):
            raise ValueError('Aprovação inválida: '+name)
        assets.append({'asset':asset,'approval':name,'run':review['proxyRunId']})
    if len({item['asset'] for item in assets})!=len(assets):
        raise ValueError('Aprovação duplicada para a mesma espécie')
    return assets


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before',required=True)
    parser.add_argument('--head',required=True)
    args=parser.parse_args()
    assets=select_reviews(Path.cwd(),args.before,args.head)
    encoded=json.dumps(assets,separators=(',',':'))
    with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf8') as output:
        output.write('assets='+encoded+'\n')
    print('CH_WEST_NEW_APPROVALS='+encoded)
