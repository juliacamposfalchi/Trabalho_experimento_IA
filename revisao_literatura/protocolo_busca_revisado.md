# Protocolo de busca revisado para a RSL

Este documento registra a revisão das cadeias de busca feita depois da primeira rodada no Periódicos CAPES. As cadeias A, B e C abaixo foram executadas na Web of Science em 2 de dezembro de 2026 e retornaram 239, 26 e 101 registros. As exportações estão em `exportacoes_wos/`. As cadeias das demais bases ficam como sugestão para uma ampliação futura.

## Problemas das cadeias atuais

1. **Sigla ambígua.** "OCR" sozinho casa com outras áreas (ocrelizumab, *oxygen consumption rate*). Na triagem do CAPES, 29 das 62 exclusões foram de registros fora do tema, parte deles por esse motivo.
2. **Sem truncamento.** `comparison` não recupera *comparative*, *comparing*, *compared*.
3. **Faltam ferramentas.** docTR, Surya, TrOCR, Kraken e Calamari aparecem nos estudos incluídos, mas não nas cadeias.
4. **Sem restrição de campo.** Busca em texto completo traz estudos que só citam o Tesseract de passagem.
5. **Cadeia em português sem registro.** O repositório tem três exportações para quatro cadeias. Anote o que cada cadeia retornou, mesmo que seja zero.

## Cadeias revisadas

Período: 2018 a 2026. Idiomas: inglês e português. Tipos: artigo e trabalho em evento.

### Web of Science (Coleção Principal, busca avançada)

Cadeia A (comparação entre ferramentas):

```
TS=(("optical character recognition" OR "text recognition" OR OCR)
AND (Tesseract OR EasyOCR OR PaddleOCR OR "PP-OCR" OR docTR OR Surya OR TrOCR OR Kraken OR Calamari)
AND (compar* OR benchmark* OR evaluat*))
AND PY=(2018-2026)
```

Cadeia B (português e documentos brasileiros):

```
TS=(("optical character recognition" OR "document image*" OR "text recognition")
AND (Portuguese OR Brazil*)
AND (compar* OR benchmark* OR evaluat* OR accuracy OR "error rate"))
AND PY=(2018-2026)
```

Cadeia C (robustez a degradações):

```
TS=(("optical character recognition" OR OCR)
AND (Tesseract OR EasyOCR OR PaddleOCR OR docTR)
AND (nois* OR rotat* OR skew OR resolution OR degrad* OR robust*))
AND PY=(2018-2026)
```

Se a cadeia A trouxer ruído de outras áreas, refine pela categoria *Computer Science* e anote o filtro.

### Scopus

Mesmas três cadeias, trocando `TS=( ... )` por `TITLE-ABS-KEY( ... )` e o ano por `AND PUBYEAR > 2017 AND PUBYEAR < 2027`.

### IEEE Xplore e ACM Digital Library

Usar a cadeia A restrita a resumo. No IEEE, selecionar *Abstract* na busca avançada.

### Periódicos CAPES, SciELO e SBC OpenLib (SOL)

```
("reconhecimento óptico de caracteres" OR "reconhecimento ótico de caracteres" OR OCR)
AND (Tesseract OR EasyOCR OR PaddleOCR OR docTR)
AND (comparação OR avaliação OR desempenho OR benchmark)
```

Na SOL, a busca simples por `OCR benchmark` e `OCR comparação` já basta, porque o acervo é pequeno. Os dois estudos brasileiros incluídos (ENIAC 2026 e SEMISH 2026) estão lá.

### arXiv

Na busca avançada, campo *Abstract*, com três linhas ligadas por AND: `OCR`; `Tesseract OR EasyOCR OR PaddleOCR OR docTR`; `comparison OR benchmark OR evaluation`. Anote a cadeia que o arXiv mostrar no topo da página de resultados.

## O que registrar em cada busca

| Campo | Exemplo |
|---|---|
| Base | Web of Science |
| Data da busca | 05/12/2026 |
| Cadeia exata | copiar e colar |
| Filtros | 2018 a 2026, artigo e evento |
| Número de resultados | 143 |
| Arquivo exportado | `wos_A.bib` |

## Como os números entram no artigo

Os números do fluxo PRISMA estão em macros no começo de `artigo/main.tex` (`\nIdent`, `\nDup`, `\nTriados` e seguintes). Com as novas bases, mudam essas macros, o parágrafo da seção 3.2, a caixa "Registros identificados" da Figura 1 e o Quadro 1, que passa a listar as cadeias por base.

