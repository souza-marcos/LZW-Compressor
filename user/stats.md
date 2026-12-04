# Testes Realizados

Para testarmos o desempenho e corretude do algoritmo, foram realizados testes de compressão e descompressão em três tipos diferentes de arquivos:

- Arquivos Binários
- Arquivos de Imagem
- Arquivos de Texto

O [script de testes em lote](../scriptRunAll.sh) roda o programa nos arquivos das três categorias, registra as estatísticas de desempenho e verifica com `cmp` se cada arquivo restaurado é idêntico ao original. Os gráficos abaixo usam os dados históricos do repositório.

# Estatísticas

Nas novas medições, a segunda coluna de `stats.txt` estima o pico de memória do dicionário em kB, incluindo os nós e o índice invertido. A terceira coluna conta as entradas criadas na operação, inclusive os 256 códigos iniciais de cada dicionário.

O gráfico mostra a razão média entre o tamanho comprimido e o original nas medições históricas de `plots/data`. A média foi de 0,629 para binários, 0,394 para imagens e 0,543 para textos. Valores menores indicam maior redução de tamanho.

![Não foi possível carregar a imagem](https://github.com/souza-marcos/LZW-Compressor/blob/main/images/grafico_taxas_compressao.png)

O boxplot mostra a mediana, os quartis e a dispersão das razões de compressão por categoria.

![Não foi possível carregar a imagem](https://github.com/souza-marcos/LZW-Compressor/blob/main/images/intervalos_taxas_compressao.png)

Nas medições históricas, as razões ficaram abaixo de 1. As imagens apresentaram a maior dispersão.
