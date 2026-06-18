# Laboratório: AES nos modos ECB e CBC

Material didático em Python para experimentar cifras de bloco e comparar visualmente os modos ECB e CBC.

## Objetivos

- observar o vazamento de padrões no modo ECB;
- compreender o encadeamento utilizado pelo CBC;
- comparar uma imagem RGB com uma versão tratada em escala de cinza ou binária;
- analisar a influência de blocos repetidos;
- compreender o papel da chave e do vetor de inicialização;
- verificar que os dados podem ser recuperados pela decifragem.

## Preparação do ambiente

```bash
sudo apt install python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Execução da versão RGB

```bash
python demo_ecb_cbc_rgb.py imagens/bandeira_brasil.png
```

## Execução da versão tratada

```bash
python demo_ecb_cbc_tratada.py imagens/bandeira_brasil.png --modo binario
python demo_ecb_cbc_tratada.py imagens/bandeira_brasil.png --modo cinza
```

## Referência

NIST SP 800-38A — Recommendation for Block Cipher Modes of Operation.

## Aviso

Este projeto é didático. ECB não deve ser usado para proteger dados estruturados, e CBC sozinho não fornece autenticação. Em aplicações novas, prefira modos AEAD, como AES-GCM.
