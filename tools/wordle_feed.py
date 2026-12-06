#!/usr/bin/env python3
"""Keeps wordle.json up to date with today's Wordle answer and the next two days, read from the New York Times' own answer service.
It runs on GitHub (.github/workflows/wordle-feed.yml) because a web page can't ask the Times directly; the game reads wordle.json from this site instead."""
import json,os,re,sys,urllib.request,datetime
from zoneinfo import ZoneInfo
BASE=os.environ.get('WORDLE_BASE','https://www.nytimes.com/svc/wordle/v2/')
OUT=os.environ.get('WORDLE_OUT','wordle.json')
TZ=os.environ.get('WORDLE_TZ','America/Chicago')
def get(day):
    req=urllib.request.Request(BASE+day+'.json',headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as r: j=json.load(r)
    w=str(j.get('solution','')).lower()
    return w if re.fullmatch('[a-z]{5}',w) else None
def main():
    today=datetime.datetime.now(ZoneInfo(TZ)).date()
    old_text=open(OUT).read() if os.path.exists(OUT) else ''
    try: words=dict(json.loads(old_text).get('words',{}))
    except Exception: words={}
    words={k:v for k,v in words.items() if re.fullmatch(r'\d{4}-\d\d-\d\d',k) and re.fullmatch('[a-z]{5}',str(v)) and k>=str(today-datetime.timedelta(days=3))}
    for k in range(-1,3):
        day=str(today+datetime.timedelta(days=k))
        try:
            w=get(day)
            if w: words[day]=w
            else: print('no usable answer for',day)
        except Exception as e: print('could not read',day,'-',e)
    text=json.dumps({'words':dict(sorted(words.items()))},indent=1)+'\n'
    if text!=old_text:
        open(OUT,'w').write(text); print('updated',OUT,sorted(words))
    else: print('no change',sorted(words))
    if str(today) not in words: print('today ('+str(today)+') is missing'); sys.exit(1)
main()
