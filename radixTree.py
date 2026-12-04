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
        self.indexTable  = [] # Lista invertida Código -> Nó

        # Quantidade de palavras inseridas na árvore
        self.manyWords = 0

    def insert(self, word, value: int, ptr: RadixNode = None) -> RadixNode:
        """Insere uma palavra na árvore radix
        Args:
            word (str): Palavra a ser inserida
            value (int): Valor associado à palavra
            ptr (radixNode, optional): Nó a partir do qual a inserção deve começar. Defaults to None.
        """
        
        if not word: # String vazia 
            if not self.root.isLeaf:
                self.manyWords += 1
            self.root.isLeaf = True
            self.root.value = value
            self.indexTable.append(self.root)
            return ptr

        self.manyWords += 1
        curNode = self.root if ptr is None else ptr

        # Verificando prefixos em comum entre os filhos
        while word:
            if not curNode.children:
                newNode = RadixNode(word, True, value)
                curNode.children[word[0:1]] = newNode 
                newNode.parent = curNode
                self.indexTable.append(newNode)
                return newNode


            for initChar, child in curNode.children.items():
                if word[0:1] != initChar:
                    continue
                
                commonPrefixLength = child.commonPrefixLength(word)
            
                if commonPrefixLength < len(child.prefix):
                    # Preciso dividir o nó filho em dois nós
                    suffixNode = RadixNode(child.prefix[commonPrefixLength:])
                    suffixNode.children = child.children
                    suffixNode.isLeaf = child.isLeaf
                    suffixNode.value = child.value
                    suffixNode.parent = child
                    for grandchild in suffixNode.children.values():
                        grandchild.parent = suffixNode

                    if child.value is not None: 
                        self.indexTable[child.value] = suffixNode

                    # Node filho é atualizado
                    child.prefix = child.prefix[:commonPrefixLength]
                    child.children = {suffixNode.prefix[0:1] : suffixNode}
                    child.isLeaf = False
                    child.value = None
                
                # Continua o processo com o resto do sufixo de 'word' no nó filho
                word = word[commonPrefixLength:]
                curNode = child
                break
            
            else:
                newNode = RadixNode(word, True, value)
                curNode.children[word[0:1]] = newNode
                newNode.parent = curNode
                self.indexTable.append(newNode)
                return newNode
            
        # word was fully consumed by traversing an existing prefix path
        if curNode.isLeaf:
            # genuine duplicate — undo the premature manyWords increment
            self.manyWords -= 1
            raise ValueError("Word already inserted in dictionary")
        # curNode is an interior node being promoted to a leaf (valid new entry)
        curNode.isLeaf = True
        curNode.value = value
        self.indexTable.append(curNode)
    
    def search(self, word: bytes, ptr: RadixNode = None) -> RadixNode:
        """Busca uma palavra na árvore radix"""
        
        curNode = self.root if ptr is None else ptr
        while word:
            for initChar, child in curNode.children.items():
                if word[0:1] == initChar:
                    commonPrefixLength = child.commonPrefixLength(word)
                    if commonPrefixLength < len(child.prefix):
                        # word ends inside this node's prefix — not a stored entry
                        return None
                    word = word[commonPrefixLength:]
                    curNode = child
                    break
            else:
                # não encontrou nenhum prefixo correspondente
                return None
            
        #True #se a palavra tem que obrigatoriamente ter sido inserida: curNode.isLeaf    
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

    def printInvertedList(self):
        for it, elem in enumerate(self.indexTable):
            if elem is None:
                print(it, ": None") 
            else:
                print(it, ":", self.getWord(elem))

            if it >= self.manyWords:
                break
