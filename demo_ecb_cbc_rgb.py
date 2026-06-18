#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from PIL import Image, ImageDraw, ImageOps

BLOCO = 16
PAINEL = (500, 500)

def preparar(path: Path) -> Image.Image:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
    w, h = im.size
    w2 = ((w + BLOCO - 1) // BLOCO) * BLOCO
    if w2 == w:
        return im
    out = Image.new('RGB', (w2, h), 'white')
    out.paste(im, (0, 0))
    return out

def cifrar(im: Image.Image):
    dados = im.tobytes()
    if len(dados) % BLOCO:
        raise ValueError('Quantidade de bytes não múltipla de 16.')
    chave = get_random_bytes(16)
    iv = get_random_bytes(16)
    ecb = AES.new(chave, AES.MODE_ECB).encrypt(dados)
    cbc = AES.new(chave, AES.MODE_CBC, iv=iv).encrypt(dados)
    return chave, iv, ecb, cbc

def imagem(dados: bytes, tamanho):
    return Image.frombytes('RGB', tamanho, dados)

def mini(im):
    out = im.copy(); out.thumbnail(PAINEL, Image.Resampling.LANCZOS); return out

def montagem(original, ecb, cbc, destino):
    ims = [mini(original), mini(ecb), mini(cbc)]
    titulos = ['Original RGB', 'AES-ECB', 'AES-CBC']
    m, ht = 25, 40
    W = sum(i.width for i in ims) + m*(len(ims)+1)
    H = max(i.height for i in ims) + ht + 2*m
    p = Image.new('RGB', (W,H), 'white'); d = ImageDraw.Draw(p)
    x = m
    for t,i in zip(titulos, ims):
        d.text((x,m), t, fill='black'); p.paste(i, (x,m+ht)); x += i.width+m
    p.save(destino)

def estatisticas(im):
    dados = im.tobytes()
    blocos = [dados[i:i+BLOCO] for i in range(0,len(dados),BLOCO)]
    total = len(blocos); distintos = len(set(blocos)); repetidos = total-distintos
    return total, distintos, repetidos, 100*repetidos/total if total else 0

def executar(entrada: Path, saida: Path):
    if not entrada.is_file(): raise FileNotFoundError(entrada)
    saida.mkdir(parents=True, exist_ok=True)
    orig = preparar(entrada)
    chave, iv, b_ecb, b_cbc = cifrar(orig)
    im_ecb, im_cbc = imagem(b_ecb, orig.size), imagem(b_cbc, orig.size)
    assert AES.new(chave,AES.MODE_ECB).decrypt(b_ecb) == orig.tobytes()
    assert AES.new(chave,AES.MODE_CBC,iv=iv).decrypt(b_cbc) == orig.tobytes()
    orig.save(saida/'01_original_rgb.png')
    im_ecb.save(saida/'02_ecb_rgb.png')
    im_cbc.save(saida/'03_cbc_rgb.png')
    montagem(orig, im_ecb, im_cbc, saida/'04_comparacao_rgb.png')
    total, dist, rep, pct = estatisticas(orig)
    (saida/'parametros_rgb.txt').write_text(
        f'Dimensões: {orig.width} x {orig.height}\nTotal de blocos: {total}\nBlocos distintos: {dist}\nBlocos repetidos: {rep}\nPercentual repetido: {pct:.2f}%\nChave: {chave.hex()}\nIV: {iv.hex()}\n', encoding='utf-8')
    print(f'Resultados em {saida}')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('imagem', type=Path)
    p.add_argument('-o','--saida', type=Path, default=Path('saida_ecb_cbc_rgb'))
    a = p.parse_args(); executar(a.imagem, a.saida)

if __name__ == '__main__': main()
