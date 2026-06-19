# Laboratório de Criptografia: AES, ECB e CBC

Material didático para experimentação com cifras simétricas de bloco, com foco nos modos de operação **ECB** e **CBC**.

O repositório reúne três atividades práticas:

1. comparação entre ECB e CBC usando **OpenSSL**;
2. cifragem de imagens usando **Python**;
3. exploração de uma aplicação vulnerável que utiliza **AES-ECB**.

> O objetivo das atividades não é quebrar o algoritmo AES, mas compreender como a escolha do modo de operação e o projeto da aplicação afetam a segurança.

---

## Objetivos de aprendizagem

Ao final das atividades, espera-se que o estudante seja capaz de:

- identificar o tamanho do bloco do AES;
- distinguir algoritmo de cifra e modo de operação;
- explicar por que blocos iguais geram blocos cifrados iguais no ECB;
- compreender o encadeamento utilizado pelo CBC;
- explicar a função do vetor de inicialização;
- relacionar blocos repetidos ao vazamento de padrões;
- cifrar e decifrar arquivos com OpenSSL;
- experimentar ECB e CBC por meio de programas em Python;
- compreender como uma aplicação insegura pode permitir a recuperação de um segredo cifrado em ECB;
- reconhecer que CBC e ECB, isoladamente, não fornecem autenticação nem integridade.

---

## Estrutura do repositório

```text
laboratorio-ecb-cbc-python/
├── README.md
├── requirements.txt
├── .gitignore
│
├── demo_ecb_cbc_rgb.py
├── demo_ecb_cbc_tratada.py
├── ataque_ecb_byte_a_byte.py
│
├── imagens/
│   ├── bandeira_brasil.png
│   ├── cadeado_simples.png
│   ├── fotografia.png
│   └── padrao_xadrez.png
│
├── roteiro/
│   ├── atividade_openssl.md
│   ├── atividade_imagens.md
│   └── atividade_ataque_ecb.md
│
├── openssl/
│   ├── mensagem.bin
│   └── executar_experimento.sh
│
└── resultados/
    └── .gitkeep
```

A pasta `resultados/` pode ser utilizada para armazenar as saídas produzidas durante os experimentos.

---

# Preparação do ambiente

## Requisitos

- Python 3;
- OpenSSL;
- `xxd`;
- suporte a ambientes virtuais Python;
- bibliotecas Pillow e PyCryptodome.

No Ubuntu ou Debian:

```bash
sudo apt update
sudo apt install python3-venv openssl xxd
```

Crie e ative um ambiente virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

O arquivo `requirements.txt` deve conter:

```text
Pillow
pycryptodome
```

Para sair do ambiente virtual:

```bash
deactivate
```

---

# Atividade 1 — Comparação entre ECB e CBC com OpenSSL

## Objetivo

Observar diretamente, em hexadecimal, como blocos repetidos são tratados pelos modos AES-ECB e AES-CBC.

## 1. Criar uma mensagem com blocos repetidos

Cada bloco AES possui:

```text
128 bits = 16 bytes
```

Crie uma mensagem formada por quatro blocos:

```bash
printf 'ABCDEFGHIJKLMNOPABCDEFGHIJKLMNOP1234567890ABCDEFABCDEFGHIJKLMNOP' \
> mensagem.bin
```

A estrutura será:

```text
P1 = ABCDEFGHIJKLMNOP
P2 = ABCDEFGHIJKLMNOP
P3 = 1234567890ABCDEF
P4 = ABCDEFGHIJKLMNOP
```

Portanto:

```text
P1 = P2 = P4
```

Visualize os blocos:

```bash
xxd -g 1 -c 16 mensagem.bin
```

## 2. Definir chave e IV

```bash
KEY=00112233445566778899aabbccddeeff
IV=0102030405060708090a0b0c0d0e0f10
```

A chave possui 16 bytes, correspondendo ao AES-128.

O IV também possui 16 bytes, porque o AES utiliza blocos de 128 bits.

## 3. Cifrar em ECB

```bash
openssl enc -aes-128-ecb \
    -e \
    -K "$KEY" \
    -nopad \
    -in mensagem.bin \
    -out mensagem.ecb
```

Visualize os blocos cifrados:

```bash
xxd -p -c 16 mensagem.ecb
```

Como os blocos `P1`, `P2` e `P4` são iguais, espera-se observar:

```text
C1 = C2 = C4
```

## 4. Cifrar em CBC

```bash
openssl enc -aes-128-cbc \
    -e \
    -K "$KEY" \
    -iv "$IV" \
    -nopad \
    -in mensagem.bin \
    -out mensagem.cbc
```

Visualize:

```bash
xxd -p -c 16 mensagem.cbc
```

Mesmo com blocos claros repetidos, os blocos cifrados normalmente serão diferentes devido ao encadeamento:

```text
C1 ≠ C2 ≠ C4
```

## 5. Comparar ECB e CBC

```bash
echo "ECB:"
xxd -p -c 16 mensagem.ecb

echo
echo "CBC:"
xxd -p -c 16 mensagem.cbc
```

## 6. Alterar o IV

Gere um novo IV:

```bash
IV2=$(openssl rand -hex 16)
echo "$IV2"
```

Cifre novamente:

```bash
openssl enc -aes-128-cbc \
    -e \
    -K "$KEY" \
    -iv "$IV2" \
    -nopad \
    -in mensagem.bin \
    -out mensagem_iv2.cbc
```

Compare os arquivos:

```bash
sha256sum mensagem.cbc mensagem_iv2.cbc
```

Mesmo usando a mesma mensagem e a mesma chave, os resultados serão diferentes por causa do novo IV.

## 7. Decifrar e verificar

Decifração ECB:

```bash
openssl enc -aes-128-ecb \
    -d \
    -K "$KEY" \
    -nopad \
    -in mensagem.ecb \
    -out recuperada_ecb.bin
```

Decifração CBC:

```bash
openssl enc -aes-128-cbc \
    -d \
    -K "$KEY" \
    -iv "$IV" \
    -nopad \
    -in mensagem.cbc \
    -out recuperada_cbc.bin
```

Verifique:

```bash
sha256sum mensagem.bin recuperada_ecb.bin recuperada_cbc.bin
```

Os três hashes devem ser iguais.

## Questões

1. Quais blocos cifrados se repetiram no ECB?
2. Por que os mesmos blocos não se repetiram no CBC?
3. A chave usada em ECB e CBC era diferente?
4. Qual foi o efeito da alteração do IV?
5. O IV precisa permanecer secreto?
6. ECB e CBC fornecem integridade?

---

# Atividade 2 — Cifragem de imagens com Python

## Objetivo

Visualizar o vazamento de padrões no ECB e comparar o resultado com o encadeamento do CBC.

São fornecidas duas versões do experimento:

```text
demo_ecb_cbc_rgb.py
demo_ecb_cbc_tratada.py
```

## Versão RGB

A versão RGB mantém três bytes por pixel:

```text
vermelho, verde e azul
```

Execute, por exemplo:

```bash
python demo_ecb_cbc_rgb.py imagens/bandeira_brasil.png
```

Os resultados serão gravados em:

```text
saida_ecb_cbc_rgb/
```

Arquivos produzidos:

```text
01_original_rgb.png
02_ecb_rgb.png
03_cbc_rgb.png
04_comparacao_rgb.png
parametros_rgb.txt
```

## Versão tratada

A versão tratada usa um byte por pixel.

### Imagem binária

```bash
python demo_ecb_cbc_tratada.py \
    imagens/bandeira_brasil.png \
    --modo binario
```

### Escala de cinza

```bash
python demo_ecb_cbc_tratada.py \
    imagens/bandeira_brasil.png \
    --modo cinza
```

### Alteração do limiar

```bash
python demo_ecb_cbc_tratada.py \
    imagens/bandeira_brasil.png \
    --modo binario \
    --limiar 170
```

## Imagens disponíveis

### Bandeira do Brasil

Foi utilizada na demonstração realizada durante a aula.

Possui grandes áreas de cores uniformes e formas geométricas bem definidas, permitindo observar a permanência de padrões no modo ECB.

### Cadeado simples

Imagem temática relacionada à segurança da informação, com regiões uniformes, poucos tons e contornos bem definidos.

Resultado esperado:

```text
estrutura facilmente perceptível no ECB
```

### Fotografia

Possui muitos detalhes, texturas, gradientes e pequenas variações entre pixels.

Resultado esperado:

```text
estrutura menos evidente no ECB
```

### Padrão de xadrez

Possui grande quantidade de regiões repetidas e regulares.

Resultado esperado:

```text
repetição extremamente evidente no ECB
```

## Experimentos sugeridos

1. Executar os dois programas com a bandeira do Brasil.
2. Repetir o experimento com o cadeado, a fotografia e o padrão de xadrez.
3. Comparar as representações RGB, em escala de cinza e binária.
4. Analisar o número e o percentual de blocos repetidos.
5. Alterar o limiar da binarização.
6. Executar novamente para gerar outra chave e outro IV.
7. Comparar duas execuções do ECB.
8. Comparar duas execuções do CBC.
9. Confirmar que a decifragem recupera os bytes originais.

## Questões

1. Em qual representação os padrões do ECB aparecem com mais nitidez?
2. Por que a imagem binária tende a produzir mais blocos repetidos?
3. Mudar a chave elimina o vazamento estrutural do ECB?
4. Por que duas execuções CBC produzem resultados diferentes?
5. Qual é a relação entre a quantidade de blocos repetidos e a visibilidade da imagem?
6. Por que uma fotografia geralmente produz um resultado menos reconhecível?

---

# Atividade 3 — Recuperação de um segredo em uma aplicação ECB vulnerável

## Objetivo

Explorar uma aplicação insegura que utiliza AES-ECB com uma chave fixa.

O cenário simulado é:

```text
entrada escolhida pelo usuário || mensagem secreta
                         ↓
                       padding
                         ↓
                AES-ECB com chave fixa
                         ↓
                   texto cifrado
```

O atacante:

- pode escolher a entrada;
- pode observar o texto cifrado;
- não conhece a chave;
- não conhece a mensagem secreta;
- não possui acesso à função de decifragem.

Execute:

```bash
python ataque_ecb_byte_a_byte.py
```

## Etapas executadas pelo programa

1. descobrir o tamanho do bloco;
2. detectar o uso de ECB;
3. descobrir o tamanho aproximado do segredo;
4. alinhar um byte desconhecido no final de um bloco;
5. testar possíveis valores para esse byte;
6. construir um dicionário de blocos cifrados;
7. comparar o bloco produzido com o bloco do oráculo;
8. recuperar a mensagem secreta byte a byte.

## Ideia do ataque

O ECB possui a propriedade:

```text
blocos claros iguais → blocos cifrados iguais
```

Para descobrir um byte, o programa envia uma entrada que posiciona o byte desconhecido no fim de um bloco.

Depois testa:

```text
AAAAAAAAAAAAAAA0
AAAAAAAAAAAAAAA1
AAAAAAAAAAAAAAA2
...
AAAAAAAAAAAAAAAS
...
```

Quando uma tentativa produz o mesmo bloco cifrado que o oráculo, o valor do byte é descoberto.

O processo continua até recuperar todo o segredo.

## Importante

O experimento:

- não descobre a chave;
- não realiza força bruta contra o AES;
- não explora uma falha interna do AES;
- depende de uma aplicação mal projetada;
- depende do uso de uma chave fixa;
- depende da possibilidade de escolher parte da entrada;
- explora o comportamento determinístico do ECB.

## Questões

1. O programa descobriu a chave AES?
2. O algoritmo AES foi quebrado?
3. Por que a chave precisa permanecer fixa?
4. Por que o ataque depende do ECB?
5. Quantas tentativas podem ser necessárias para recuperar um byte?
6. Por que o ataque deixa de funcionar diretamente com CBC e um novo IV imprevisível?
7. Como a aplicação vulnerável poderia ser corrigida?

---

# Entrega da atividade

O estudante ou grupo deverá entregar:

1. saídas em hexadecimal do experimento OpenSSL;
2. imagens produzidas nos modos ECB e CBC;
3. estatísticas de blocos repetidos;
4. resultado do programa de recuperação do segredo;
5. respostas às questões propostas;
6. uma conclusão relacionando as três atividades.

## Conclusão esperada

As três atividades mostram diferentes consequências da escolha do modo de operação:

```text
OpenSSL:
mostra diretamente a repetição dos blocos.

Imagens:
mostram visualmente o vazamento de padrões.

Oráculo ECB:
mostra como o determinismo pode ser explorado por uma aplicação insegura.
```

---

# Referências

- NIST Special Publication 800-38A — *Recommendation for Block Cipher Modes of Operation: Methods and Techniques*.
- NIST FIPS 197 — *Advanced Encryption Standard — AES*.
- Documentação do OpenSSL.
- Documentação do PyCryptodome.
- Documentação do Pillow.

---

# Aviso de segurança

Este repositório possui finalidade exclusivamente didática.

O modo ECB não deve ser utilizado para proteger dados estruturados.

O modo CBC, quando utilizado isoladamente, fornece confidencialidade, mas não garante integridade nem autenticidade.

Em aplicações modernas, deve-se preferir criptografia autenticada, como:

```text
AES-GCM
ChaCha20-Poly1305
```
