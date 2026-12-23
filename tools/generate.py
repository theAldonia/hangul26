#!/usr/bin/env python3
"""Generate deterministic Keyman rules from modern Hangul tables (no dependencies)."""
from pathlib import Path
import json, string, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; SOURCE=ROOT/'source'; SOURCE.mkdir(exist_ok=True)
C='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
V='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
T=['']+list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
ROWS=['qwertyuiop','asdfghjkl','zxcvbnm']
MAP=dict(zip(''.join(ROWS),'ㄲㅡㅓㄸㅌYㅜㅣㅗㅍㅏㅅㄷㅃㄱㅎㅈㅋㄹㅉㅆㅊㅇㅂㄴㅁ'))
Y=dict(zip('aeou','ㅑㅕㅛㅠ'))
VM=dict(zip(['ㅏㅣ','ㅓㅣ','ㅑㅣ','ㅕㅣ','ㅗㅏ','ㅗㅐ','ㅗㅣ','ㅘㅣ','ㅜㅓ','ㅜㅔ','ㅜㅣ','ㅝㅣ','ㅡㅣ'],'ㅐㅔㅒㅖㅘㅙㅚㅙㅝㅞㅟㅞㅢ'))
TM=dict(zip(['ㄱㅅ','ㄴㅈ','ㄴㅎ','ㄹㄱ','ㄹㅁ','ㄹㅂ','ㄹㅅ','ㄹㅌ','ㄹㅍ','ㄹㅎ','ㅂㅅ'],'ㄳㄵㄶㄺㄻㄼㄽㄾㄿㅀㅄ'))
SPLIT={v:k for k,v in TM.items()}; VB={v:k[0] for k,v in VM.items()}; SIMPLE_V='ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'; SIMPLE=C+SIMPLE_V
PUNCT=[('K_BKQUOTE','`','~'),('K_HYPHEN','-','_'),('K_EQUAL','=','+'),('K_LBRKT','[','{'),('K_RBRKT',']','}'),('K_BKSLASH','\\','|'),('K_COLON',';',':'),('K_QUOTE',"'",'"'),('K_COMMA',',','<'),('K_PERIOD','.','>'),('K_SLASH','/','?')]
NUM=[('K_'+k,k,s) for k,s in zip('1234567890','!@#$%^&*()')]
ASCII=''.join(chr(i) for i in range(32,127))
# A physical Caps Lock selects English lowercase; Shift gives English uppercase.
# Shift + letters in Hangul mode keeps Hangul (all tense consonants are independent).
# Three invisible context markers preserve composition and exact in-session backspace.
A='deadkey(active)'; B='deadkey(boundary)'; S='deadkey(splitCoda)'
def u(c):return f'U+{ord(c):04X}'
def q(s):return ' '.join(u(c) for c in s)
def sy(c,v,t=''):return chr(0xAC00+(C.index(c)*21+V.index(v))*28+T.index(t))
def cod(t):return ''.join(sy(c,v,t) for c in C for v in V)
def vow(v):return ''.join(sy(c,v) for c in C)
def lead(c):return ''.join(sy(c,v) for v in V)
# Stores are split into modest-sized tables. All entries are individual BMP characters.
stores={}; main=[]; comp=[]; back=[]
def st(name, chars):
    assert name not in stores or stores[name]==chars
    stores[name]=chars;return name
def any_(name):return f'any({name})'
def ix(name,n=1):return f'index({name},{n})'
def rule(arr,lhs,rhs):arr.append((lhs,rhs))
for n, chars in [('initials',C),('inputJamo',C+SIMPLE_V),('simpleJamo',SIMPLE),('asciiText',ASCII)]:st(n,chars)
for i,t in enumerate(T):st(f'coda{i}',cod(t))
for i,v in enumerate(V):st(f'vowel{i}',vow(v))
for i,c in enumerate(C):st(f'lead{i}',lead(c))
# Consonant + vowel, then compound vowel, final consonants, final clusters.
for v in SIMPLE_V:rule(comp,f'any(initials) {A} {u(v)}',f'{ix("vowel"+str(V.index(v)))} {A}')
for pair,v in VM.items():
    a,b=pair
    rule(comp,f'{u(a)} {A} {u(b)}',f'{u(v)} {A}')
    rule(comp,f'any(vowel{V.index(a)}) {A} {u(b)}',f'{ix("vowel"+str(V.index(v)))} {A}')
for t in T[1:]:
    if t in C:rule(comp,f'any(coda0) {A} {u(t)}',f'{ix("coda"+str(T.index(t)))} {A}')
for pair,t in TM.items():rule(comp,f'any(coda{T.index(pair[0])}) {A} {u(pair[1])}',f'{ix("coda"+str(T.index(t)))} {A}')
# Move last final to the next onset when followed by a vowel.
for ti,t in enumerate(T[1:],1):
    a,b=(SPLIT[t] if t in SPLIT else ('',t))
    for v in SIMPLE_V:rule(comp,f'any(coda{ti}) {A} {u(v)}',f'{ix("coda"+str(T.index(a)))} {S} {u(sy(b,v))} {A}')
# Start a fresh unit, preserving the earlier unit for in-session undo.
rule(comp,f'{A} any(inputJamo)',f'{B} {ix("inputJamo",2)} {A}')
rule(comp,'any(inputJamo)',f'context {A}')
# Backspace: undo a final split before generic reduction. Same input context
# cannot match two inverse tables: a simple final leaves no coda, a cluster leaves its first component.
for ti,t in enumerate(T[1:],1):
    a,b=(SPLIT[t] if t in SPLIT else ('',t))
    for v in SIMPLE_V:rule(back,f'any(coda{T.index(a)}) {S} {u(sy(b,v))} {A}',f'{ix("coda"+str(ti))} {A}')
for ti,t in enumerate(T[1:],1):
    a=SPLIT[t][0] if t in SPLIT else ''
    rule(back,f'any(coda{ti}) {A}',f'{ix("coda"+str(T.index(a)))} {A}')
for v,a in VB.items():
    rule(back,f'any(vowel{V.index(v)}) {A}',f'{ix("vowel"+str(V.index(a)))} {A}')
    rule(back,f'{u(v)} {A}',f'{u(a)} {A}')
for c in C:
    st(f'leadbasic{C.index(c)}',''.join(sy(c,v) for v in SIMPLE_V))
    rule(back,f'any(leadbasic{C.index(c)}) {A}',f'{u(c)} {A}')
rule(back,f'{B} any(simpleJamo) {A}',A)
rule(back,f'any(simpleJamo) {A}','nul')
rule(back,f'{B} any(asciiText)',A)
# Literal output changes the active marker to a boundary. A native unmatched
# backspace handles existing text and app-managed context.
def literal(key,ch,extra='',cond=''):
    rhs=q(ch)+((' '+extra) if extra else '')
    for ctx,prefix in [(A,B+' '),('', '')]:rule(main,(cond+' '+ctx+' + '+key).strip(),prefix+rhs)
def modekey(key,layer):
    for ctx,prefix in [(A,B+' '),('', '')]:rule(main,(ctx+' + '+key).strip(),prefix+f"set(yPending = '0') layer('{layer}')")
def hk(k,keys):
    for key in keys:
        if k=='y':
            rule(main,f"if(yPending = '1') + {key}","set(yPending = '0') layer('default')")
            rule(main,f'+ {key}',"set(yPending = '1') layer('yglide')")
        elif k in Y:
            rule(main,f"if(yPending = '1') + {key}",f"{u(Y[k])} set(yPending = '0') layer('default') use(compose)")
            rule(main,f'+ {key}',f"{u(MAP[k])} layer('default') use(compose)")
        else:
            rule(main,f"if(yPending = '1') + {key}",f"{u(MAP[k])} layer('yglide') use(compose)")
            rule(main,f'+ {key}',f"{u(MAP[k])} layer('default') use(compose)")
for k in string.ascii_lowercase:
    K=k.upper();hk(k,[f'[NCAPS K_{K}]',f'[SHIFT NCAPS K_{K}]',f'[T_H_{K}]'])
    literal(f'[CAPS K_{K}]',k,"set(yPending = '0')")
    literal(f'[SHIFT CAPS K_{K}]',K,"set(yPending = '0')")
    literal(f'[T_E_{K}]',k,"set(yPending = '0') layer('english')")
    literal(f'[T_U_{K}]',K,"set(yPending = '0') layer('english')")
for key,un,sh in NUM+PUNCT:
    literal(f'[{key}]',un);literal(f'[SHIFT {key}]',sh)
    for ch in (un,sh):
        h=f'[T_H_{ord(ch):04X}]';e=f'[T_E_{ord(ch):04X}]'
        literal(h,ch,"layer('yglide')", "if(yPending = '1')")
        literal(h,ch,"layer('default')")
        literal(e,ch,"layer('english')")
literal('[K_SPACE]',' ')
# Touch Shift is separate from Y; in Korean mode Shift exposes US symbols.
rule(main,'+ [T_H_SHIFT]',"layer('hangulshift')")
rule(main,"if(yPending = '1') + [T_H_UNSHIFT]","layer('yglide')")
rule(main,'+ [T_H_UNSHIFT]',"layer('default')")
rule(main,'+ [T_E_SHIFT]',"layer('englishshift')")
rule(main,'+ [T_E_UNSHIFT]',"layer('english')")
modekey('[T_ENGLISH]','english');modekey('[T_HANGUL]','default')
# Context rules with longest contexts are considered first by Keyman. Put conditional
# rules before their fallback; the generated reference interpreter follows the same order.
for lhs,rhs in back:rule(main,lhs+' + [K_BKSP]',rhs)
# Render Keyman source. For readability all syllable tables use literal UTF-8 strings.
head=['c Aldonia Hangul 26 — generated by tools/generate.py','c Design: Aldonia, 2026. Keyman port, 1.1.0 source preview.','c No external runtime or dictionary.','store(&VERSION) "16.0"','store(&NAME) "Aldonia Hangul 26"','store(&KEYBOARDVERSION) "1.1.0"','store(&TARGETS) "any"','store(&COPYRIGHT) "Copyright (c) 2026 Aldonia"','store(&LAYOUTFILE) "ald_hangul26.keyman-touch-layout"','store(&VISUALKEYBOARD) "ald_hangul26.kvks"','store(yPending) "0"','']
# Explicit CAPS/NCAPS rules are required; do not use automatic casing rules.
for name,chars in stores.items():head.append(f'store({name}) '+(q(chars) if name=='asciiText' else '"'+chars+'"'))
head+=['','begin Unicode > use(main)','','group(main) using keys']
head += [(' $keymanweb: '.strip()+' ' if '[T_' in l else '')+f'{l} > {r}' for l,r in main]
head+=['','group(compose)']+[f'{l} > {r}' for l,r in comp]+['']
(SOURCE/'ald_hangul26.kmn').write_text('\n'.join(head),encoding='utf-8-sig')
# Touch layouts — independent custom virtual keys guarantee distinct layer semantics.
def key(id,text,**kw):return dict(id=id,text=text,**kw)
def lit(c,english):return key(f'T_{"E" if english else "H"}_{ord(c):04X}',c)
def make_layer(name):
    en=name.startswith('english'); shifted=name.endswith('shift'); y=name=='yglide'
    rows=[]
    rows.append([lit(s if shifted else n,en) for _,n,s in NUM])
    for row in ROWS:
        rr=[]
        for k in row:
            if en:rr.append(key(f'T_{"U" if shifted else "E"}_{k.upper()}',k.upper() if shifted else k))
            else:rr.append(key('T_H_'+k.upper(),('Y·' if y else 'Y') if k=='y' else Y.get(k,MAP[k]) if y else MAP[k],hint=k.upper(),**({'sp':2 if y else 8} if k=='y' else {})))
        if row==ROWS[1]:rr[0]['pad']=50
        if row==ROWS[2]:
            rr.insert(0,key('T_'+('E' if en else 'H')+('_UNSHIFT' if shifted else '_SHIFT'),'*Shifted*' if shifted else '*Shift*',sp=2 if shifted else 1,width=150))
            rr.append(key('K_BKSP','*BkSp*',sp=1,width=150))
        rows.append(rr)
    rows.append([lit(s if shifted else n,en) for _,n,s in PUNCT[:8]])
    rows.append([key('K_LOPT','*Menu*',sp=1,width=85),key('T_HANGUL' if en else 'T_ENGLISH','한글' if en else 'ABC',sp=1,width=120),lit('!' if shifted else ',',en),key('K_SPACE','English' if en else '한글',width=280),lit('>' if shifted else '.',en),lit('?' if shifted else '/',en),key('K_ENTER','*Enter*',sp=1,width=120)])
    # Comma and period shifted variants, and all other US punctuation.
    if shifted:rows[-1][2]=lit('<',en)
    return {'id':name,'row':[{'id':i+1,'key':r} for i,r in enumerate(rows)]}
layers=[make_layer(n) for n in ['default','yglide','hangulshift','english','englishshift']]
# displayUnderlying is off because custom IDs are used. Physical key diagram is included separately.
platform={'displayUnderlying':False,'layer':layers}
(SOURCE/'ald_hangul26.keyman-touch-layout').write_text(json.dumps({'phone':platform,'tablet':platform},ensure_ascii=False,indent=2)+'\n')
# Machine-readable rules for independent regression interpreter; not used by Keyman.
(ROOT/'tests'/'rules.json').write_text(json.dumps({'stores':stores,'main':main,'compose':comp,'map':MAP,'Y':Y,'vm':VM,'tm':TM},ensure_ascii=False,indent=1)+'\n')
# package source: kmc builds source files into source/ when individual files are built.
# Build script explicitly writes binaries into build/ (see README).
package=ET.Element('Package'); system=ET.SubElement(package,'System');ET.SubElement(system,'KeymanDeveloperVersion').text='18.0.0.0';ET.SubElement(system,'FileVersion').text='7.0'
opts=ET.SubElement(package,'Options');ET.SubElement(opts,'ReadMeFile').text='readme.htm';ET.SubElement(opts,'WelcomeFile').text='welcome.htm';ET.SubElement(opts,'FollowKeyboardVersion')
start=ET.SubElement(package,'StartMenu');ET.SubElement(start,'Folder');ET.SubElement(start,'Items')
info=ET.SubElement(package,'Info')
for n,v in [('Version','1.1.0'),('Name','Aldonia Hangul 26'),('Copyright','Copyright (c) 2026 Aldonia'),('Description','Phonetic QWERTY Hangul keyboard with dedicated consonants, one-shot Y and English mode.')]:ET.SubElement(info,n,URL='').text=v
files=ET.SubElement(package,'Files')
for f in ['..\\build\\ald_hangul26.kmx','..\\build\\ald_hangul26.js','..\\build\\ald_hangul26.kvk','readme.htm','welcome.htm']:
    el=ET.SubElement(files,'File');ET.SubElement(el,'Name').text=f;ET.SubElement(el,'Description').text=Path(f.replace('\\','/')).name;ET.SubElement(el,'CopyLocation').text='0';ET.SubElement(el,'FileType').text=Path(f).suffix
kb=ET.SubElement(ET.SubElement(package,'Keyboards'),'Keyboard')
for n,v in [('Name','Aldonia Hangul 26'),('ID','ald_hangul26'),('Version','1.1.0')]:ET.SubElement(kb,n).text=v
ET.SubElement(ET.SubElement(kb,'Languages'),'Language',ID='ko').text='Korean'
ET.SubElement(package,'Strings');ET.indent(package);ET.ElementTree(package).write(SOURCE/'ald_hangul26.kps',encoding='utf-8',xml_declaration=True)
print(f'Generated {len(main)} main rules, {len(comp)} composition rules and {len(stores)} stores.')

# Static desktop OSK (Y is a mode switch; runtime dynamic caps are touch-only).
vis=ET.Element('visualkeyboard');hdr=ET.SubElement(vis,'header');ET.SubElement(hdr,'version').text='10.0';ET.SubElement(hdr,'kbdname').text='ald_hangul26';ET.SubElement(hdr,'flags')
enc=ET.SubElement(vis,'encoding',name='unicode',fontname='Arial',fontsize='12')
for sh in (False,True):
    lr=ET.SubElement(enc,'layer',shift='S' if sh else '')
    for k in string.ascii_lowercase:ET.SubElement(lr,'key',vkey='K_'+k.upper()).text=MAP[k]
    for k,a,b in NUM+PUNCT:ET.SubElement(lr,'key',vkey=k).text=b if sh else a
ET.indent(vis);ET.ElementTree(vis).write(SOURCE/'ald_hangul26.kvks',encoding='utf-8',xml_declaration=True)
