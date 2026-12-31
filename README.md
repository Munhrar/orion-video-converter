<p align="center">
  <img src="banner.png" alt="Orion Video Converter" width="100%">
</p>

<p align="center">
  <img src="logo.png" alt="Emblema Orion" width="96">
</p>

# Orion Video Converter

Melhora de vídeo com IA **100% local no Windows**: upscale quadro a quadro
(Real-ESRGAN), aumento de FPS (RIFE), redução de ruído, nitidez e HDR
simulado — sem limite de lote e com os originais sempre intactos.
**Seus vídeos, quadros e áudios nunca saem do seu PC.**

## Novidade da v1.9 — Freya na nuvem (opcional, desligada por padrão)

No painel da Freya há uma caixinha nova, **desmarcada**:
**"☁ Freya na nuvem (conselho opcional)"** — separada do
"✨ Automático Freya" local, que continua como estava.

- **Automática e gratuita, sem chave e sem conta para você**: nada para
  criar, colar ou configurar. A chave fica só no servidor do Orion.
- Ligando a caixinha, você vê o **aviso de privacidade completo** e três
  botões de ajuda ficam disponíveis — eles só agem **quando você clica**:
  - **☁ Conselho de ajuste** — envia só os dados técnicos do vídeo
    (resolução, duração, FPS, codec) e o objetivo que você escrever
    (ex.: "mandar no WhatsApp"), sem nome nem caminho do arquivo, e a
    Freya sugere o melhor ajuste.
  - **☁ Explicar erro** — envia o texto do erro do log (caminhos do seu
    PC são removidos antes) e ela explica em português simples.
  - **☁ Revisar legenda com a Freya** — você escolhe uma legenda `.srt`
    já gerada no seu PC e ela revisa o texto. O resultado aparece na
    tela/log para você aprovar; o arquivo original **nunca** é
    sobrescrito sozinho.
- **Privacidade, sem letra miúda**: a conversão continua 100% local
  (Real-ESRGAN, RIFE, FFmpeg e Whisper rodam no seu PC). Nenhum vídeo,
  quadro ou áudio é enviado, nunca. Só sai texto curto, só com a opção
  ligada e só no clique. Desmarcou a caixinha, nada é enviado.
- **Limites honestos do serviço gratuito**: 30 pedidos por dia e 5 por
  minuto por instalação, texto de até 12.000 caracteres por pedido. Um
  código anônimo da instalação (que não identifica você) fica no
  `orion-video-config.json` só para esse limite; o serviço do Orion não
  guarda o texto enviado. Sem internet ou com o limite atingido, o app
  avisa em português simples e a conversão segue normal — o conselho é
  um extra, nunca um requisito.

## O que ele faz

- **Upscale com IA** quadro a quadro na placa de vídeo (Real-ESRGAN
  ncnn/Vulkan, qualquer marca): Full HD / 2K / 4K / 2x / 4x, modelo
  normal ou anime.
- **Modo rápido de verdade**: a codificação final roda no encoder da
  placa — NVIDIA (NVENC), AMD (AMF) ou Intel (Quick Sync), detectado e
  testado; sem placa compatível, cai para CPU rápida. Sem IA, a
  conversão é direta, sem extrair quadros.
- **Dobrar FPS com IA** (RIFE): 24→48, 30→60 etc.
- **Freya (Automático local)**: analisa cada vídeo, controla as duas IAs
  e escolhe qualidade, velocidade e formato explicando cada escolha.
- **Ferramentas leves na fila inteira** (só FFmpeg + placa): cortar
  trecho, juntar vídeos, tirar áudio, comprimir para WhatsApp, girar,
  marca d'água de texto, prévia rápida de 5s, legendas automáticas em
  português com Whisper 100% local e desligar o PC ao terminar a fila.
- **Lote sem limite**: importe vídeos soltos ou a pasta toda (com
  subpastas), arraste e solte na janela, acompanhe status e porcentagem
  por vídeo, pause/cancele quando quiser.
- **Nuvens visíveis**: OneDrive, Google Drive, Dropbox, MEGA, pCloud,
  Proton Drive, Box e iCloud Drive aparecem sempre na tela; a instalada
  e logada no Windows fica ativa para importar/enviar pela pasta
  sincronizada, sem login extra dentro do app e sem senha.
- **Atualização silenciosa**: havendo versão nova, o app baixa o
  instalador, fecha, instala sem telas e reabre sozinho já atualizado,
  preservando configurações e motores já baixados.
- Formatos: `.mp4`, `.mkv`, `.mov`, `.avi`, `.webm`, `.m4v`, `.mpg`,
  `.mpeg`, `.wmv`, `.ts`, `.vob`, `.m2ts`, `.mts`, `.flv`, `.3gp`,
  `.ogv`, `.rmvb`. Saída em MP4 ou MKV, áudio original preservado.

## Avisos honestos

- **"HDR" é simulado** por tratamento de cor (pretos profundos,
  contraste, cor viva). Não é HDR de câmera nem gera HDR10/Dolby Vision.
- **Upscale com IA leva tempo**: é quadro a quadro. Numa RTX 2060, um
  vídeo de 1 minuto em 1080p→4K pode levar de vários minutos a dezenas
  de minutos. Teste com um clipe curto primeiro; o app estima antes.
- Na primeira vez, os motores de IA são baixados de fontes oficiais com
  conferência SHA-256 (~500 MB no total com o RIFE). O Whisper das
  legendas baixa ~160 MB uma única vez, só se você usar o recurso.
- O Windows SmartScreen pode avisar na primeira instalação, por o
  instalador não ter assinatura paga: "Mais informações" →
  "Executar assim mesmo".

## Como usar

1. Baixe o **instalador** ou o **portátil** na página de Releases e abra
   o Orion Video Converter.
2. Na primeira vez, clique em **Instalar motores** (download oficial
   com SHA-256 conferido).
3. **Importar pasta toda** ou adicione vídeos (ou arraste para a janela).
4. Deixe o **Automático Freya** decidir, ou ajuste na mão em
   "Melhoria (manual)" — a coluna da direita rola com a rodinha do mouse.
5. **MELHORAR VÍDEOS** — o resultado vai para a pasta de saída escolhida.

## Licenças dos motores

Real-ESRGAN BSD-3-Clause; RIFE ncnn MIT; FFmpeg LGPL/GPL (build
gyan.dev). Código do Orion Video Converter: original.
