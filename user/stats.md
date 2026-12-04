# Testes Realizados

Para testarmos o desempenho e corretude do algoritmo, foram realizados testes de compressão e descompressão em três tipos diferentes de arquivos:

- Arquivos Binários
- Arquivos de Imagem
- Arquivos de Texto

O [script de testes em lote](../scriptRunAll.sh) roda o programa nos arquivos das três categorias, registra as estatísticas de desempenho e verifica com `cmp` se cada arquivo restaurado é idêntico ao original. Em 4 de dezembro de 2026, o lote rodou com Python 3.12.3 e o código do commit `b8a3ad6`. Foram verificados 96 pares de compressão e descompressão, cobrindo 8 arquivos, os modos fixo e variável e limites de 10 a 15 bits. Todos os arquivos restaurados foram idênticos aos originais.

# Estatísticas

Nas novas medições, a segunda coluna de `stats.txt` estima o pico de memória do dicionário em kB, incluindo os nós e o índice invertido. A terceira coluna conta as entradas criadas na operação, inclusive os 256 códigos iniciais de cada dicionário.

O gráfico mostra a razão média entre o tamanho comprimido e o original. A média foi de 0,629 para binários, 0,394 para imagens e 0,544 para textos. Valores menores indicam maior redução de tamanho.

![Razão média de compressão por categoria](../images/grafico_taxas_compressao.png)

O boxplot mostra a mediana, os quartis e a dispersão das razões de compressão por categoria.

![Distribuição das razões de compressão por categoria](../images/intervalos_taxas_compressao.png)

Em 96 dos 96 testes, o arquivo comprimido ficou menor que o original. As medições completas estão em [stats.txt](../stats.txt).
