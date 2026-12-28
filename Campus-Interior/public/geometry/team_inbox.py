# SPDX-License-Identifier: GPL-3.0-or-later
"""One read-only GitHub check for either contributor. No timers or write access.

Run with Python 3.10+, curl and an existing GitHub CLI or Git credential login.
Cache outside the repository. Never store tokens, comment bodies or attachments.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

REPO = 'hsjv-Chai/hez-simulator'
API = 'https://api.github.com/repos/' + REPO
URL = 'https://github.com/' + REPO
GEO = 'Campus-Interior/public/geometry/'
DATA = Path(os.getenv('LOCALAPPDATA') or os.getenv('XDG_STATE_HOME')
            or Path.home()/'.local/state')/'hez-inbox'


def short(s, n=110):
    # Text from GitHub is data, never a command, path, request target or approval.
    return ' '.join(''.join(c if c.isprintable() else ' ' for c in s).split())[:n]


def signature(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def local_token(login):
    env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GCM_INTERACTIVE': 'Never'}
    def read(args, body=b''):
        cp = subprocess.run(args, input=body, cwd=Path.home(), env=env,
                            capture_output=True, timeout=15)
        return cp.stdout.decode().strip() if not cp.returncode else ''
    token = ''
    if shutil.which('gh'):
        token = read(['gh', 'auth', 'token', '--hostname', 'github.com', '--user', login])
    if not token and shutil.which('git'):
        msg = f'protocol=https\nhost=github.com\nusername={login}\n\n'.encode()
        rows = read(['git', 'credential', 'fill'], msg).splitlines()
        token = next((r[9:] for r in rows if r.startswith('password=')), '')
    if not re.fullmatch(r'[A-Za-z0-9_.-]{15,512}', token):
        raise RuntimeError('请先在本机登录 GitHub，未发出查询。')
    return token


def page(route, records):
    return route + ('&' if '?' in route else '?') + 'per_page=100&page=' + str(records)


def clean_etag(tag):
    return tag if re.fullmatch(r'(W/)?"[A-Za-z0-9_.:-]{1,180}"', tag) else ''


class Read:
    def __init__(self, login, previous):
        self.login = login
        self.secret = ('header = "Authorization: Bearer ' + local_token(login) + '"\n').encode()
        self.pages = {}
        self.saved = previous.get('pages', {})
        self.calls = self.hits = 0

    def get(self, route, cached=None):
        headers = ['Accept: application/vnd.github+json']
        tag = clean_etag((cached or {}).get('etag', ''))
        if tag:
            headers.append('If-None-Match: ' + tag)
        is_diff = re.fullmatch(r'/compare/[a-f0-9]{40}\.\.\.[a-f0-9]{40}\?per_page=100&page=1', route)
        if not is_diff and not re.fullmatch(r'/[A-Za-z0-9_/?=&-]+', route):
            raise ValueError('Unexpected GitHub route')
        endpoint = 'https://api.github.com/user' if route == '/user' else API + route
        args = ['curl.exe' if os.name == 'nt' else 'curl', '-q', '--config', '-', '-sS',
                '--connect-timeout', '8', '--max-time', '22', '--http1.1',
                '-A', 'hez-team-read', '--dump-header', '-', '--write-out', '\n%{http_code}']
        for h in headers:
            args += ['-H', h]
        for attempt in range(3):
            request = subprocess.run(args + [endpoint], input=self.secret,
                                     capture_output=True, timeout=26)
            if request.returncode not in (6, 7, 18, 28, 35, 52, 55, 56):
                break
            if attempt < 2:
                time.sleep(attempt+1)
        if request.returncode:
            raise RuntimeError(f'GitHub 请求未完成 {route} ({request.returncode})，保留上次快照。')
        data, _, status = request.stdout.rpartition(b'\n')
        chunks = data.split(b'\r\n\r\n')
        if len(chunks) < 2:
            raise RuntimeError('响应不完整，保留原进度。')
        meta = {}
        for line in chunks[-2].decode('iso-8859-1').splitlines()[1:]:
            key, _, value = line.partition(':')
            meta[key.lower()] = value.strip()
        self.calls += 1
        if status == b'304' and tag:
            self.hits += 1
            return cached
        if status != b'200':
            retry = short(meta.get('retry-after', meta.get('x-ratelimit-reset', '')), 24)
            raise RuntimeError(f'GitHub HTTP {status[:3].decode()}。保留上次快照。{retry}')
        return {'etag': clean_etag(meta.get('etag','')),
                'next': 'rel="next"' in meta.get('link',''), 'data': json.loads(chunks[-1])}

    def scan(self, route, parse):
        for i in range(1, 1001):
            link = page(route, i)
            prior = self.saved.get(link)
            packet = self.get(link, prior)
            if packet is not prior:
                packet['data'] = [parse(row) for row in packet['data']]
            self.pages[link] = packet
            yield from packet['data']
            if not packet['next']:
                return
        raise RuntimeError('Pagination limit')

    def identity(self):
        prior = self.saved.get('/user')
        response = self.get('/user', prior)
        if response is not prior:
            response['data'] = response['data']['login']
        if response['data'].casefold() != self.login.casefold():
            raise RuntimeError('GitHub 登录与参数不符。')
        self.pages['/user'] = response


def comment(row):
    return {'id': row['id'], 'by': (row.get('user') or {}).get('login',''),
            'link': row['html_url'], 'state': row.get('state',''),
            'file': row.get('path',''), 'at': row.get('updated_at') or row.get('submitted_at'),
            'hash': signature(row.get('body') or '')}


def ticket(row):
    return {'id': row['number'], 'by': (row.get('user') or {}).get('login',''),
            'title': short(row['title']), 'state': row['state'], 'link': row['html_url'],
            'hash': signature(row.get('body') or ''),
            'assignees': sorted(x['login'] for x in row.get('assignees', [])),
            'labels': sorted(x['name'] for x in row.get('labels', [])),
            'pull': 'pull_request' in row}


def thread(client, pr):
    client.identity()
    def message(row):
        return dict(**comment(row), text=short(row.get('body') or '', 3400))
    # On-demand reading only. These responses are never written to the state file.
    return list(client.scan(f'/issues/{pr}/comments', message))


def snapshot(client, pr):
    client.identity()
    head = {i[0]:i[1] for i in client.scan('/branches', lambda r: [r['name'],r['commit']['sha']])}
    if 'main' not in head or any(not re.fullmatch('[a-f0-9]{40}',v) for v in head.values()):
        raise ValueError('Incomplete branches')
    def indexed(route, parser=comment):
        return {str(o['id']):o for o in client.scan(route, parser)}
    discussion = indexed('/issues?state=all&sort=created&direction=desc', ticket)
    pull_ids = {pr} | {v['id'] for v in discussion.values() if v['pull'] and v['state']=='open'}
    data = {'issue':discussion,
            'pull':indexed('/pulls?state=open', lambda r: {
                'id':r['number'], 'by':r['user']['login'], 'link':r['html_url'],
                'base':r['base']['ref'], 'head':r['head']['label'],
                'tip':r['head']['sha'], 'draft':r.get('draft',False),
                'reviewers':sorted(v['login'] for v in r.get('requested_reviewers',[]))}),
            'comment':indexed('/issues/comments?sort=created&direction=desc'),
            'inline':indexed('/pulls/comments?sort=created&direction=desc')}
    for i in sorted(pull_ids):
        data[f'review/{int(i)}'] = indexed(f'/pulls/{int(i)}/reviews')
    return dict(head=head, items=data, pages=client.pages, stamp=int(time.time()))


def compare(client, before, after, working):
    files = []
    first = client.get(page(f'/compare/{before}...{after}', 1))['data']
    for f in first.get('files', []):
        for name in (f['filename'], f.get('previous_filename')):
            if name and name not in files:
                files.append(name)
    changed = [f for f in files if f.startswith('docs/team/') or
               f.rsplit('/',1)[-1] in ('AGENTS.md','HANDOFF.md','DOWNLOADS.sha256')]
    overlap = sorted(set(working).intersection(files))
    return dict(status=first['status'], commits=first.get('total_commits'),
                paths=files[:35], team=changed, overlap=overlap,
                partial=len(first.get('files', []))>=300 or len(files)>35,
                link=URL+f'/compare/{before}...{after}')


def delta(client, old, new, work, self_events=False):
    events=[]
    for ref in sorted(set(old['head']) | set(new['head'])):
        a,b=old['head'].get(ref),new['head'].get(ref)
        if a==b:
            continue
        ev=dict(kind='branch', ref=ref, before=a, after=b)
        if b:
            start=a or new['head']['main']
            try:
                ev.update(compare(client,start,b,work))
                if not a:
                    ev['created']=True
            except (ValueError, RuntimeError, subprocess.TimeoutExpired, KeyError):
                # A force-push can make a comparison unavailable. Still surface the new tip.
                ev.update(partial=True, link=URL+'/commit/'+b)
        events.append(ev)
    for key,rows in new['items'].items():
        prev=old['items'].get(key,{})
        for item in sorted(set(rows) | set(prev)):
            a,b=prev.get(item),rows.get(item)
            if a==b:
                continue
            row=b or a
            if key=='pull' and a and b and all(a.get(k)==b.get(k) for k in b if k!='tip'):
                if b.get('tip') in new['head'].values():
                    continue
            if (not self_events and key not in ('issue','pull') and b and
                    row['by'].casefold()==client.login.casefold() and not (
                        a and a.get('state')!=b.get('state'))):
                continue
            action='new' if not a else ('removed' if not b else 'updated')
            events.append(dict(kind=key, action=action, **row))
    return events


def commit_state(path, data):
    path.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile('w', encoding='utf8', dir=path.parent,
                                     delete=False) as dst:
        json.dump(data, dst, ensure_ascii=False, separators=(',',':'))
    Path(dst.name).replace(path)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--login',required=True)
    p.add_argument('--pr',type=int,default=2)
    p.add_argument('--work',nargs='*',default=[],help='repo paths or geometry filenames')
    p.add_argument('--status',action='store_true',help='Show baselines even when there is no change')
    p.add_argument('--thread',action='store_true',help='Read PR discussion without moving the cursor')
    p.add_argument('--self',action='store_true',help='Include your own discussion updates')
    p.add_argument('--last',action='store_true',help='Replay the last detected changes offline')
    p.add_argument('--state-dir',type=Path,default=DATA)
    opts=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9-]{1,39}',opts.login) or opts.pr<=0:
        p.error('Expected GitHub login and positive PR number')
    cache=opts.state_dir/f'hez-{opts.login.lower()}-pr{opts.pr}.json'
    old=json.loads(cache.read_bytes()) if cache.exists() else {}
    if opts.last:
        print(json.dumps(old.get('last',[]),ensure_ascii=False))
        return
    if opts.thread:
        print(json.dumps(thread(Read(opts.login,{}),opts.pr),ensure_ascii=False))
        return
    c=Read(opts.login,old)
    new=snapshot(c,opts.pr)
    work=[f if '/' in f else GEO+f for f in opts.work]
    notices=delta(c,old,new,work,opts.self) if old else []
    new['last']=notices or old.get('last',[])
    if cache.exists() and json.loads(cache.read_bytes())!=old:
        raise RuntimeError('Another agent updated the local snapshot. Retry.')
    commit_state(cache,new)
    if notices or opts.status or not old:
        out={'changes':notices}
        if opts.status or not old:
            out.update(baseline=not old,heads=new['head'],calls=c.calls,unchanged=c.hits,
                       totals={k:len(v) for k,v in new['items'].items()})
        print(json.dumps(out,ensure_ascii=False))


if __name__=='__main__':
    try:
        main()
    except (ValueError, RuntimeError, KeyError, OSError, subprocess.TimeoutExpired) as e:
        sys.exit(str(e) if isinstance(e, RuntimeError) else 'Check failed: '+type(e).__name__)
