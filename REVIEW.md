# REVIEW.md — Site (`agrippa.tec.br`)

Regras para revisão de mudanças no site público da Agrippa.

## Violações obrigatórias de reportar

1. **Conteúdo interno ou sensível exposto** — este repo é público via
   GitHub Pages. Nenhum dado interno ("O que só a empresa sabe"),
   segredo, token, pasta `_tmp-*` ou credencial pode entrar.
2. **Asset ou link quebrado** — referências relativas a imagens, CSS,
   JS, favicon, `/strabo/privacidade/` ou links entre `/`, `/en/` e
   `/es/` devem apontar para arquivos existentes.
3. **Desalinhamento entre idiomas** — mudança factual (preço, loja,
   funcionalidade, política de privacidade) aplicada só em PT-BR
   deixando `/en/` ou `/es/` desatualizados.
4. **Promessa falsa de produto** — texto prometendo recurso que não
   existe no app ou contradizendo a política de honestidade de dado.
5. **Dependência pesada ou rastreador** — o site é estático, rápido e
   sem rastreadores; não adicionar trackers ou frameworks pesados sem
   aprovação explícita do João.
