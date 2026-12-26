# Padrão de captura em alta qualidade (fotos e vídeos de prova)

Pedido do Gustavo em 2026-12-16: as fotos/vídeos estavam borrados,
parecendo imagem em 720p. Causa encontrada: captura em 1280x800 e,
principalmente, vídeo re-comprimido a ~81 kbps / 12 fps.

Daqui pra frente, TODA foto/vídeo de progresso ou prova usa:

- **Tela de captura: 1920x1200** (Xvfb `-screen 0 1920x1200x24`),
  fontes um pouco maiores (tk scaling 1.5) pra texto legível.
- **Foto: PNG em 1920x1200, sem redução** (scrot direto, nada de
  encolher pra 1280 nem converter pra JPG).
- **Vídeo: H.264, 1920x1200, 30 fps, crf 15, preset medium,
  maxrate 12M** — sem downscale e sem re-compressão posterior.
  Áudio AAC 128 kbps quando houver voz.
- Relógio sempre real de Brasília, sem modo demo, sem reciclar
  screenshot antigo.

Aviso: o WhatsApp pode comprimir foto/vídeo no envio e borrar de
novo. O arquivo original guardado aqui é o nítido; se borrar no
WhatsApp, enviar como documento ou por link (Drive) só com o
"pode" do Gustavo.
