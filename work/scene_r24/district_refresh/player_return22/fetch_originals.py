"""Download exactly the player PNGs in originals.tsv from the project's Git LFS endpoint."""
import argparse
import base64
import csv
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ENDPOINT = 'https://github.com/2017112429yinjiu/chongqingking.git/info/lfs/objects/batch'
MIME = 'application/vnd.git-lfs+json'

def download_manifest():
    with Path(__file__).with_name('originals.tsv').open() as f:
        return {r['sha256']: {'id':r['id'], 'size':int(r['bytes'])} for r in csv.DictReader(f,delimiter='\t')}

def fetch_actions(entries):
    data=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':row['size']} for oid,row in entries.items()]}).encode()
    headers={'Accept':MIME,'Content-Type':MIME,'User-Agent':'git-lfs/3.6.1'}
    for attempt in range(2):
        try:
            with urlopen(Request(ENDPOINT,data=data,headers=headers),timeout=40) as response:
                return json.load(response)['objects']
        except HTTPError as e:
            if attempt or e.code not in (401,403):
                raise RuntimeError(f'GitHub LFS batch HTTP {e.code}') from None
            result=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\npath=2017112429yinjiu/chongqingking.git\n\n',text=True,capture_output=True,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'})
            credential=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
            if not credential.get('password'): raise RuntimeError(f'GitHub LFS batch HTTP {e.code}, no credential available') from None
            basic=(credential.get('username','git')+':'+credential['password']).encode()
            headers['Authorization']='Basic '+base64.b64encode(basic).decode()

def valid(path,oid,size):
    if not path.is_file() or path.stat().st_size!=size:return False
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()==oid

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('directory',type=Path)
    dst=cli.parse_args().directory
    dst.mkdir(parents=True,exist_ok=True)
    entries=download_manifest()
    missing={o:r for o,r in entries.items() if not valid(dst/(r['id']+'.png'),o,r['size'])}
    if not missing:return
    actions=fetch_actions(missing)
    assert {o['oid'] for o in actions}==set(missing)
    def get(obj):
        oid=obj['oid'];r=entries[oid];p=dst/(r['id']+'.png')
        if 'error' in obj:raise RuntimeError(f"{r['id']} GitHub LFS object status {obj['error']['code']}")
        assert obj['size']==r['size']
        action=obj['actions']['download']
        partial=p.with_suffix('.part')
        try:
            with urlopen(Request(action['href'],headers=action.get('header',{})),timeout=80) as response,partial.open('wb') as out:
                for block in iter(lambda:response.read(1024*1024),b''):out.write(block)
            assert valid(partial,oid,r['size']),r['id']
            os.replace(partial,p)
            print(r['id'],r['size'],oid,flush=True)
        except HTTPError as e:raise RuntimeError(f"{r['id']} download HTTP {e.code}") from None
    with ThreadPoolExecutor(max_workers=3) as workers:list(workers.map(get,actions))
if __name__=='__main__':main()
