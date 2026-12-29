# outs.py YYMMDD : proposal for O (the files of a booklet) from its headings in wID/txt.out -> wID/outs.json. Always read it against the headings before use
import sys,re,json,unicodedata
K=sys.argv[1]; L=[]
for l in open(f'w{K}/txt.out',encoding='utf8',errors='replace'):
    m=re.match(r'(\d+) (\d+) (\d+) (\d+) (\w+) (\S) (.*)',l)
    if m: L.append((int(m[1]),int(m[2]),int(m[3]),int(m[4]),m[5],m[6],m[7]))
z=lambda t:''.join(c for c in unicodedata.normalize('NFD',t) if not unicodedata.combining(c)).upper().replace(' ','')
import pymupdf; last=pymupdf.open(open(f'w{K}/pdfpath.txt',encoding='utf8').read().strip()).page_count; S=[('01 Εξώφυλλο',1,0)]; lit=False; seen=set(); amen=False
def add(n,p,y,off=20):
    if S[-1][0]==n: return
    S.append((n,p,0 if y<=100 else y-off)); seen.add(n[:2])
for p,y,x,sz,k,c,t in L:
    u=z(t); T=k=='title'; R=c=='R'
    if 'ΕΙΣΤΟΝΟΡΘΡΟΝ' in u: add('05 Εξάψαλμος',p,y)
    elif p<=2 and u.startswith('ΑΚΟΛΟΥΘΙΑ') or p==3 and '05' not in seen: add('05 Εξάψαλμος',p,0)
    elif u.startswith('ΠΛΗΡΩΘΕΝΤΟΣΤΟΥΕΞ') : add('10 Θεός Κύριος και απολυτίκιο αναστάσιμο',p,y)
    elif T and u.startswith('ΑΠΟΛΥΤΙΚΙ') and not lit: '10' in seen or add('10 Θεός Κύριος και απολυτίκιο αναστάσιμο',p,y)
    elif S[-1][0][:2]=='10' and re.match('(ΚΑΙΝΥΝ|ΔΟΞΑΠΑΤΡΙ).*(ΠΡΟΕΟΡΤ|ΤΟΥΑΓΙΟΥ|ΤΩΝΑΓΙ|ΤΗΣΕΟΡΤ|ΤΡΙΩΔ|ΤΟΥ)',u): add(('13 Απολυτίκιο ' if 'ΟΡΤ' in u or 'ΤΡΙΩΔ' in u else '12 Απολυτίκιο αγίου')+('προεορτίου' if 'ΠΡΟΕ' in u else 'εορτής' if 'ΟΡΤ' in u else 'Τριωδίου' if 'ΤΡΙΩΔ' in u else ''),p,y)
    elif T and u.startswith('ΚΑΘΙΣΜΑΤ') and not lit: add('15 Καθίσματα',p,y)
    elif T and u.startswith('ΕΥΛΟΓΗΤΑΡΙ'): add('20 Ευλογητάρια',p,y)
    elif T and (u.startswith('ΥΠΑΚΟΗ') or u.startswith('ΑΝΑΒΑΘΜ')): add('25 Υπακοή και αναβαθμοί',p,y)
    elif T and u.startswith('ΗΤΑΞΙΣ'): add('30 Τάξη εωθινού Ευαγγελίου',p,y)
    elif T and u.startswith('ΚΑΝΟΝ'): add('35 Κανόνες',p,y)
    elif u.startswith('ΣΥΝΑΞΑΡΙΟΝ') and '40' not in seen and p>30: add('40 Μηνολόγιο',p,y)
    elif T and u.startswith('ΚΑΤΑΒΑΣΙ') and '45' not in seen: add('45 Καταβασίες',p,y)
    elif T and u.startswith('ΕΞΑΠΟΣΤΕΙΛ'): add('50 Εξαποστειλάρια',p,y)
    elif T and u.startswith('ΑΙΝΟΙ'): add('55 Αίνοι',p,y)
    elif T and re.match('(ΕΩΘΙΝΟΝ|ΔΟΞΑΣΤΙΚΟΝ)',u): '60' in seen or add('60 Δοξαστικό',p,y)
    elif not lit and '55' in seen and (T and u.startswith('ΥΠΕΡΕΥΛΟΓ') or T and u.startswith('ΚΑΙΝΥΝ') and '60' in seen): add('65 Υπερευλογημένη και Δοξολογία',p,y)
    elif T and u.startswith('ΔΟΞΟΛΟΓΙΑ') and not lit: '65 ' in ''.join(s[0]+' ' for s in S) or add('65 Δοξολογία',p,y)
    elif 'ΕΙΣΤΗΝΛΕΙΤΟΥΡΓΙΑΝ' in u: lit=True; add('-- επικεφαλίδα',p,y)
    elif not lit and '55' in seen and 'ΕΥΛΟΓΗΜΕΝΗΗΒΑΣΙΛΕΙΑ' in u: lit=True; add('68 Έναρξη Λειτουργίας',p,y-27)      # Easter time: no title for the Liturgy
    elif T and lit and u.startswith('ΚΥΡΙΕΕΛΕ') and '70' not in seen: add('70 Κύριε ελέησον',p,y)
    elif T and lit and u.startswith('ΑΝΤΙΦΩΝΑ'): add('75 Αντίφωνα και Εισοδικό',p,y)
    elif T and lit and u.startswith('ΑΠΟΛΥΤΙΚΙ'): add('80 Απολυτίκιο αναστάσιμο',p,y)
    elif lit and R and '80' in seen and '87' not in seen and k=='text' and re.match('(ΠΡΟΕΟΡΤΙΟΝ|ΤΗΣΕΟΡΤΗΣ)',u): add('81 Απολυτίκιο '+('προεορτίου' if 'ΠΡΟ' in u else 'εορτής'),p,y)
    elif lit and R and '80' in seen and '87' not in seen and re.match('ΤΟΥΑΓΙΟΥ|ΤΩΝΑΓΙ|ΤΗΣΑΓΙ|ΤΟΥΜΑΡΤ|ΤΟΥΟΣΙ|ΤΩΝΜΑΡΤ|ΤΩΝΑΠΟΣΤ|ΤΟΥΑΠΟΣΤ|ΤΟΥΠΡΟΦ|ΤΟΥΙΕΡΑΡ|ΤΗΣΟΣΙ|ΤΗΣΜΑΡΤ|ΤΩΝΠΑΤΕΡ',u): add('82 Απολυτίκιο αγίου',p,y)
    elif lit and R and '80' in seen and '87' not in seen and re.search('ΚΟΝΤΑΚΙΟΝ',u): add('85 Κοντάκιο',p,y)
    elif T and lit and re.match('ΤΡΙΣΑΓΙΟΝ|ΔΥΝΑΜΙΣ|ΟΣΟΙ',u) and '87' not in seen: add('87 Τρισάγιον',p,y)
    elif T and lit and u.startswith('ΑΠΟΣΤΟΛΟΣ'): add('-- Απόστολος',p,y)
    elif T and lit and u.startswith('ΧΕΡΟΥΒΙΚ'): '90' in seen or add('90 Χερουβικό',p,y)
    elif T and lit and u.startswith('ΛΕΙΤΟΥΡΓΙΚΑ'): '92' in seen or add('92 Λειτουργικά',p,y)
    elif lit and R and '92' in seen and re.match('ΜΕΓΑΛΥΝΑΡΙ|ΑΝΤΙΤΟΥΑΞΙΟΝ|ΕΠΙΣΟΙ',u): add('93 Μεγαλυνάριο',p,y)
    elif lit and R and '92' in seen and u.startswith('ΚΟΙΝΩΝΙΚΟΝ'): '94' in seen or add('94 Κοινωνικό',p,y)
    elif T and lit and 'ΑΠΟΛΥΣΕΩΣ' in u: add('96 Ύμνοι απολύσεως',p,y)
    elif u.startswith('ΠΑΡΑΡΤΗΜΑ') or T and u.startswith('ΤΥΠΙΚΑ'): '99' in seen or add('99 Παράρτημα',p,y)
O=[]
for i,(n,p,y) in enumerate(S):
    if i+1<len(S): q,b=S[i+1][1:]; q,b=(q-1,709) if b==0 and q>p else (q,b)
    else: q,b=last,709
    O.append([n,p,y,q,b])
json.dump(O,open(f'w{K}/outs.json','w',encoding='utf8'),ensure_ascii=False)
for o in O: print(*o,sep=' | ')
