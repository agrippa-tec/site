# Site — `agrippa.tec.br`

Site institucional e páginas de produto da Agrippa Tec — estático
(HTML, CSS, JS puros), sem backend e sem rastreadores. Publicado via
GitHub Pages a partir da branch `main` (raiz, domínio em `CNAME`).

## Estrutura

- `/` — home PT-BR (`index.html`, `style.css`, `site.js`)
- `/en/` e `/es/` — versões em inglês e espanhol (home + Strabo)
- `/strabo/` — landing do Strabo + `/strabo/privacidade/`
- `assets/` — imagens otimizadas, favicons, screenshots de loja
- `tools/gen_images.py` — geração/otimização de imagens
- `/_tmp-*/` — artefatos temporários locais (gitignored; nunca subir)

## Regras Inegociáveis

1. **Público por natureza:** só entra o que já é público (HTML, CSS,
   JS, marca, screenshots de loja, `.well-known` públicos). Nunca
   segredos, documentos internos, dados pessoais ou credenciais.
2. **Paridade multilíngue:** mudança institucional ou de produto que
   afete a home ou `/strabo/` deve manter coerência entre `/`, `/en/`
   e `/es/`.
3. **Identidade visual Agrippa:** paleta pedra + verde `#213E24` +
   terracota `#BA5C3A`, sobriedade ("resultado, não espetáculo", zero
   marketing vazio).
4. **Honestidade de produto:** nunca prometer no site recurso ainda
   inexistente ou alerta com app fechado fora do escopo real.

## Verificação Local

- Servir local (script T3 `Servir site local`):
  `python -m http.server 8000 --bind 127.0.0.1`
- Para alterações visuais ou de layout, conferir de verdade em
  `http://localhost:8000` usando a skill `navegador` (`playwright-cli`),
  validando desktop e mobile e ausência de erros de console/assets
  quebrados.
- Antes de commitar: conferir `git status` (garantir zero `_tmp-*` ou
  arquivos sensíveis) e revisar contra `REVIEW.md`.
- **Workflow Norma T0–T3 e skills em `.agents/skills/`:** `B:\Agrippa\agrippa-norma\AGENTS.md` (na abertura de novo chat — inclusive `oi` — ou em `T2`/`T3`, se `perfis.json` estiver em `t3: null`, consulte `orchestrator_capabilities` e pergunte via `ask_user_question`: usar o modelo atual em tudo ou escolher provedor conectado → modelo para Pesquisador, Planejador e Revisor).
