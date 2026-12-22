import subprocess,glob,os,re,sys
from concurrent.futures import ThreadPoolExecutor
J=[(os.path.basename(f)[:-6]+'_k',f) for f in glob.glob('/home/claude/kosen/*_q.pdf')]+[(os.path.basename(f)[:4]+'本_k',f) for f in glob.glob('/mnt/user-data/uploads/Documents/高専*/*q.pdf')]+[(os.path.basename(f)[:-4],f) for f in glob.glob('/mnt/user-data/uploads/Documents/理科*/私立*.pdf')]
os.environ['OMP_THREAD_LIMIT']='1'
P=[]
for n,f in J:
    o=f'ocr/{n}.txt'
    if os.path.exists(o):continue
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    if len(re.findall('[ぁ-ん]',t))>2000: open(o,'w').write(t);print(n,'text');continue
    if not glob.glob(f'ocr/{n}-*.png'):subprocess.run(['pdftoppm','-r','220','-gray','-png',f,f'ocr/{n}'])
    P+=[(n,g) for g in sorted(glob.glob(f'ocr/{n}-*.png'))]
def go(x):
    n,g=x
    if not os.path.exists(g+'.txt'):subprocess.run(['tesseract',g,g,'-l','jpn'],capture_output=True)
print(len(P),flush=True)
with ThreadPoolExecutor(4) as e:list(e.map(go,P))
for n in sorted({n for n,_ in P}):
    t='\f'.join(open(g+'.txt').read() for g in sorted(glob.glob(f'ocr/{n}-*.png')));open(f'ocr/{n}.txt','w').write(t);print(n,len(re.findall('[ぁ-んァ-ヶ一-龥]',t)))
