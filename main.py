import time 
import os
import argparse
from lzw import LZWCompressor, LZWMode 

STATS_PATH = "stats.txt"


def checkStatsPaths(input_path, output_path):
    for path in (input_path, output_path):
        if os.path.realpath(path) == os.path.realpath(STATS_PATH):
            raise ValueError(f"{STATS_PATH} é reservado para estatísticas ao usar --stats")
        try:
            sameFile = os.path.samefile(path, STATS_PATH)
        except FileNotFoundError:
            continue
        if sameFile:
            raise ValueError(f"{STATS_PATH} é reservado para estatísticas ao usar --stats")

# Main Code for handle scripting, cli args, etc

def compress(input_path, output_path, variant, limSizeCode, stats):
    if stats:
        checkStatsPaths(input_path, output_path)
    startTime = time.perf_counter()
    
    mode = LZWMode.VARIABLE if variant == "variable" else LZWMode.FIXED
    limSizeCode = limSizeCode if limSizeCode is not None else 12

    lzw = LZWCompressor(mode, limSizeCode)
    lzw.compress(input_path, output_path)
    
    
    totalTime = time.perf_counter() - startTime
    
    if stats:
        originalSize = os.path.getsize(input_path)
        compressedSize = os.path.getsize(output_path)
        compressionRatio = compressedSize / originalSize if originalSize else float("nan")
        with open(STATS_PATH, "a") as f:
            f.write(f"1 {lzw.memoryDict/1000} {lzw.wordsAdded} {totalTime} {0 if mode == LZWMode.FIXED else 1} {limSizeCode} {originalSize} {compressedSize} {compressionRatio}\n")
            

def decompress(input_path, output_path, variant, limSizeCode, stats):
    if stats:
        checkStatsPaths(input_path, output_path)
    startTime = time.perf_counter()
    
    mode = LZWMode.VARIABLE if variant == "variable" else LZWMode.FIXED
    limSizeCode = limSizeCode if limSizeCode is not None else 12

    lzw = LZWCompressor(mode, limSizeCode)
    lzw.decompress(input_path, output_path)
    
    totalTime = (time.perf_counter() - startTime)
    
    if stats:
        with open(STATS_PATH, "a") as f:
            f.write(f"0 {lzw.memoryDict/1000} {lzw.wordsAdded} {totalTime} {0 if mode == LZWMode.FIXED else 1} {limSizeCode} 0 0 0\n")


def main():
    parser = argparse.ArgumentParser(description="Ferramenta de compressão/descompressão de dados usando LZW")
    parser.add_argument("--mode", required=True, choices=["compress", "decompress"], help="Modo de operação: compressão ou descompressão")
    parser.add_argument("input", help="Arquivo de entrada para compressão/descompressão em formato não comprimido")
    parser.add_argument("output", help="Arquivo de saída para compressão/descompressão em formato comprimido")
    parser.add_argument("--stats", required=False, action="store_true", help="Salvar estatísticas")
    parser.add_argument("--variant", required=False, choices=["fixed", "variable"], help="Código do compressão deve ser fixo ou variável")
    parser.add_argument("--maxbits", type=int, default=12, help="Número máximo de bits para o código de compressão, deve ser maior que 8. Padrão: 12")

    args = parser.parse_args()

    if args.maxbits < 9:
        parser.error("--maxbits deve ser de pelo menos 9 bits")

    if not os.path.exists(args.input):
        parser.error(f"Arquivo de entrada '{args.input}' não encontrado")
    
    if args.mode == "compress":
        compress(args.input, args.output, args.variant, args.maxbits, args.stats)

    elif args.mode == "decompress":
        decompress(args.input, args.output, args.variant, args.maxbits, args.stats)

    else:
        print("Modo inválido. Use '--mode compress' ou '--mode decompress'")


if __name__ == "__main__":
    main()
