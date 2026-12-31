# wkleja modele GLB (base64) do index.html i kopiuje je do models/
import base64,sys,os,re,shutil
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))+'/'; W=os.path.dirname(os.path.abspath(__file__))+'/out/'; s=open(R+'index.html').read(); os.makedirs(R+'models',exist_ok=True)
have=dict(re.findall(r'<script type="text/glb" id="glb-(\w+)">([^<]*)</script>',s))
for k in sys.argv[1:]: have[k]=base64.b64encode(open(W+k+'.glb','rb').read()).decode(); shutil.copy(W+k+'.glb',R+'models/'+k+'.glb')
b='<!--MODELE-->\n'+''.join(f'<script type="text/glb" id="glb-{k}">{v}</script>\n' for k,v in have.items())+'<!--/MODELE-->'
s=re.sub(r'<!--MODELE-->.*?<!--/MODELE-->',lambda m:b,s,flags=re.S) if '<!--MODELE-->' in s else s.replace('<script type="importmap">',b+'\n<script type="importmap">',1)
open(R+'index.html','w').write(s); print({k:len(v)//1024 for k,v in have.items()},len(s)//1024,'KB')
