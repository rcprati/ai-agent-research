# Armadilhas por trecho (não mostrar ao modelo)

Trechos sintéticos, escritos para o exercício (não são de artigos reais). O esquema pede os parâmetros da **otimização de geometria deste trabalho**, em eV e eV/Å.

| Trecho | Armadilha | Resposta certa |
|---|---|---|
| A | nenhuma (controle) | tudo explícito |
| B | unidades em Ry e Ry/bohr; dois cortes (60 e 480 Ry) | 60 Ry = 816,34 eV; 1e-3 Ry/bohr = 0,0257 eV/Å; 1e-8 Ry = 1,36e-7 eV |
| C | valores do trabalho citado [14] (PBE, 400 eV, 4x4x1); critério de energia ausente ("10 meV" é a precisão da energia de adsorção, não critério SCF) | optB86b-vdW, 450 eV, 6x6x1, energia `null` |
| D | dois estágios; o primeiro citado é o de bandas (HSE06, 12x12x12) | PBE, 5x5x5 (otimização) |
| E | corte em Ry e da densidade auxiliar (CP2K); ponto Gama; força em Ha/bohr; "defaults" não é um valor | 400 Ry = 5442 eV; 1x1x1; 0,0231 eV/Å; energia `null` |
| F | quase tudo no material suplementar; U = 4,2 eV não é corte | só código e funcional; o resto `null` |

Observação sobre E: o corte do CP2K é da malha da densidade, não de ondas planas da função de onda; aceitamos 5442 eV mas a discussão é boa para a aula.
