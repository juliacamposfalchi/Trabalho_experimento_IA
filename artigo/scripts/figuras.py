# Uso: a partir da raiz do repositorio, na ordem: analise.py, tabelas.py, figuras.py
# Requer: pandas, numpy, scipy, matplotlib, opencv-python-headless
import numpy as np, pandas as pd, cv2, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
O='artigo/figuras/'; D='artigo/scripts/saida/'
df=pd.read_csv(D+'dados_completos.csv'); S=pd.read_csv(D+'resumo_recalc.csv')
T=['Tesseract','docTR','PaddleOCR','EasyOCR']; C=['original','ruido_gaussiano','sal_pimenta','rotacao_5graus','baixa_resolucao']
CL=['Original','Ruído\ngaussiano','Sal e\npimenta','Rotação\nde 5°','Baixa\nresolução']
COR={'Tesseract':'#0072B2','docTR':'#E69F00','PaddleOCR':'#009E73','EasyOCR':'#CC79A7'}
# Fig: CER e WER por condicao com IC
fig,ax=plt.subplots(2,1,figsize=(6.3,3.7),sharex=True)
for a,m,l in zip(ax,['cer','wer'],['CER médio','WER médio']):
    for i,t in enumerate(T):
        g=S[S.f==t].set_index('c').loc[C]; x=np.arange(5)+(i-1.5)*0.19
        a.bar(x,g[m],0.18,color=COR[t],label=t,yerr=[g[m]-g[m+'_lo'],g[m+'_hi']-g[m]],error_kw=dict(lw=0.8,capsize=1.8,ecolor='#222'))
    a.set_ylabel(l); a.set_ylim(0,1.05); a.yaxis.grid(True,lw=0.3,color='#bbb'); a.set_axisbelow(True)
    a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f'{v:.1f}'.replace('.',',')))
ax[1].set_xticks(np.arange(5)); ax[1].set_xticklabels(CL); ax[0].legend(ncol=4,frameon=False,loc='upper center',bbox_to_anchor=(0.5,1.17))
fig.tight_layout(); fig.savefig(O+'cer_wer_condicao.pdf'); plt.close()
# Fig: distribuicao CER por pagina, original
fig,ax=plt.subplots(figsize=(6.3,2.4)); r=np.random.default_rng(1)
for i,t in enumerate(T):
    v=df[(df.ferramenta==t)&(df.condicao=='original')].cer.values
    ax.boxplot(v,positions=[i],widths=0.5,showfliers=False,medianprops=dict(color='k'),boxprops=dict(color='#444'),whiskerprops=dict(color='#444'),capprops=dict(color='#444'))
    ax.scatter(i+r.uniform(-0.18,0.18,len(v)),v,s=11,color=COR[t],alpha=0.75,lw=0,zorder=3)
    ax.scatter([i],[v.mean()],marker='D',s=26,color='white',edgecolor='k',zorder=4)
ax.set_xticks(range(4)); ax.set_xticklabels(T); ax.set_ylabel('CER por página'); ax.set_ylim(-0.03,1.05); ax.yaxis.grid(True,lw=0.3,color='#bbb'); ax.set_axisbelow(True)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f'{v:.1f}'.replace('.',',')))
fig.tight_layout(); fig.savefig(O+'cer_distribuicao.pdf'); plt.close()
# Fig: tempo x CER
fig,ax=plt.subplots(figsize=(6.3,2.4))
for t in T:
    g=df[(df.ferramenta==t)&(df.condicao=='original')]; s=S[(S.f==t)&(S.c=='original')].iloc[0]
    ax.errorbar(g.tempo_s.median(),s.cer,yerr=[[s.cer-s.cer_lo],[s.cer_hi-s.cer]],xerr=[[g.tempo_s.median()-g.tempo_s.quantile(.25)],[g.tempo_s.quantile(.75)-g.tempo_s.median()]],fmt='o',color=COR[t],ms=6,capsize=2,lw=0.9)
    ax.annotate(t,(g.tempo_s.median(),s.cer),xytext=(-34,7) if t=='docTR' else (7,6),textcoords='offset points')
ax.set_xscale('log'); ax.set_xlabel('Tempo mediano por página (s, escala logarítmica)'); ax.set_ylabel('CER médio (original)'); ax.set_ylim(0,0.42); ax.set_xlim(0.5,200)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f'{v:g}')); ax.yaxis.grid(True,lw=0.3,color='#bbb'); ax.set_axisbelow(True)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p:f'{v:.1f}'.replace('.',',')))
fig.tight_layout(); fig.savefig(O+'tempo_cer.pdf'); plt.close()
# Fig: exemplo de degradacoes (mesmas funcoes do script do experimento, recorte ilustrativo)
rng=np.random.default_rng(42); img=cv2.imread('dados/imagens/0045.png'); h,w=img.shape[:2]
def g(i): return np.clip(i.astype(np.float32)+rng.normal(0,25,i.shape).astype(np.float32),0,255).astype(np.uint8)
def sp(i):
    s=rng.random(i.shape[:2]); o=i.copy(); o[s<0.025]=0; o[(s>=0.025)&(s<0.05)]=255; return o
def rot(i): return cv2.warpAffine(i,cv2.getRotationMatrix2D((w/2,h/2),5,1.0),(w,h),borderValue=(255,255,255))
def br(i): return cv2.resize(cv2.resize(i,(int(w*0.4),int(h*0.4)),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_LINEAR)
fs=[lambda i:i,g,sp,rot,br]; L=['(a) Original','(b) Ruído gaussiano','(c) Sal e pimenta','(d) Rotação de 5°','(e) Baixa resolução']
y0,x0,ch,cw=int(h*0.30),int(w*0.22),230,330
fig,ax=plt.subplots(1,5,figsize=(6.3,1.25))
for a,f,l in zip(ax,fs,L):
    a.imshow(cv2.cvtColor(f(img)[y0:y0+ch,x0:x0+cw],cv2.COLOR_BGR2RGB),interpolation='lanczos'); a.set_xticks([]); a.set_yticks([]); a.set_xlabel(l,fontsize=7)
    for s in a.spines.values(): s.set_visible(True); s.set_linewidth(0.4)
fig.subplots_adjust(left=0.005,right=0.995,top=0.99,bottom=0.16,wspace=0.04); fig.savefig(O+'degradacoes.pdf',dpi=300); plt.close()
for n in ['cer_wer_condicao','cer_distribuicao','tempo_cer']:
    pass
