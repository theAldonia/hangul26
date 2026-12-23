#!/usr/bin/env python3
"""Interpret the generated KMN subset; does NOT substitute for the real Keyman compiler."""
from pathlib import Path
from collections import defaultdict
import re, json, random, string, subprocess, sys, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'source'
data=json.loads((ROOT/'tests'/'rules.json').read_text()); M=data['map']; Y=data['Y']; VM=data['vm']; TM=data['tm']
C='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; V='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; T=['']+list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
def syll(c,v,t=''):return chr(0xAC00+(C.index(c)*21+V.index(v))*28+T.index(t))
TOK=re.compile(r"(?:any|index|deadkey|if|set|layer|use)\([^)]*\)|U\+[0-9A-F]+|context|nul")
# Parse emitted KMN, rather than testing just the source data/generator.
stores={}; groups=defaultdict(list); group=None
for line in (SRC/'ald_hangul26.kmn').read_text(encoding='utf-8-sig').splitlines():
    line=line.removeprefix('$keymanweb: ')
    if not line or line.startswith('c ') or line.startswith('begin '):continue
    if line.startswith('store('):
        m=re.fullmatch(r'store\(([^)]+)\) (.*)',line); n,vals=m.groups()
        if n.startswith('&') or n=='yPending':continue
        stores[n]=list(vals[1:-1]) if vals.startswith('"') else [chr(int(t[2:],16)) for t in vals.split()]
    elif line.startswith('group('):group=re.match(r'group\(([^)]+)\)',line)[1]
    else:
        lhs,rhs=line.split(' > ',1); km=re.search(r'\+ (\[[^]]+\])$',lhs); key=km[1] if km else None
        ctx=lhs[:km.start()].strip() if km else lhs
        ctx=TOK.findall(ctx); out=TOK.findall(rhs)
        assert ' '.join(ctx)==(lhs[:km.start()].strip() if km else lhs),line
        assert ' '.join(out)==rhs,line
        cond=[x for x in ctx if x.startswith('if(')]; ctx=[x for x in ctx if not x.startswith('if(')]
        groups[group].append((key,cond,ctx,out))
assert stores=={k:list(v) for k,v in data['stores'].items()}
sets={k:set(v) for k,v in stores.items()}; positions={k:{c:i for i,c in enumerate(v)} for k,v in stores.items()}
indexed=defaultdict(list)
for g,rules in groups.items():
    for r in rules:indexed[g,r[0]].append(r)
for r in indexed.values():r.sort(key=lambda r:-len(r[2]))
class Engine:
    def __init__(self):self.buf=[];self.y='0';self.layer='default'
    @property
    def text(self):return ''.join(x for x in self.buf if not x.startswith('deadkey('))
    def apply(self,group,key=None):
        for _,cond,ctx,out in indexed[group,key]:
            if cond and self.y!=re.search(r"'([01])'",cond[0])[1]:continue
            if len(ctx)>len(self.buf):continue
            actual=self.buf[-len(ctx):] if ctx else []; indices={}
            for i,(pat,val) in enumerate(zip(ctx,actual),1):
                if pat.startswith('any('):
                    n=pat[4:-1]
                    if val not in sets[n]:break
                    indices[i]=positions[n][val]
                elif pat.startswith('U+'):
                    if chr(int(pat[2:],16))!=val:break
                elif pat!=val:break
            else:
                if ctx:del self.buf[-len(ctx):]
                for t in out:
                    if t.startswith('U+'):self.buf.append(chr(int(t[2:],16)))
                    elif t.startswith('deadkey('):self.buf.append(t)
                    elif t.startswith('index('):
                        n,i=t[6:-1].split(',');self.buf.append(stores[n][indices[int(i)]])
                    elif t=='context':self.buf.extend(actual)
                    elif t.startswith('set('):self.y=re.search(r"'([01])'",t)[1]
                    elif t.startswith('layer('):self.layer=t[7:-2]
                    elif t.startswith('use('):self.apply(t[4:-1])
                    elif t!='nul':raise AssertionError(t)
                return True
        return False
    def press(self,key):
        if not self.apply('main',key):
            if key=='[K_BKSP]':
                while self.buf and self.buf[-1].startswith('deadkey('):self.buf.pop()
                if self.buf:self.buf.pop()
                while self.buf and self.buf[-1].startswith('deadkey('):self.buf.pop()
            elif key=='[K_ENTER]':self.buf.append('\n')
            else:raise AssertionError('unhandled '+key)
        return self.text
    def type(self,s,touch=False):
        for k in s:
            if k in M:self.press('[T_H_'+k.upper()+']' if touch else '[NCAPS K_'+k.upper()+']')
            elif k==' ':self.press('[K_SPACE]')
            elif k=='\b':self.press('[K_BKSP]')
            elif k in string.digits:self.press('[K_'+k+']')
            else:raise AssertionError(k)
        return self.text
# Independent replay oracle copied from the original HTML's algorithmic behavior.
# Y is not an output token and remains armed through consonants / I / W / literals.
class Oracle:
    def __init__(self):self.tokens=[];self.y=False
    def press(self,k):
        if k=='\b':
            if self.tokens:self.tokens.pop()
        elif k=='y':self.y=not self.y
        elif k in M:
            x=Y[k] if self.y and k in Y else M[k]
            if self.y and k in Y:self.y=False
            self.tokens.append(x)
        else:self.tokens.append(k)
        return self.text
    @property
    def text(self):
        out=[]; c=v=t='';split={v:k for k,v in TM.items()}
        def flush():
            nonlocal c,v,t
            out.append(syll(c,v,t) if c and v else c or v);c=v=t=''
        for x in self.tokens:
            if x in V:
                if t:
                    a,b=split[t] if t in split else ('',t);t=a;flush();c=b;v=x
                elif v:
                    if v+x in VM:v=VM[v+x]
                    else:flush();v=x
                else:v=x
            elif x in C:
                if not c and not v:c=x
                elif c and v and not t and x in T:t=x
                elif t and t+x in TM:t=TM[t+x]
                else:flush();c=x
            else:flush();out.append(x)
        flush();return ''.join(out)
# All modern precomposed Hangul syllables, including every compound medial and final.
inv={v:k for k,v in M.items() if k!='y'}; vp={v:inv[v] for v in V if v in inv};vp.update({v:'y'+k for k,v in Y.items()})
for pair,v in VM.items():
    if v not in vp and all(x in vp for x in pair):vp[v]=''.join(vp[x] for x in pair)
# Keyman and original do not input a pre-built AE token, so use the sequential decomposition.
vp.update({'ㅙ':'oai','ㅞ':'uei'})
assert len(vp)==21
finals={t:inv[t] for t in T[1:] if t in inv};finals['']='';finals.update({v:''.join(inv[x] for x in k) for k,v in TM.items()})
count=0
for c in C:
    for v in V:
        for t in T:
            keys=inv[c]+vp[v]+finals[t]; e=Engine(); got=e.type(keys); exp=syll(c,v,t)
            assert got==exp,(keys,got,exp,e.buf)
            count+=1
print(f'PASS: {count:,} modern Hangul syllables generated from actual KMN rules.')
examples={'vannyevhaseivyo':'안녕하세요','gonnicivoa':'곤니치와','hangwl':'한글','gimci':'김치','gaga':'가가','valga':'알가','yai':'ㅒ','yei':'ㅖ','yaa':'ㅑㅏ','yga':'갸','yia':'ㅣㅑ','yyga':'가','goai':'괘','guei':'궤','gaga\b':'각','valga\b':'앍','gaib\b\b':'가','gag sa':'각 사','gag1\b':'각'}
for s,expected in examples.items():
    got=Engine().type(s);assert got==expected,(s,got,expected)
print(f'PASS: {len(examples)} targeted cases (Y, medial, cluster, resyllabification, backspace).')
# Compare randomized streams with the replay oracle, after every keystroke.
rng=random.Random(26); steps=0
for _ in range(1000):
    e=Engine();o=Oracle()
    for k in rng.choices(string.ascii_lowercase+' 0123456789\b\b\b\b',k=35):
        got=e.type(k); exp=o.press(k);steps+=1
        assert got==exp,(k,got,exp,e.buf,o.tokens)
        assert (e.y=='1')==o.y
print(f'PASS: {steps:,} randomized key events against original replay behavior.')
# Physical and touch English, all printable US symbol keys.
e=Engine(); e.type('ga');e.press('[T_ENGLISH]');assert e.layer=='english';e.press('[T_E_A]');e.press('[T_E_SHIFT]');assert e.layer=='englishshift';e.press('[T_U_B]');assert e.layer=='english';e.press('[T_HANGUL]');assert e.layer=='default';e.type('na',touch=True);assert e.text=='가aB나'
e=Engine()
for k in string.ascii_uppercase:e.press('[CAPS K_'+k+']')
for k in string.ascii_uppercase:e.press('[SHIFT CAPS K_'+k+']')
assert e.text==string.ascii_lowercase+string.ascii_uppercase
num='1234567890';shift='!@#$%^&*()';punct_keys=['BKQUOTE','HYPHEN','EQUAL','LBRKT','RBRKT','BKSLASH','COLON','QUOTE','COMMA','PERIOD','SLASH'];un='`-=[]\\;\',./';sh='~_+{}|:"<>?'
for k,a,b in zip(list(num)+punct_keys,num+un,shift+sh):
    e=Engine();e.press('[K_'+k+']');e.press('[SHIFT K_'+k+']');assert e.text==a+b
    for pre in ('H','E'):
        e=Engine();e.press(f'[T_{pre}_{ord(a):04X}]');e.press(f'[T_{pre}_{ord(b):04X}]');assert e.text==a+b
print('PASS: 52 English letters and 42 US number/punctuation characters, hardware and touch.')
# Y + touch Shift should not consume Y until the next eligible vowel.
e=Engine();e.type('y',touch=True);assert e.layer=='yglide';e.press('[T_H_SHIFT]');assert e.layer=='hangulshift';e.press('[T_H_0021]');assert e.text=='!' and e.layer=='yglide';e.type('ga',touch=True);assert e.text=='!갸' and e.layer=='default'
layout=json.loads((SRC/'ald_hangul26.keyman-touch-layout').read_text())
for platform in layout.values():
    for layer in platform['layer']:
        keys=[k for row in layer['row'] for k in row['key']];assert len({k['id'] for k in keys})==len(keys)
        for k in keys:
            if k['id'].startswith('T_'):assert ('main','['+k['id']+']') in indexed,k
for f in ('ald_hangul26.kps','ald_hangul26.kvks'):ET.parse(SRC/f)
print('PASS: five layers on both phone and tablet; custom keys mapped; KPS/KVKS XML well formed.')
print('NOTE: This is a restricted rule interpreter, NOT a Keyman compiler or device test.')
