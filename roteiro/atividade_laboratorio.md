# Atividade de laboratório — ECB e CBC

## Parte 1 — RGB

```bash
python demo_ecb_cbc_rgb.py imagens/bandeira_brasil.png
```

## Parte 2 — Imagem binária

```bash
python demo_ecb_cbc_tratada.py imagens/bandeira_brasil.png --modo binario
```

## Parte 3 — Escala de cinza

```bash
python demo_ecb_cbc_tratada.py imagens/bandeira_brasil.png --modo cinza
```

## Questões

1. Em qual versão o padrão do ECB aparece melhor?
2. Por que a troca da chave não elimina a repetição estrutural do ECB?
3. Qual é o papel do IV no CBC?
4. CBC sozinho garante integridade?
5. Qual relação existe entre blocos repetidos e a visibilidade da imagem?
