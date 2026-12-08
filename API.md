# API v1 da ponte de laboratório

Base: URL HTTPS privada do Tailscale Serve, encaminhada a 127.0.0.1:8765. Todas as rotas /api usam `Authorization: Bearer TOKEN`. A página e seus arquivos estáticos não exigem token e não contêm dados pessoais. Não há CORS habilitado.

`GET /api/v1/health` → 200 `{ "bridge": "0.1.0", "model": "gpt-oss:20b", "ollama": true, "model_available": true }`.

`POST /api/v1/chat` → corpo `{ "persona": "Morgana", "messages": [{ "role": "user", "content": "Oi" }] }`; resposta 200 `{ "reply": "...", "model": "gpt-oss:20b", "persona": "Morgana" }`.

Personalidades Morgana/Todd. Papéis user/assistant, última mensagem user, no máximo 24 mensagens, 8000 caracteres por mensagem, 24000 no conjunto, 128 KiB de corpo. Erros JSON com campo `error`: 400 entrada inválida, 401 token inválido, 404 rota desconhecida, 413 corpo excedido, 429 geração ocupada, 502 falha no Ollama. A ponte serializa gerações e não implementa ferramentas, streaming, persistência no servidor nem GPS. A resposta pode ser interrompida por timeout de 180 s no Ollama. Para integrar a opção E, mantenha o contrato ou introduza uma versão de API nova e um adaptador explícito.
