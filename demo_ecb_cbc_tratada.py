#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from PIL import Image, ImageDraw, ImageOps

BLOCO = 16
PAINEL = (500, 500)

def preparar(path: Path, modo: str, limiar: int) -> Image.Image:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert('L')
    if modo == 'binario':
        im = im.point(lambda v: 255 if v >= limiar else 0)
    w,h = im.size
    w2 = ((w+BLOCO-1)//BLOCO)*BLOCO
    if w2 == w: return im
    out = Image.new('L',(w2,h),255); out.paste(im,(0,0)); return out

def cifrar(im):
    dados = im.tobytes()
    if len(dados)%BLOCO: raise ValueError('Quantidade de bytes não múltipla de 16.')
    chave = get_random_bytes(16); iv = get_random_bytes(16)
    return chave, iv, AES.new(chave,AES.MODE_ECB).encrypt(dados), AES.new(chave,AES.MODE_CBC,iv=iv).encrypt(dados)

def imagem(dados,tamanho): return Image.frombytes('L',tamanho,dados)

def mini(im):
    out = im.convert('RGB'); out.thumbnail(PAINEL,Image.Resampling.LANCZOS); return out

def montagem(original,ecb,cbc,destino):
    ims=[mini(original),mini(ecb),mini(cbc)]; titulos=['Imagem preparada','AES-ECB','AES-CBC']
    m,ht=25,40; W=sum(i.width for i in ims)+m*4; H=max(i.height for i in ims)+ht+2*m
    p=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(p); x=m
    for t,i in zip(titulos,ims): d.text((x,m),t,fill='black'); p.paste(i,(x,m+ht)); x+=i.width+m
    p.save(destino)

def estatisticas(im):
    dados=im.tobytes(); blocos=[dados[i:i+BLOCO] for i in range(0,len(dados),BLOCO)]
    total=len(blocos); unicos=len(set(blocos)); return total,unicos,100*(total-unicos)/total if total else 0

def executar(entrada,saida,modo,limiar):
    if not entrada.is_file(): raise FileNotFoundError(entrada)
    saida.mkdir(parents=True,exist_ok=True)
    orig=preparar(entrada,modo,limiar); chave,iv,b_ecb,b_cbc=cifrar(orig)
    im_ecb,im_cbc=imagem(b_ecb,orig.size),imagem(b_cbc,orig.size)
    assert AES.new(chave,AES.MODE_ECB).decrypt(b_ecb)==orig.tobytes()
    assert AES.new(chave,AES.MODE_CBC,iv=iv).decrypt(b_cbc)==orig.tobytes()
    orig.save(saida/'01_original_preparada.png'); im_ecb.save(saida/'02_imagem_ecb.png'); im_cbc.save(saida/'03_imagem_cbc.png')
    montagem(orig,im_ecb,im_cbc,saida/'04_comparacao.png')
    total,unicos,pct=estatisticas(orig)
    (saida/'parametros.txt').write_text(f'Modo: {modo}\nLimiar: {limiar}\nTotal de blocos: {total}\nBlocos distintos: {unicos}\nPercentual repetido: {pct:.2f}%\nChave: {chave.hex()}\nIV: {iv.hex()}\n',encoding='utf-8')
    print(f'Resultados em {saida}')

def limiar_valido(v):
    n=int(v)
    if not 0<=n<=255: raise argparse.ArgumentTypeError('Use 0 a 255.')
    return n

def main():
    p=argparse.ArgumentParser(); p.add_argument('imagem',type=Path); p.add_argument('-o','--saida',type=Path,default=Path('saida_ecb_cbc'))
    p.add_argument('--modo',choices=['binario','cinza'],default='binario'); p.add_argument('--limiar',type=limiar_valido,default=128)
    a=p.parse_args(); executar(a.imagem,a.saida,a.modo,a.limiar)

if __name__=='__main__': main()
