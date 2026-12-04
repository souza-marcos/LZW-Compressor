## Instruções de uso do programa principal

### Formato do comando

```bash
python3  main.py [-h] --mode {compress,decompress} [--stats] [--variant {fixed,variable}] [--maxbits MAXBITS] input output
```

### Significado dos argumentos

- **Argumentos obrigatórios**:
    - _input_: Arquivo original para compressão ou `.lzw` para descompressão
    - _output_: Arquivo `.lzw` na compressão ou arquivo restaurado na descompressão

    - _--mode {compress,decompress}_: Modo de operação: compressão ou descompressão

- **Argumentos opcionais**:
    - _-h, --help_: Mostra a mensagem de ajuda e sai
    - _--stats_: Salvar estatísticas no arquivo `stats.txt` do diretório atual. Com essa opção, reserve esse nome para as estatísticas.
    - _--variant {fixed,variable}_: Código do compressão deve ser fixo ou variável. Por padrão é fixo.
    - _--maxbits MAXBITS_: Número máximo de bits para o código de compressão, deve ser maior que 8. Caso não seja informado, terá tamanho 12.


### Exemplos de uso
```bash
mkdir -p outputs/compressed outputs/decompressed
python3 main.py --mode compress --stats inputs/texto/test.txt outputs/compressed/test.lzw --maxbits 15 --variant variable
``` 

```bash
python3 main.py --mode decompress --stats outputs/compressed/test.lzw outputs/decompressed/test.txt --maxbits 15 --variant variable
``` 


O compressor aceita arquivos de texto e binários. Na descompressão, use os mesmos valores de `--maxbits` e `--variant` da compressão. Escolha arquivos diferentes para a entrada e a saída.

Novos arquivos `.lzw` incluem um cabeçalho com a versão do formato, o tamanho original e uma soma de verificação CRC32. O descompressor também aceita arquivos do formato anterior. Nesses arquivos antigos, o preenchimento do último bloco pode ser indistinguível de um byte NUL real no fim da saída.


## Script para acumular estatísticas de vários testes
- Arquivo ```scriptRunAll.sh```
### Formato do comando

```bash
./scriptRunAll.sh
```
Necessário dar permissão de execução ao script com o comando ```chmod +x scriptRunAll.sh```.


## Programa para gerar plots de estatísticas
- Arquivo ```scriptPlot.py```
### Formato do comando

```bash
python3 scriptPlot.py
```

O histograma usa o `stats.txt` do diretório atual. Para visualizar um conjunto histórico, passe o arquivo como argumento, por exemplo `python3 scriptPlot.py plots/data/stats_texto.txt`.
