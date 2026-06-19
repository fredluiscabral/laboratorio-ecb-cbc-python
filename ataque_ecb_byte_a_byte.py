#!/usr/bin/env python3

"""
Ataque didático byte a byte contra um oráculo AES-ECB.

O objetivo não é quebrar o AES. O ataque explora uma aplicação
insegura do ECB:

    AES_ECB(entrada_controlada_pelo_atacante || segredo)

O atacante pode escolher a entrada e observar o texto cifrado,
mas não conhece a chave nem o segredo.
"""

from __future__ import annotations

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


CHAVE_SECRETA = get_random_bytes(16)

MENSAGEM_SECRETA = (
    b"A resposta secreta do laboratorio e: "
    b"ECB revela igualdade entre blocos."
)


def adicionar_padding_pkcs7(
    dados: bytes,
    tamanho_bloco: int,
) -> bytes:
    """Adiciona padding PKCS#7."""
    quantidade = tamanho_bloco - len(dados) % tamanho_bloco

    return dados + bytes([quantidade]) * quantidade


def dividir_em_blocos(
    dados: bytes,
    tamanho_bloco: int,
) -> list[bytes]:
    """Divide uma sequência de bytes em blocos."""
    return [
        dados[inicio:inicio + tamanho_bloco]
        for inicio in range(0, len(dados), tamanho_bloco)
    ]


def oraculo_ecb(entrada_usuario: bytes) -> bytes:
    """
    Função que simula o servidor vulnerável.

    O usuário controla apenas 'entrada_usuario'.
    O segredo é acrescentado automaticamente.
    """
    mensagem = entrada_usuario + MENSAGEM_SECRETA

    mensagem_com_padding = adicionar_padding_pkcs7(
        mensagem,
        AES.block_size,
    )

    cifra = AES.new(
        CHAVE_SECRETA,
        AES.MODE_ECB,
    )

    return cifra.encrypt(mensagem_com_padding)


def descobrir_tamanho_bloco() -> int:
    """Descobre experimentalmente o tamanho do bloco da cifra."""
    tamanho_inicial = len(oraculo_ecb(b""))

    for quantidade in range(1, 128):
        entrada = b"A" * quantidade
        novo_tamanho = len(oraculo_ecb(entrada))

        if novo_tamanho > tamanho_inicial:
            return novo_tamanho - tamanho_inicial

    raise RuntimeError(
        "Não foi possível descobrir o tamanho do bloco."
    )


def verificar_se_ecb(tamanho_bloco: int) -> bool:
    """
    Envia vários blocos iguais.

    Se blocos cifrados se repetirem, é uma forte indicação de ECB.
    """
    entrada = b"A" * (tamanho_bloco * 8)
    texto_cifrado = oraculo_ecb(entrada)

    blocos = dividir_em_blocos(
        texto_cifrado,
        tamanho_bloco,
    )

    return len(blocos) != len(set(blocos))


def descobrir_tamanho_segredo(
    tamanho_bloco: int,
) -> int:
    """
    Descobre quantos bytes existem no segredo observando
    quando o texto cifrado aumenta de tamanho.
    """
    tamanho_inicial = len(oraculo_ecb(b""))

    for quantidade in range(1, tamanho_bloco + 1):
        entrada = b"A" * quantidade
        novo_tamanho = len(oraculo_ecb(entrada))

        if novo_tamanho > tamanho_inicial:
            return tamanho_inicial - quantidade

    raise RuntimeError(
        "Não foi possível descobrir o tamanho do segredo."
    )


def recuperar_segredo(
    tamanho_bloco: int,
    tamanho_segredo: int,
) -> bytes:
    """
    Recupera o segredo comparando blocos cifrados.

    Para cada posição:
    1. alinha o próximo byte desconhecido no fim de um bloco;
    2. testa todos os 256 valores possíveis;
    3. procura qual teste produz o mesmo bloco cifrado.
    """
    descoberto = bytearray()

    for indice in range(tamanho_segredo):
        indice_bloco = indice // tamanho_bloco

        quantidade_prefixo = (
            tamanho_bloco
            - 1
            - indice % tamanho_bloco
        )

        prefixo = b"A" * quantidade_prefixo

        texto_alvo = oraculo_ecb(prefixo)

        inicio_bloco = indice_bloco * tamanho_bloco
        fim_bloco = inicio_bloco + tamanho_bloco

        bloco_alvo = texto_alvo[
            inicio_bloco:fim_bloco
        ]

        tabela: dict[bytes, int] = {}

        for tentativa in range(256):
            entrada_teste = (
                prefixo
                + bytes(descoberto)
                + bytes([tentativa])
            )

            texto_teste = oraculo_ecb(entrada_teste)

            bloco_teste = texto_teste[
                inicio_bloco:fim_bloco
            ]

            tabela[bloco_teste] = tentativa

        if bloco_alvo not in tabela:
            raise RuntimeError(
                "Não foi possível recuperar o próximo byte."
            )

        proximo_byte = tabela[bloco_alvo]
        descoberto.append(proximo_byte)

        texto_parcial = descoberto.decode(
            "utf-8",
            errors="replace",
        )

        print(
            f"\rRecuperado: {texto_parcial}",
            end="",
            flush=True,
        )

    print()

    return bytes(descoberto)


def main() -> None:
    print("Ataque didático byte a byte contra AES-ECB")
    print()

    tamanho_bloco = descobrir_tamanho_bloco()

    print(
        f"Tamanho do bloco descoberto: "
        f"{tamanho_bloco} bytes"
    )

    usa_ecb = verificar_se_ecb(tamanho_bloco)

    print(
        "Modo ECB detectado: "
        f"{'sim' if usa_ecb else 'não'}"
    )

    if not usa_ecb:
        raise SystemExit(
            "O ataque depende de o oráculo utilizar ECB."
        )

    tamanho_segredo = descobrir_tamanho_segredo(
        tamanho_bloco
    )

    print(
        f"Tamanho do segredo: "
        f"{tamanho_segredo} bytes"
    )

    print()
    print("Iniciando recuperação...")

    segredo = recuperar_segredo(
        tamanho_bloco,
        tamanho_segredo,
    )

    print()
    print("Segredo recuperado:")
    print(segredo.decode("utf-8"))


if __name__ == "__main__":
    main()