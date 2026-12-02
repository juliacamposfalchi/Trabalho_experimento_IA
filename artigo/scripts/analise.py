# Uso: a partir da raiz do repositorio, na ordem: analise.py, tabelas.py, figuras.py
# Requer: pandas, numpy, scipy, matplotlib, opencv-python-headless
import re, unicodedata, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
X=Path('.'); R=X/'resultados_40pag'; OUT=Path('artigo/scripts/saida'); OUT.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(R/'resultados_sem_caixa.csv'); man=pd.read_csv(X/'dados/manifest.csv')
T=['Tesseract','docTR','PaddleOCR','EasyOCR']; C=['original','ruido_gaussiano','sal_pimenta','rotacao_5graus','baixa_resolucao']
out={}
print(df.shape, df.columns.tolist())
print('--- dims'); man['mpx']=man.largura_orig*man.altura_orig/1e6
print(man[['largura_orig','altura_orig','caracteres_ref','mpx']].describe().round(2).to_string()); print(man.tipo.value_counts().to_string())
def ic(x,seed=42,n=10000):
    x=np.asarray(x,float); r=np.random.default_rng(seed); i=r.integers(0,len(x),(n,len(x))); return np.percentile(x[i].mean(1),[2.5,97.5])
print('--- media/mediana/dp/IC por ferramenta x condicao')
rows=[]
for t in T:
    for c in C:
        g=df[(df.ferramenta==t)&(df.condicao==c)]
        r=dict(f=t,c=c)
        for m in ['cer','wer','cer_ci','wer_ci']:
            lo,hi=ic(g[m]); r[m]=g[m].mean(); r[m+'_med']=g[m].median(); r[m+'_lo']=lo; r[m+'_hi']=hi
        r['t_med']=g.tempo_s.median(); r['t_mean']=g.tempo_s.mean(); rows.append(r)
S=pd.DataFrame(rows); S.to_csv(OUT/'resumo_recalc.csv',index=False)
pd.set_option('display.width',250)
print(S.round(3).to_string())
print('--- tempo mediano geral'); print(df.groupby('ferramenta').tempo_s.agg(['median','mean','min','max','sum']).round(2).to_string())
print('total h',df.tempo_s.sum()/3600)
d=df.merge(man[['imagem','mpx']],on='imagem'); d['spm']=d.tempo_s/d.mpx
print(d.groupby('ferramenta').spm.median().round(2).to_string())
print(d[d.condicao=='original'].groupby(['tipo','ferramenta']).tempo_s.median().round(2).unstack().to_string())
print('--- CER>1, WER>1'); print(df.assign(c1=df.cer>1,w1=df.wer>1).groupby('ferramenta')[['c1','w1']].sum().to_string())
print('--- vazias')
emp=[]
for _,r in df.iterrows():
    f=R/'hipoteses'/f"{r.ferramenta}__{r.condicao}__{r.imagem[:-4]}.txt"
    emp.append(f.read_text(encoding='utf-8').strip()=='')
df['vazia']=emp
print(df.groupby(['ferramenta','condicao']).vazia.sum().unstack().to_string()); print(df.vazia.sum(), sorted(df[df.vazia].imagem.unique()))
print(df[df.vazia&(df.condicao=='original')][['ferramenta','imagem']].to_string())
print('--- vitorias por pagina (original, menor CER)')
P=df[df.condicao=='original'].pivot(index='imagem',columns='ferramenta',values='cer')
print((P.eq(P.min(1),axis=0)).sum().to_string())
print('--- H1/H2 recalculo')
def tst(a,b,alt):
    dd=a-b; p=wilcoxon(a,b,alternative=alt).pvalue; lo,hi=ic(dd); return p,dd.mean(),dd.median(),lo,hi
res=[]
for m in ['cer','wer','cer_ci','wer_ci']:
    Q=df.pivot_table(index='imagem',columns=['condicao','ferramenta'],values=m)
    for a in ['Tesseract','PaddleOCR']:
        res.append(('H1',m,a+'<EasyOCR')+tst(Q[('original',a)],Q[('original','EasyOCR')],'less'))
    L={f:Q[('rotacao_5graus',f)]-Q[('original',f)] for f in T}
    for a in ['Tesseract','EasyOCR','docTR']:
        res.append(('H2',m,'perda '+a+'>Paddle')+tst(L[a],L['PaddleOCR'],'greater'))
H=pd.DataFrame(res,columns=['h','m','comp','p','media','mediana','lo','hi']); H['p4']=(H.p*4).clip(upper=1)
print(H.to_string())
H.to_csv(OUT/'h_recalc.csv',index=False)
print('--- perda media vs original (CER, WER)')
for m in ['cer','wer']:
    Q=df.pivot_table(index='ferramenta',columns='condicao',values=m); print((Q[C].sub(Q['original'],axis=0)).loc[T].round(3).to_string())
print('--- por tipo, original'); print(df[df.condicao=='original'].groupby(['tipo','ferramenta'])[['cer','wer','cer_ci','wer_ci']].mean().round(3).to_string())
print('--- por tipo e condicao CER'); print(df.pivot_table(index=['tipo','ferramenta'],columns='condicao',values='cer')[C].round(3).to_string())
print('--- acentos')
ac=lambda s: sum(1 for ch in unicodedata.normalize('NFC',s) if ch.lower() in 'áàâãéêíóôõúüç')
ok=df[(df.condicao=='original')].groupby('imagem').vazia.sum(); pages=ok[ok==0].index; print(len(pages))
tot={}
for im in pages:
    s=(X/'dados/referencias'/(im[:-4]+'.txt'))
    if not s.exists(): s=list((X/'dados').rglob(im[:-4]+'.txt'))[0]
    t=s.read_text(encoding='utf-8'); tot.setdefault('ref',[0,0]); tot['ref'][0]+=ac(t); tot['ref'][1]+=len(t)
    for f in T:
        h=(R/'hipoteses'/f"{f}__original__{im[:-4]}.txt").read_text(encoding='utf-8'); tot.setdefault(f,[0,0]); tot[f][0]+=ac(h); tot[f][1]+=len(h)
for k,v in tot.items(): print(k, round(1000*v[0]/v[1],1))
print('--- paginas com CER alto original'); print(P[(P>0.6).any(axis=1)].round(2).merge(man.set_index('imagem')[['largura_orig','altura_orig','tipo']],left_index=True,right_index=True).to_string())
print('--- sessoes'); o=sorted(man.imagem); u=set(o[29:]); d['s']=np.where(d.imagem.isin(u),'ret','ini'); print(d[d.condicao=='original'].groupby(['ferramenta','s']).spm.median().round(2).unstack().to_string())
df.to_csv(OUT/'dados_completos.csv',index=False)
