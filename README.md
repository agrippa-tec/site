# agrippa.tec.br (`agrippa-tec/site`)

Site institucional e páginas de produto da **Agrippa Tec** — 100% estático (HTML, CSS e JS puros), sem backend e sem rastreadores. Publicado via **GitHub Pages** a partir da branch `main` em [`https://agrippa.tec.br`](https://agrippa.tec.br).

---

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| [`index.html`](index.html) · [`style.css`](style.css) · [`site.js`](site.js) | Home institucional em PT-BR |
| `en/` e `es/` | Versões completas em inglês e espanhol (home + Strabo) |
| `strabo/` | Landing page do app Strabo + `/strabo/privacidade/` (exigida pelas lojas) |
| `excluir-conta/` · `e/` · `teste/` | Páginas auxiliares (exclusão de conta, convites/links e páginas de apoio) |
| `.well-known/` | Arquivos públicos de verificação/deep links |
| `assets/` | Imagens otimizadas, favicons e screenshots de loja |
| `tools/` | Utilitários locais de geração e otimização de imagens (`gen_images.py`) |
| `CNAME` | Domínio customizado do GitHub Pages (`agrippa.tec.br`) |
| [`AGENTS.md`](AGENTS.md) · [`CLAUDE.md`](CLAUDE.md) · [`REVIEW.md`](REVIEW.md) | Regras de identidade, paridade multilíngue e checklist de revisão |

---

## Regras do repositório

- **Público por natureza:** só entra o que já é público (HTML, CSS, JS, marca e screenshots). Nunca segredos, dados pessoais, credenciais ou pastas `_tmp-*`.
- **Paridade multilíngue:** ajustes na home ou em `/strabo/` preservam coerência entre `/`, `/en/` e `/es/`.
- **Identidade visual Agrippa:** paleta pedra + verde `#213E24` + terracota `#BA5C3A`, linguagem sóbria e honesta.

---

## Conferência local e deploy

Servir localmente antes de commitar:
```bash
python -m http.server 8000 --bind 127.0.0.1
```
Abrir `http://localhost:8000` (desktop e mobile) para confirmar layout e ausência de erros de console ou assets quebrados.

- **Deploy:** GitHub Pages automático a partir da branch `main` (raiz). DNS no registro.br aponta `agrippa.tec.br` (registros A) e `www.agrippa.tec.br` → `agrippa-tec.github.io` (CNAME).
- **Workflow:** segue a **Norma v0.3** (`B:\Agrippa\agrippa-norma\AGENTS.md` · PDF em `B:\Agrippa\agrippa-norma\docs\NORMA-estrutura-v0.3.pdf`).
