# -*- coding: utf-8 -*-
"""Freya na nuvem do Orion Video Converter — SOMENTE conselho opcional.

Regra central deste módulo (análise, seção 4): a conversão continua 100%
local e a promessa "nada sai do seu PC" continua valendo para o vídeo.
Nenhum vídeo, quadro ou áudio é enviado — nunca. Só sai TEXTO, e só quando
a pessoa liga a opção (desligada por padrão) e clica num botão de ajuda:

- dados técnicos do vídeo (resolução, duração, FPS, codec) p/ conselho;
- o texto de um erro, p/ explicação em português simples;
- o texto de uma legenda já gerada localmente, p/ revisão.

Sem chave, sem conta, sem configuração para o cliente: a chave fica só no
servidor. Só biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

APP_ID = "orion-video-converter"

# URL publicada do serviço (único lugar).
FREYA_NUVEM_URL = "https://orion-freya-nuvem.cmteduandrade.workers.dev/freya"

# Flag da opção: DESLIGADA por padrão. A interface só liga depois que a
# pessoa marcar a caixinha do conselho na nuvem (separada do "Automático
# Freya" local, que continua como está). Desligada = zero rede, zero envio.
FREYA_NUVEM_ATIVA = False

MAX_TEXTO = 12000  # mesmo teto do serviço; acima disso, pedir um trecho
_CHAVE_CONFIG_ID = "freya_nuvem_instalacao"

ROTULO_OPCAO_NUVEM = "Pedir conselho à Freya na nuvem (opcional)"

AVISO_PRIVACIDADE_FREYA_NUVEM = (
    "O conselho da Freya na nuvem é opcional e vem desligado. A conversão "
    "continua 100% no seu PC: nenhum vídeo, quadro ou áudio sai daqui, "
    "nunca. Só se você ligar esta opção e clicar num botão de ajuda é que "
    "um texto curto é enviado ao serviço do Orion — os dados técnicos do "
    "vídeo (resolução, duração, FPS), o texto de um erro ou o texto da "
    "legenda que você pedir para revisar. É de graça, sem conta e sem "
    "chave, com um limite de pedidos por dia. O serviço do Orion não "
    "guarda esse texto. Desligando a opção, nada é enviado."
)

_ERRO_SEM_CONEXAO = (
    "Não consegui falar com a Freya na nuvem agora (sem internet ou "
    "serviço ocupado). Sua conversão continua normal, 100% no seu PC — "
    "tente o conselho de novo daqui a pouco."
)


class FreyaNuvemErro(Exception):
    """Erro já em português simples, pronto para mostrar na tela."""


class FreyaNuvemDesligada(FreyaNuvemErro):
    """A opção está desligada: nada foi enviado (nem rede foi chamada)."""


def definir_freya_nuvem_ativa(ativa: bool) -> bool:
    """Liga/desliga a opção (a interface chama ao marcar a caixinha)."""
    global FREYA_NUVEM_ATIVA
    FREYA_NUVEM_ATIVA = bool(ativa)
    return FREYA_NUVEM_ATIVA


def caminho_config_padrao() -> Path:
    """Arquivo de config do app (o mesmo orion-video-config.json)."""
    if getattr(sys, "frozen", False):  # .exe do PyInstaller
        base = Path(sys.executable).parent
    else:
        base = Path(__file__).resolve().parent
    return base / "orion-video-config.json"


def _id_valido(valor) -> bool:
    return (
        isinstance(valor, str)
        and 8 <= len(valor) <= 64
        and re.fullmatch(r"[A-Za-z0-9_-]+", valor) is not None
    )


def id_instalacao_anonimo(caminho_config=None) -> str:
    """Id anônimo desta instalação, gerado uma vez e guardado na config.

    Não identifica a pessoa nem o PC: serve só para o limite gratuito de
    pedidos por dia/minuto no servidor. Preserva as outras chaves que já
    existirem no orion-video-config.json.
    """
    caminho = Path(caminho_config) if caminho_config else caminho_config_padrao()
    dados = {}
    if caminho.is_file():
        try:
            dados = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise FreyaNuvemErro(
                "Não consegui ler o arquivo de configurações do Orion, "
                "então não pedi o conselho. Sua conversão não foi afetada."
            ) from None
        if not isinstance(dados, dict):
            raise FreyaNuvemErro(
                "O arquivo de configurações do Orion está num formato "
                "inesperado, então não pedi o conselho. Sua conversão "
                "não foi afetada."
            )
    atual = dados.get(_CHAVE_CONFIG_ID)
    if _id_valido(atual):
        return atual
    novo = "inst-" + uuid.uuid4().hex  # 37 caracteres, dentro do teto do serviço
    dados[_CHAVE_CONFIG_ID] = novo
    try:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        temporario = caminho.with_name(caminho.name + ".tmp-" + uuid.uuid4().hex[:8])
        temporario.write_text(
            json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        temporario.replace(caminho)
    except OSError:
        raise FreyaNuvemErro(
            "Não consegui guardar a configuração do conselho da Freya, "
            "então não pedi nada à nuvem. Sua conversão não foi afetada."
        ) from None
    return novo


def montar_dados_tecnicos(info: dict, objetivo: str = "") -> str:
    """Texto de conselho a partir do dict de sondar() — só dados técnicos.

    Lista branca de propósito: nome do arquivo, caminho e qualquer outra
    chave do dict ficam de fora, mesmo se um dia sondar() ganhar campos
    novos. `objetivo` é o que a pessoa escreveu ("quero mandar no
    WhatsApp", "quero guardar em 4K").
    """
    info = info or {}
    linhas = []
    largura, altura = info.get("largura"), info.get("altura")
    if largura and altura:
        linhas.append(f"Resolução: {int(largura)}x{int(altura)}")
    if info.get("duracao"):
        seg = int(round(float(info["duracao"])))
        linhas.append(f"Duração: {seg // 60} min {seg % 60:02d} s")
    if info.get("fps"):
        linhas.append(f"FPS: {float(info['fps']):.0f}")
    codec = str(info.get("codec") or "").strip()[:40]
    if codec:
        linhas.append(f"Codec: {codec}")
    linhas.append(f"Tem áudio: {'sim' if info.get('audio') else 'não'}")
    linhas.append(
        f"Tem legenda embutida: {'sim' if info.get('legenda') else 'não'}"
    )
    objetivo = str(objetivo or "").strip()
    if objetivo:
        linhas.append(f"Objetivo da pessoa: {objetivo}")
    return "\n".join(linhas)


def _remover_caminhos(texto: str) -> str:
    """Tira caminhos do PC do texto de erro antes de enviar.

    Erro de motor costuma trazer C:\\Users\\nome\\... — isso não ajuda a
    Freya a explicar e não precisa sair do PC.
    """
    texto = re.sub(r"[A-Za-z]:\\(?:[^\\\s\"']+\\)*[^\\\s\"']*", "[caminho no PC]", texto)
    texto = re.sub(r"\\\\[^\s\"']+", "[caminho no PC]", texto)
    texto = re.sub(r"/(?:home|Users)/[^\s\"']+", "[caminho no PC]", texto)
    return texto


def _validar_texto(texto, o_que: str) -> str:
    texto = str(texto or "").strip()
    if not texto:
        raise FreyaNuvemErro(f"Nenhum texto de {o_que} para enviar à Freya.")
    if len(texto) > MAX_TEXTO:
        raise FreyaNuvemErro(
            f"Esse texto é grande demais para a Freya gratuita (máximo "
            f"{MAX_TEXTO} caracteres). Selecione só o trecho importante "
            f"e tente de novo — nada foi enviado."
        )
    return texto


def _mensagem_do_servidor(corpo: bytes) -> str:
    try:
        dados = json.loads(corpo.decode("utf-8", errors="replace"))
    except ValueError:
        return ""
    if isinstance(dados, dict) and isinstance(dados.get("mensagem"), str):
        return dados["mensagem"].strip()[:500]
    return ""


def _pedir(acao: str, texto: str, o_que: str, *, ativa, caminho_config,
           instalacao, timeout) -> str:
    # 1) Desligado por padrão: nem rede, nem config, nem id.
    if ativa is None:
        ativa = FREYA_NUVEM_ATIVA
    if not ativa:
        raise FreyaNuvemDesligada(
            "O conselho da Freya na nuvem está desligado, então nada foi "
            "enviado. Ligue a opção no painel da Freya se quiser pedir."
        )
    # 2) Texto válido antes de qualquer rede (URL publicada no topo).
    texto = _validar_texto(texto, o_que)
    if instalacao is None:
        instalacao = id_instalacao_anonimo(caminho_config)
    elif not _id_valido(instalacao):
        raise FreyaNuvemErro(
            "Identificador da instalação inválido; não pedi o conselho. "
            "Sua conversão não foi afetada."
        )
    # 3) Só texto, sem chave: {app, acao, texto, instalacao}.
    corpo = json.dumps(
        {"app": APP_ID, "acao": acao, "texto": texto, "instalacao": instalacao},
        ensure_ascii=False,
    ).encode("utf-8")
    pedido = urllib.request.Request(
        FREYA_NUVEM_URL,
        data=corpo,
        method="POST",
        headers={
            "content-type": "application/json; charset=utf-8",
            "user-agent": "OrionVideoConverter/FreyaNuvem",
        },
    )
    try:
        with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
            bruto = resposta.read()
    except urllib.error.HTTPError as e:
        # Limite do dia, serviço ocupado etc.: a mensagem do servidor já
        # vem em português simples; sem ela, usa a nossa.
        try:
            mensagem = _mensagem_do_servidor(e.read())
        except Exception:
            mensagem = ""
        raise FreyaNuvemErro(mensagem or _ERRO_SEM_CONEXAO) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise FreyaNuvemErro(_ERRO_SEM_CONEXAO) from None
    try:
        dados = json.loads(bruto.decode("utf-8", errors="replace"))
    except ValueError:
        dados = None
    if not isinstance(dados, dict) or not dados.get("ok"):
        mensagem = ""
        if isinstance(dados, dict) and isinstance(dados.get("mensagem"), str):
            mensagem = dados["mensagem"].strip()[:500]
        raise FreyaNuvemErro(mensagem or _ERRO_SEM_CONEXAO)
    resposta = str(dados.get("resposta") or "").strip()
    if not resposta:
        raise FreyaNuvemErro(_ERRO_SEM_CONEXAO)
    return resposta


def conselho_video(dados_tecnicos_texto: str, *, ativa=None,
                   caminho_config=None, instalacao=None, timeout=30) -> str:
    """Conselho de ajuste a partir SÓ dos dados técnicos (texto).

    Monte o texto com montar_dados_tecnicos(sondar(video), objetivo) —
    nunca passe nome/caminho do arquivo. Só chamar no clique da pessoa,
    com a opção ligada (`ativa=True` ou definir_freya_nuvem_ativa(True)).
    """
    return _pedir(
        "conselho-video", dados_tecnicos_texto, "dados técnicos",
        ativa=ativa, caminho_config=caminho_config,
        instalacao=instalacao, timeout=timeout,
    )


def explicar_erro_video(texto: str, *, ativa=None, caminho_config=None,
                        instalacao=None, timeout=30) -> str:
    """Explica um erro em português simples, passo a passo.

    Caminhos do PC são removidos do texto antes do envio. Só chamar no
    clique da pessoa, com a opção ligada.
    """
    return _pedir(
        "explicar-erro-video", _remover_caminhos(str(texto or "")), "erro",
        ativa=ativa, caminho_config=caminho_config,
        instalacao=instalacao, timeout=timeout,
    )


def revisar_legenda(texto: str, *, ativa=None, caminho_config=None,
                    instalacao=None, timeout=30) -> str:
    """Revisa o TEXTO de uma legenda já gerada localmente (Whisper local).

    Só o texto vai; o vídeo e o áudio ficam no PC. Legenda longa: mandar
    um trecho de até 12.000 caracteres por vez. A interface deve mostrar
    o resultado para a pessoa aprovar — nunca sobrescrever o .srt
    original sozinha.
    """
    return _pedir(
        "revisar-legenda", texto, "legenda",
        ativa=ativa, caminho_config=caminho_config,
        instalacao=instalacao, timeout=timeout,
    )
