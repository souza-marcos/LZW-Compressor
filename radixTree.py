from sys import getsizeof


class RadixNode:
    def __init__(self, prefix: bytes = b"", isLeaf: bool = False, value: int = None):
        # Prefixo associado a este nó
        self.prefix = prefix
        self.isLeaf = isLeaf
        self.value = value
        self.parent = None

        # Dicionário que mapeia nós filhos de acordo com o primeiro caracter dos prefixos
        self.children: dict[bytes, RadixNode] = {}
    
    def commonPrefixLength(self, str2):
        length = 0
        maxLength = min(len(self.prefix),len(str2))
        for i in range(maxLength):
            if self.prefix[i:(i+1)] != str2[i:(i+1)]:
                break
            length = length + 1
        return length

class RadixTree:
    def __init__(self):
        # Raiz da árvore
        self.root = RadixNode()
        self.indexTable = {}  # Índice invertido Código -> Nó

        # Quantidade de palavras inseridas na árvore
        self.manyWords = 0

    def insert(self, word, value: int, ptr: RadixNode = None) -> RadixNode:
        """Insere uma palavra na árvore radix
        Args:
            word (str): Palavra a ser inserida
            value (int): Código único associado à palavra
            ptr (radixNode, optional): Nó a partir do qual a inserção deve começar. Defaults to None.
        """
        if value in self.indexTable:
            raise ValueError("Code already assigned to a dictionary word")

        curNode = self.root if ptr is None else ptr

        while word:
            firstByte = word[:1]
            child = curNode.children.get(firstByte)
            if child is None:
                newNode = RadixNode(word, True, value)
                curNode.children[firstByte] = newNode
                newNode.parent = curNode
                self.indexTable[value] = newNode
                self.manyWords += 1
                return newNode

            commonPrefixLength = child.commonPrefixLength(word)
            if commonPrefixLength < len(child.prefix):
                suffixNode = RadixNode(child.prefix[commonPrefixLength:])
                suffixNode.children = child.children
                suffixNode.isLeaf = child.isLeaf
                suffixNode.value = child.value
                suffixNode.parent = child
                for grandchild in suffixNode.children.values():
                    grandchild.parent = suffixNode

                if child.isLeaf:
                    self.indexTable[child.value] = suffixNode

                child.prefix = child.prefix[:commonPrefixLength]
                child.children = {suffixNode.prefix[:1]: suffixNode}
                child.isLeaf = False
                child.value = None

            word = word[commonPrefixLength:]
            curNode = child

        if curNode.isLeaf:
            raise ValueError("Word already inserted in dictionary")
        curNode.isLeaf = True
        curNode.value = value
        self.indexTable[value] = curNode
        self.manyWords += 1
        return curNode
    
    def search(self, word: bytes, ptr: RadixNode = None) -> RadixNode:
        """Busca uma palavra na árvore radix"""
        
        curNode = self.root if ptr is None else ptr
        while word:
            child = curNode.children.get(word[:1])
            if child is None or not word.startswith(child.prefix):
                return None
            word = word[len(child.prefix):]
            curNode = child

        return curNode if curNode.isLeaf else None
    
    def printTree(self):
        def _printNode(node : RadixNode, prefix=""):
            # Imprime o prefixo atual e se é uma folha
            isLeaf = f"(folha) => {node.value} " if node.isLeaf else ""
            parent_val = node.parent.value if node.parent is not None else "NONE"
            print(f"{prefix}{node.prefix} {isLeaf} {parent_val}" )

            # Percorre recursivamente os filhos
            for child in node.children.values():
                _printNode(child, prefix + "  ")

        # Inicia a impressão a partir da raiz
        _printNode(self.root)

    def getWord(self, curNode):
        word = bytearray()
        while curNode and curNode.parent:
            word = curNode.prefix + word
            curNode = curNode.parent
        return word

    def memorySize(self):
        size = getsizeof(self) + getsizeof(vars(self)) + getsizeof(self.indexTable)
        size += sum(map(getsizeof, self.indexTable))
        storedBytes = {}
        pending = [self.root]
        while pending:
            node = pending.pop()
            size += getsizeof(node) + getsizeof(vars(node)) + getsizeof(node.children)
            storedBytes[id(node.prefix)] = node.prefix
            for key, child in node.children.items():
                storedBytes[id(key)] = key
                pending.append(child)
        return size + sum(map(getsizeof, storedBytes.values()))

    def printInvertedList(self):
        for code, node in self.indexTable.items():
            print(code, ":", self.getWord(node))
