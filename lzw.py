from radixTree import RadixTree
from enum import Enum
from contextlib import contextmanager
import sys
import os
from stat import S_ISREG, S_IMODE
from struct import Struct
from tempfile import NamedTemporaryFile
from zlib import crc32


# Nenhum fluxo legado válido começa com 16 bits iguais a 1.
ARCHIVE_MAGIC = b"\xff\xffLZW\x01"
ARCHIVE_HEADER = Struct(">QI")  # Tamanho original e CRC32.


@contextmanager
def _openOutput(pathIn, pathOut):
    pathOut = os.path.realpath(pathOut)
    try:
        destination = os.stat(pathOut)
    except FileNotFoundError:
        destination = None
    if destination is not None:
        if os.path.samestat(os.stat(pathIn), destination):
            raise ValueError("Os arquivos de entrada e saída devem ser diferentes")
        if not S_ISREG(destination.st_mode):
            raise ValueError("A saída deve ser um arquivo regular")

    temporary = NamedTemporaryFile(mode="w+b", dir=os.path.dirname(pathOut), delete=False)
    try:
        with temporary:
            yield temporary
        if destination is not None:
            os.chmod(temporary.name, S_IMODE(destination.st_mode) & 0o777)
        os.replace(temporary.name, pathOut)
    finally:
        if os.path.exists(temporary.name):
            os.unlink(temporary.name)

class LZWMode(Enum):
    FIXED = 1
    VARIABLE = 2

class LZWCompressor:

    def __init__(self, mode : LZWMode = LZWMode.FIXED, limSizeCode : int = 12):
        if limSizeCode < 9:
            raise ValueError("Tamanho do código deve ser de pelo menos 9 bits")

        self.wordsAdded = 0
        self.memoryDict = 0
        self.curByte = 0

        self.dictionary = RadixTree()
        self.mode = mode
        self.limSizeCode = limSizeCode

        self.sizeCode = 9 

        self.sizeBufferOut = 16         # Tamanho do buffer de saída, Deve ser multiplo de 8
        if mode == LZWMode.FIXED:
            self.sizeCode = limSizeCode

        self.clearCode = (1 << self.sizeCode) - 1
        

    def reinitDict(self):
        self._recordDictionaryStats()
        self._initializeDictionary()

    def _initializeDictionary(self):
        self.dictionary = RadixTree()
        for i in range(256):    
            self.dictionary.insert(i.to_bytes(1, byteorder='big'), i)

    def _recordDictionaryStats(self):
        self.memoryDict = max(self.memoryDict, self.dictionary.memorySize())
        self.wordsAdded += self.dictionary.manyWords


    def _startOperation(self, pathIn):
        self.fileInSize = os.path.getsize(pathIn)
        self.curByte = 0
        self.curPercent = 0

        self.memoryDict = 0
        self.wordsAdded = 0

        self.sizeCode = 9 
        if self.mode == LZWMode.FIXED:
            self.sizeCode = self.limSizeCode

        self.clearCode = (1 << self.sizeCode) - 1

        self._initializeDictionary()

    def _advanceProgress(self, bytesRead, operation):
        self.curByte += bytesRead
        if self.fileInSize:
            progress = min(10, self.curByte * 10 // self.fileInSize)
            if progress > self.curPercent:
                self.curPercent = progress
                print(f"{operation}... {progress * 10}%", file=sys.stderr)

    def compress(self, pathIn : str, pathOut : str):
        self._startOperation(pathIn)

        prefix = bytes()
        buffer = int(0)
        bufferSize = int(0)
        checksum = 0

        with open(pathIn, "rb") as fin, _openOutput(pathIn, pathOut) as fout:
            fout.write(ARCHIVE_MAGIC + ARCHIVE_HEADER.pack(0, 0))
            nextchr = fin.read(1)

            while nextchr:

                self._advanceProgress(len(nextchr), "Compressing")
                checksum = crc32(nextchr, checksum)

                combined = prefix + nextchr
                
                if not self.dictionary.search(combined):
                    self.dictionary.insert(combined, self.dictionary.manyWords)

                    idx = self.dictionary.search(prefix)
                    if idx is None:
                        raise Exception("Internal error while compressing: Prefix not found in dict!")
                    
                    idx = idx.value

                    buffer = (buffer << self.sizeCode) | idx
                    bufferSize += self.sizeCode

                    while bufferSize >= self.sizeBufferOut:
                        toWrite = (buffer >> (bufferSize - self.sizeBufferOut)) & ((1 << self.sizeBufferOut) - 1)
                        fout.write(toWrite.to_bytes(self.sizeBufferOut//8, byteorder='big'))
                        bufferSize -= self.sizeBufferOut
                        buffer = buffer & ((1 << bufferSize) - 1)
                    
                    prefix = nextchr
                
                else:
                    prefix = combined
                
                # Quando o dicionário estiver cheio
                if self.dictionary.manyWords >= (1 << self.sizeCode) -1:
                    
                    if prefix:
                        idx = self.dictionary.search(prefix).value
                        buffer = (buffer << self.sizeCode) | idx
                        bufferSize += self.sizeCode
                        prefix = bytes()

                    buffer = (buffer << self.sizeCode) | self.clearCode 
                    bufferSize += self.sizeCode

                    if self.sizeCode < self.limSizeCode:
                        self.sizeCode += 1
                        self.clearCode = (1 << self.sizeCode) - 1
                    # Dicionário cheio e tamanho do código no limite
                    else:       
                        self.reinitDict()

                nextchr = fin.read(1)

            if prefix:
                idx = self.dictionary.search(prefix).value
                buffer = (buffer << self.sizeCode) | idx
                bufferSize += self.sizeCode

            if bufferSize > 0:
                while bufferSize >= self.sizeBufferOut:
                    toWrite = (buffer >> (bufferSize - self.sizeBufferOut)) & ((1 << self.sizeBufferOut) - 1)
                    fout.write(toWrite.to_bytes(self.sizeBufferOut//8, byteorder='big'))
                    bufferSize -= self.sizeBufferOut
                    buffer = buffer & ((1 << bufferSize) - 1)
                
                if bufferSize > 0:
                    byteCount = (bufferSize + 7) // 8
                    fout.write((buffer << (byteCount * 8 - bufferSize)).to_bytes(byteCount, "big"))

            fout.seek(len(ARCHIVE_MAGIC))
            fout.write(ARCHIVE_HEADER.pack(self.curByte, checksum))
                
        self._recordDictionaryStats()


    def decompress(self, pathIn : str, pathOut : str):
        self._startOperation(pathIn)

        with open(pathIn, "rb") as fileIn, _openOutput(pathIn, pathOut) as fileOut:
            magic = fileIn.read(len(ARCHIVE_MAGIC))
            framed = magic == ARCHIVE_MAGIC
            originalSize = checksum = 0
            if framed:
                header = fileIn.read(ARCHIVE_HEADER.size)
                if len(header) != ARCHIVE_HEADER.size:
                    raise ValueError("Truncated LZW header")
                originalSize, checksum = ARCHIVE_HEADER.unpack(header)
                self._advanceProgress(fileIn.tell(), "Decompressing")
            elif magic.startswith(b"\xff\xff"):
                raise ValueError("Invalid or unsupported LZW header")
            else:
                fileIn.seek(0)

            written = actualChecksum = 0

            def writeWord(word):
                nonlocal written, actualChecksum
                if framed:
                    written += len(word)
                    if written > originalSize:
                        raise ValueError("Invalid LZW output size")
                    actualChecksum = crc32(word, actualChecksum)
                fileOut.write(word)

            buffer = 0
            bufferSize = 0

            def getNextCode():
                nonlocal buffer, bufferSize
                while bufferSize < self.sizeCode:
                    chunk = fileIn.read(2)
                    if not chunk:
                        break

                    if not framed and len(chunk) != 2:
                        raise ValueError("Truncated legacy LZW block")
                    
                    self._advanceProgress(len(chunk), "Decompressing")

                    chunkBits = len(chunk) * 8
                    buffer = (buffer << chunkBits) | int.from_bytes(chunk, byteorder='big')
                    bufferSize += chunkBits

                if bufferSize < self.sizeCode:
                    if buffer or (framed and bufferSize >= 8):
                        raise ValueError("Invalid LZW padding")
                    return None
                
                code = (buffer >> (bufferSize - self.sizeCode)) & ((1 << self.sizeCode) - 1)
                bufferSize -= self.sizeCode
                buffer = buffer & ((1 << bufferSize) - 1)
                return code

            def getWord(code):
                if code is None or code >= self.dictionary.manyWords:
                    return None
                
                node = self.dictionary.indexTable[code]
                return self.dictionary.getWord(node)
                
            previousWord = None
            while True:
                code = getNextCode()
                if code is None:
                    break

                if code == self.clearCode and previousWord is not None:
                    if self.sizeCode < self.limSizeCode:
                        self.sizeCode += 1
                        self.clearCode = (1 << self.sizeCode) - 1
                    else:
                        self.reinitDict()
                    previousWord = None
                    continue

                word = getWord(code)
                if word is None and code == self.dictionary.manyWords and previousWord is not None:
                    word = previousWord + previousWord[:1]
                if word is None:
                    raise ValueError(f"Invalid code: {code}")
                writeWord(word)
                if previousWord is not None:
                    self.dictionary.insert(previousWord + word[:1], self.dictionary.manyWords)
                previousWord = word

            if framed and (written != originalSize or actualChecksum != checksum):
                raise ValueError("Invalid LZW output size or checksum")

        self._recordDictionaryStats()

    def printDict(self):
        self.dictionary.printTree()
