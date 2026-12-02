# Uso: a partir da raiz do repositorio, na ordem: analise.py, tabelas.py, figuras.py
# Requer: pandas, numpy, scipy, matplotlib, opencv-python-headless
import pandas as pd, numpy as np
O='artigo/tabelas/'; D='artigo/scripts/saida/'
S=pd.read_csv(D+'resumo_recalc.csv'); H=pd.read_csv(D+'h_recalc.csv'); df=pd.read_csv(D+'dados_completos.csv')
IC=pd.read_csv('resultados_40pag/ic_bootstrap.csv'); man=pd.read_csv('dados/manifest.csv'); man['mpx']=man.largura_orig*man.altura_orig/1e6
T=['Tesseract','docTR','PaddleOCR','EasyOCR']; C=['original','ruido_gaussiano','sal_pimenta','rotacao_5graus','baixa_resolucao']
f=lambda v,n=3:('$-$' if round(v,n)<0 else '')+(f'{abs(v):.{n}f}').replace('.',',')
def ici(t,c,m):
    r=IC[(IC.ferramenta==t)&(IC.condicao==c)&(IC.metrica==m)].iloc[0]; return r.media,r.ic95_inf,r.ic95_sup
M=lambda v:f'{int(v):,}'.replace(',','.')
def w(n,s): open(O+n,'w').write(s); print('==',n); print(s)
# original
L=[]
for t in T:
    a=ici(t,'original','cer'); b=ici(t,'original','wer'); s=S[(S.f==t)&(S.c=='original')].iloc[0]
    L.append(f"{t} & {f(a[0])} & [{f(a[1])}; {f(a[2])}] & {f(s.cer_med)} & {f(b[0])} & [{f(b[1])}; {f(b[2])}] & {f(s.wer_med)} \\\\")
w('original.tex','\n'.join(L))
for m in ['cer','wer']:
    L=[]
    for t in T:
        cells=[]
        for c in C:
            a=ici(t,c,m); cells.append(f"\\makecell{{{f(a[0])}\\\\{{\\footnotesize[{f(a[1])}; {f(a[2])}]}}}}")
        L.append(t+' & '+' & '.join(cells)+' \\\\')
    w(m+'_cond.tex','\n'.join(L))
def p(v): return '$<$ 0,001' if v<0.001 else f(v)
N={'Tesseract<EasyOCR':'Tesseract $<$ EasyOCR','PaddleOCR<EasyOCR':'PaddleOCR $<$ EasyOCR','perda Tesseract>Paddle':'$\\Delta$ Tesseract $>$ $\\Delta$ PaddleOCR','perda EasyOCR>Paddle':'$\\Delta$ EasyOCR $>$ $\\Delta$ PaddleOCR'}
L=[]
for h in ['H1','H2']:
    for m,ml in [('cer','CER'),('wer','WER'),('cer_ci','CER sem caixa'),('wer_ci','WER sem caixa')]:
        for _,r in H[(H.h==h)&(H.m==m)&(H.comp.isin(N))].iterrows():
            L.append(f"{ml} & {N[r.comp]} & {f(r.media)} & {f(r.mediana)} & [{f(r.lo)}; {f(r.hi)}] & {p(r.p4)} \\\\")
    L.append('\\midrule')
i=L.index('\\midrule'); K=lambda X:'\n'.join(l for l in X if 'sem caixa' not in l); w('hipoteses_h1.tex',K(L[:i])); w('hipoteses_h2.tex',K(L[i+1:-1]))
CL={'original':'Original','ruido_gaussiano':'Ruído gaussiano','sal_pimenta':'Sal e pimenta','rotacao_5graus':'Rotação de 5 graus','baixa_resolucao':'Baixa resolução'}
d=df.merge(man[['imagem','mpx']],on='imagem'); d['spm']=d.tempo_s/d.mpx
L=[]
for t in T:
    g=d[d.ferramenta==t]; o=g[g.condicao=='original']
    L.append(f"{t} & {f(o.tempo_s.median(),1)} & {f(g.tempo_s.median(),1)} & {f(g.tempo_s.quantile(.25),1)} a {f(g.tempo_s.quantile(.75),1)} & {f(g.tempo_s.max(),1)} & {f(g.spm.median(),2)} & {f(g.tempo_s.sum()/60,1)} \\\\")
w('tempo.tex','\n'.join(L))
G=[('real_juridico_provavel','Jurídicos (10)'),('real_outro','Demais documentos reais (7)'),('sintetico_linha_unica','Texto corrido sem quebras (23)')]
L=[]
for k,l in G:
    for i,t in enumerate(T):
        o=df[(df.tipo==k)&(df.ferramenta==t)]; q=lambda c,m:f(o[o.condicao==c][m].mean())
        L.append((f"\\multirow{{4}}{{*}}{{\\parbox{{2.6cm}}{{\\raggedright {l}}}}}" if i==0 else '')+f" & {t} & {q('original','cer')} & {q('original','wer')} & {q('ruido_gaussiano','cer')} & {q('sal_pimenta','cer')} & {q('rotacao_5graus','cer')} & {q('baixa_resolucao','cer')} & {f(o[o.condicao=='original'].tempo_s.median(),1)} \\\\")
    L.append('\\midrule')
w('tipo.tex','\n'.join(L[:-1]))
