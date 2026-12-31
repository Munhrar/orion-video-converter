# -*- coding: utf-8 -*-
"""Teste local com serviço falso (mock): nenhuma rede de verdade é chamada.

Rodar nesta pasta:  python -m unittest -v test_freya_nuvem_video
"""

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import freya_nuvem_video as fnv

URL_FALSA = "https://servico-falso.invalid/freya"


class RespostaFalsa:
    def __init__(self, dados):
        self._corpo = json.dumps(dados).encode("utf-8")

    def read(self):
        return self._corpo

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TesteFreyaNuvemVideo(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.config = Path(self._tmp.name) / "orion-video-config.json"
        fnv.definir_freya_nuvem_ativa(False)  # padrão: desligado

    def tearDown(self):
        fnv.definir_freya_nuvem_ativa(False)
        self._tmp.cleanup()

    def test_sucesso_envia_so_texto_e_persiste_id(self):
        pedidos = []

        def servico_falso(pedido, timeout=None):
            pedidos.append(pedido)
            return RespostaFalsa({"ok": True, "resposta": "Use o preset WhatsApp."})

        with mock.patch.object(fnv, "FREYA_NUVEM_URL", URL_FALSA), \
                mock.patch.object(fnv.urllib.request, "urlopen", servico_falso):
            resposta = fnv.conselho_video(
                "Resolução: 1920x1080\nObjetivo da pessoa: mandar no WhatsApp",
                ativa=True, caminho_config=self.config,
            )
            # Segunda chamada reaproveita o mesmo id guardado na config.
            fnv.revisar_legenda(
                "1\n00:00:01,000 --> 00:00:02,000\nOlá, mundo",
                ativa=True, caminho_config=self.config,
            )

        self.assertEqual(resposta, "Use o preset WhatsApp.")
        self.assertEqual(len(pedidos), 2)
        corpos = [json.loads(p.data.decode("utf-8")) for p in pedidos]
        for pedido, corpo in zip(pedidos, corpos):
            self.assertEqual(pedido.get_method(), "POST")
            self.assertEqual(pedido.full_url, URL_FALSA)
            # Só estas quatro chaves: sem vídeo, sem quadro, sem chave.
            self.assertEqual(set(corpo), {"app", "acao", "texto", "instalacao"})
            self.assertEqual(corpo["app"], "orion-video-converter")
        self.assertEqual(corpos[0]["acao"], "conselho-video")
        self.assertEqual(corpos[1]["acao"], "revisar-legenda")
        self.assertEqual(corpos[0]["instalacao"], corpos[1]["instalacao"])
        guardado = json.loads(self.config.read_text(encoding="utf-8"))
        self.assertEqual(guardado["freya_nuvem_instalacao"], corpos[0]["instalacao"])

    def test_erro_amigavel_limite_e_sem_conexao(self):
        corpo_erro = json.dumps({
            "ok": False, "codigo": "limite",
            "mensagem": "Você já usou a Freya bastante hoje. Amanhã ela volta.",
        }).encode("utf-8")
        http_429 = urllib.error.HTTPError(
            URL_FALSA, 429, "Too Many Requests", None, io.BytesIO(corpo_erro)
        )
        with mock.patch.object(fnv, "FREYA_NUVEM_URL", URL_FALSA), \
                mock.patch.object(fnv.urllib.request, "urlopen", side_effect=http_429):
            with self.assertRaises(fnv.FreyaNuvemErro) as ctx:
                fnv.explicar_erro_video("erro qualquer", ativa=True,
                                        caminho_config=self.config)
        self.assertIn("Amanhã ela volta", str(ctx.exception))

        sem_rede = urllib.error.URLError("sem internet")
        with mock.patch.object(fnv, "FREYA_NUVEM_URL", URL_FALSA), \
                mock.patch.object(fnv.urllib.request, "urlopen", side_effect=sem_rede):
            with self.assertRaises(fnv.FreyaNuvemErro) as ctx:
                fnv.conselho_video("Resolução: 1280x720", ativa=True,
                                   caminho_config=self.config)
        self.assertIn("conversão continua normal", str(ctx.exception))

    def test_desligado_por_padrao_nao_chama_rede_nem_cria_config(self):
        with mock.patch.object(fnv.urllib.request, "urlopen") as urlopen:
            with self.assertRaises(fnv.FreyaNuvemDesligada):
                fnv.conselho_video("Resolução: 1920x1080",
                                   caminho_config=self.config)
            with self.assertRaises(fnv.FreyaNuvemDesligada):
                fnv.explicar_erro_video("erro", ativa=False,
                                        caminho_config=self.config)
            with self.assertRaises(fnv.FreyaNuvemDesligada):
                fnv.revisar_legenda("legenda", caminho_config=self.config)
        urlopen.assert_not_called()
        self.assertFalse(self.config.exists())

    def test_url_publicada_e_a_do_servico_orion(self):
        # URL publicada em 31/12/2026 (sem chave no cliente).
        self.assertEqual(
            fnv.FREYA_NUVEM_URL,
            "https://orion-freya-nuvem.cmteduandrade.workers.dev/freya")
        capturado = {}
        def servico_falso(pedido, timeout=None):
            capturado["url"] = pedido.full_url
            return RespostaFalsa({"ok": True, "resposta": "Conselho."})
        with mock.patch.object(fnv.urllib.request, "urlopen", servico_falso):
            fnv.conselho_video("Resolução: 1920x1080", ativa=True,
                               caminho_config=self.config)
        self.assertEqual(capturado["url"], fnv.FREYA_NUVEM_URL)

    def test_dados_tecnicos_sem_nome_nem_caminho_e_erro_sem_caminho(self):
        texto = fnv.montar_dados_tecnicos(
            {"largura": 1920, "altura": 1080, "fps": 30, "duracao": 95,
             "codec": "h264", "audio": True, "legenda": False,
             "nome": "aniversario-da-familia.mp4",
             "caminho": r"C:\Users\Daniel\Videos\aniversario-da-familia.mp4"},
            objetivo="guardar em 4K",
        )
        self.assertIn("1920x1080", texto)
        self.assertIn("guardar em 4K", texto)
        self.assertNotIn("aniversario", texto)
        self.assertNotIn("Daniel", texto)

        capturado = {}

        def servico_falso(pedido, timeout=None):
            capturado.update(json.loads(pedido.data.decode("utf-8")))
            return RespostaFalsa({"ok": True, "resposta": "Faça assim..."})

        with mock.patch.object(fnv, "FREYA_NUVEM_URL", URL_FALSA), \
                mock.patch.object(fnv.urllib.request, "urlopen", servico_falso):
            fnv.explicar_erro_video(
                r"ffmpeg falhou em C:\Users\Daniel\Videos\filme.mp4 (código 1)",
                ativa=True, caminho_config=self.config,
            )
        self.assertEqual(capturado["acao"], "explicar-erro-video")
        self.assertNotIn("Daniel", capturado["texto"])
        self.assertIn("[caminho no PC]", capturado["texto"])

    def test_legenda_grande_demais_nao_chama_rede(self):
        with mock.patch.object(fnv, "FREYA_NUVEM_URL", URL_FALSA), \
                mock.patch.object(fnv.urllib.request, "urlopen") as urlopen:
            with self.assertRaises(fnv.FreyaNuvemErro) as ctx:
                fnv.revisar_legenda("a" * (fnv.MAX_TEXTO + 1), ativa=True,
                                    caminho_config=self.config)
        urlopen.assert_not_called()
        self.assertIn("trecho importante", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
