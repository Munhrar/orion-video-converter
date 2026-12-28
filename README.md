<img src="banner.png" width="100%">

<p align="center"><strong>Melhora vídeos com IA 100% local no Windows</strong> — upscale quadro a quadro até 2K/4K, HDR simulado, dobrar FPS, lote sem limite e nuvens sincronizadas.<br>Nada sai do seu PC: sem conta, sem assinatura, sem telemetria.</p>

<p align="center">
  <a href="https://github.com/Munhrar/orion-video-converter/releases/download/v1.7/Orion-Video-Converter-Instalador.exe"><strong>⬇️ Baixar o instalador (.exe)</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Munhrar/orion-video-converter/releases/download/v1.7/Orion-Video-Converter-Portatil.zip"><strong>⬇️ Baixar o portátil (.zip)</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/Munhrar/orion-video-converter/releases">Todas as versões</a>
</p>

---

## ✨ O que ele faz

- **Porcentagem nas barras (novo na v1.7)** — contador de porcentagem nas barras de progresso.
- **Atualização silenciosa** — o app fecha o cliente, instala a nova versão sem telas e **reabre sozinho** já atualizado.
- **Mais formatos** — suporte a **.vob** (DVD) e outros formatos de vídeo.
- **Arrastar e soltar nativo** — arraste vídeos ou pastas do Windows direto para a janela do app.
- **Título limpo** — a versão aparece só em **Ajuda → Sobre**.
- **Menu Arquivo/Opções/Ajuda** — com **Atualizações** e **Sobre**, sem chip de versão na tela.
- **Avatar Freya transparente animado** — a Freya controla os motores Real-ESRGAN + RIFE para você.
- **Upgrade limpo** — o instalador atualiza por cima das versões anteriores (mesmo GUID), sem duplicar o programa.
- **Todas as nuvens visíveis com aviso** — OneDrive, Google Drive, Dropbox, MEGA, pCloud, Proton Drive, Box e iCloud aparecem na interface, com aviso quando a pasta sincronizada não é encontrada.
- **Upscale com IA quadro a quadro** — Real-ESRGAN (ncnn/Vulkan, roda na sua placa de vídeo), modelo normal ou anime, para **Full HD, 2K, 4K, 2x ou 4x**.
- **Limpeza de imagem** — redução de ruído (denoise) e nitidez ajustáveis.
- **Presets de cor** — Cinema, Vivo, Preto profundo, HDR vivo e Noite limpa. O "HDR" aqui é **HDR simulado** (realce de contraste/cor), não HDR10 de verdade — vídeo SDR não vira HDR real por mágica.
- **Dobrar FPS** — interpolação de quadros com RIFE (ncnn), para deixar o movimento mais suave.
- **Áudio preservado** — a trilha original é mantida no vídeo final.
- **Lote sem limite** — importe uma pasta inteira, pause/cancele quando quiser; ele **pula os já feitos** e **nunca altera os originais**.
- **Nuvens sem senha** — trabalha direto nas pastas sincronizadas das nuvens acima. Nenhuma senha é pedida; acesso via OAuth exigiria um Client ID próprio do usuário.

## ⬇️ Como baixar e usar

1. Baixe o **[instalador](https://github.com/Munhrar/orion-video-converter/releases/download/v1.7/Orion-Video-Converter-Instalador.exe)** (atalhos + desinstalador, upgrade limpo) **ou** o **[portátil](https://github.com/Munhrar/orion-video-converter/releases/download/v1.7/Orion-Video-Converter-Portatil.zip)** (descompacte e abra o `.exe`).
2. Na **primeira execução**, o app baixa os motores (Real-ESRGAN, RIFE e FFmpeg) das **fontes oficiais**, conferindo o **SHA-256** de cada um. Depois disso, funciona offline.
3. Arraste vídeos ou uma pasta para a janela, escolha resolução/preset e clique em converter. Pronto.

> ⚠️ **Aviso do SmartScreen:** o instalador não tem assinatura digital paga, então o Windows pode mostrar "O Windows protegeu o computador". É o aviso padrão para programas independentes novos: clique em **Mais informações → Executar assim mesmo**. O código-fonte está aberto aqui neste repositório e o `.exe` é gerado publicamente pelo GitHub Actions (aba *Actions*), sem nada escondido.

## 🖥️ Requisitos

- Windows 10 ou 11 (64 bits).
- Placa de vídeo com suporte a **Vulkan** (recomendado para o upscale ser rápido; sem GPU compatível, o processo fica bem mais lento).
- Espaço em disco para os motores (1ª execução) e para os vídeos gerados — 4K ocupa bastante.
- Internet só na primeira execução, para baixar os motores oficiais (e para a atualização automática conferir novidades).

## 🔒 Privacidade

- Processamento **100% local**: seus vídeos não são enviados para servidor nenhum.
- **Sem telemetria**, sem conta, sem rastreamento.
- As nuvens são acessadas só pelas pastas que o cliente oficial de cada serviço já sincroniza no seu PC.

## ⚠️ Limites honestos

- **HDR simulado ≠ HDR10**: é um realce visual, não metadados HDR reais.
- Upscale com IA **reconstrói detalhe plausível** — não recupera informação que nunca existiu na gravação.
- Vídeo longo em 4K leva tempo (quadro a quadro) e gera arquivo grande. Comece por um trecho curto para calibrar.
- Dobrar FPS pode gerar artefatos em movimentos muito rápidos ou cortes bruscos.

## 🧑‍💻 Rodando do código-fonte

O app usa **só a biblioteca padrão do Python** (tkinter/ttk) — nenhuma dependência para instalar:

```bat
python "Orion Video Converter.py"
```

O executável da release é gerado pelo workflow [`.github/workflows/build-windows.yml`](.github/workflows/build-windows.yml) (PyInstaller + Inno Setup, no `windows-2022` do GitHub Actions).

## 📄 Documentação

Veja o [`LEIA-ME.txt`](LEIA-ME.txt) para o guia completo, incluindo as fontes da pesquisa dos motores.

## 🙏 Créditos

- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) — upscale com IA
- [RIFE](https://github.com/hzwer/Practical-RIFE) — interpolação de quadros
- [FFmpeg](https://ffmpeg.org/) — leitura/escrita de vídeo e áudio

## 📜 Licença

[MIT](LICENSE) — use, copie e modifique à vontade, mantendo o aviso de copyright.
