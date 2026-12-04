# Avisos de versões do Anon Multichat

Os avisos são executados somente neste repositório público de downloads, no workflow `Avisos do Anon Multichat`, quando uma release é publicada. O repositório privado de código não envia avisos duplicados.

- Secret de Actions: `ANON_MULTICHAT_DISCORD_WEBHOOK`, criado exclusivamente para o canal **anon-multichat**.
- Variável de Actions: `ANON_MULTICHAT_DISCORD_CHANNEL_ID`, com o ID desse canal.
- O endereço do webhook nunca deve ser salvo em arquivos, comentários, releases ou no aplicativo.
- Antes de publicar uma mensagem, o workflow consulta o webhook e confere seu canal. Um canal diferente bloqueia o envio. Menções automáticas ficam desabilitadas.
- Após configurar, é possível executar manualmente o workflow para anunciar a release pública mais recente.

Não reutilize o webhook ou os secrets do Multistream. Para trocar o destino, substitua o secret e confira a variável do canal no GitHub.
