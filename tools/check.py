#!/usr/bin/env python3
"""Verificação portátil da Agrippa. Gerado pela Norma. Execute da raiz deste checkout."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROJETO = 'site'
MOBILE = False
RISCO_PRODUTO = ()
OBRIGATORIOS = (
    'AGENTS.md',
    'CLAUDE.md',
    't3.json',
    '.github/CODEOWNERS',
    'REVIEW.md',
    'tools/test_check_site.py',
)
ETAPAS = (
    ('Regressão em tools', 'rapido', '.', 300, 'python', '-m', 'unittest', 'discover', '-s', 'tools', '-p', 'test_*.py'),
    ('Jornadas e links', 'rapido', '.', 90, 'python', 'tools/check_site.py', '.'),
)
# A entrada é autocontida. As etapas são argumentos fixos, sem comandos vindos do diff.
RAIZ = Path(__file__).resolve().parents[1]
NOMES = {".env", "key.properties", "play-sa.json", "asc.json", "play.json", "credentials.toml"}
EXTENSOES = (".jks", ".keystore", ".p8", ".p12", ".key", ".pem")
PROTEGIDOS = (".github/", ".agents/", ".devin/", ".codex/", ".claude/", "tools/", "scripts/",
              "test/", "tests/", "testes/", "app/test/", "app/integration_test/", "app/tool/",
              "server/supabase/", "ferramentas/", "evals/", "docs/planos/", "protocolos/", "docs/wiki/raw/",
              "templates/", "agents/", "skills/", "app/lib/l10n/", "app/ios/", "app/android/")
REGRAS = {"agents.md", "review.md", "claude.md", "t3.json", "plugin.json", "perfis.json",
          "codemagic.yaml", ".gitignore", ".gitattributes", "_config.yml", "docs/piloto-melhorias-norma.md", "docs/falhas-agentes.md",
          "catalogo_v3.json", "app/analysis_options.yaml", "app/pubspec.yaml", "app/pubspec.lock"}


def git(*args: str) -> str:
    return subprocess.run(["git", "--no-optional-locks", *args], cwd=RAIZ, check=True,
                          stderr=subprocess.PIPE, stdout=subprocess.PIPE, timeout=30,
                          encoding="utf-8", errors="replace").stdout


def sensivel(nome: str) -> bool:
    partes = nome.lower().replace("\\", "/").split("/")
    fim = partes[-1]
    return ("secrets" in partes or fim in NOMES or
            (fim.startswith(".env.") and fim != ".env.example") or
            (fim.endswith(EXTENSOES) and fim != "extra_roots.pem"))


def critico(nome: str) -> bool:
    normal = nome.lower().replace("\\", "/")
    return (normal in REGRAS or normal.startswith(PROTEGIDOS) or "/golden" in normal or
            any(normal == r or (r.endswith("/") and normal.startswith(r)) for r in RISCO_PRODUTO))


def local(rel: str, diretorio: bool = False) -> None:
    p = RAIZ / rel
    if (not p.is_relative_to(RAIZ) or p.is_symlink() or p.is_junction() or
            p.resolve() != p or not (p.is_dir() if diretorio else p.is_file())):
        raise ValueError(f"Caminho obrigatório ausente ou vinculado: {rel}")


def guarda(base: str | None) -> tuple[str, int]:
    if any(k in os.environ for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")):
        raise ValueError("A verificação exige a cópia Git atual sem redirecionamentos.")
    if Path.cwd().resolve() != RAIZ or Path(git("rev-parse", "--show-toplevel").strip()).resolve() != RAIZ:
        raise ValueError("Use a raiz Git da cópia em trabalho e o tools/check.py dela.")
    for arq in OBRIGATORIOS:
        local(arq)
    for _, _, pasta, _, ferramenta, *argumentos in ETAPAS:
        local(pasta, diretorio=True)
        if ferramenta == "python" and argumentos[0].endswith(".py"):
            local(str(Path(pasta) / argumentos[0]))
        if ferramenta == "python" and "-s" in argumentos:
            local(argumentos[argumentos.index("-s") + 1], diretorio=True)
    rev = git("rev-parse", "--verify", "HEAD").strip()
    if base and not re.fullmatch("[0-9a-fA-F]{7,64}", base):
        raise ValueError("Informe em --base o SHA autorizado, sem nome de branch ou opções.")
    ref = git("rev-parse", "--verify", (base or rev) + "^{commit}").strip()
    nomes = set(git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split("\0")) - {""}
    if git("ls-files", "--unmerged", "-z"):
        raise ValueError("Resolva os conflitos ativos antes de validar.")
    if not nomes:
        raise ValueError("Checkout vazio.")
    if any(map(sensivel, nomes)):
        raise ValueError("Arquivo sensível na lista do Git. Inspecione os nomes localmente.")
    guia = (RAIZ / "AGENTS.md").read_bytes()
    if len(guia) > 12288 or len(guia.decode("utf-8").splitlines()) > 150:
        raise ValueError("AGENTS.md excede 150 linhas ou 12 KiB.")
    if (RAIZ / "CLAUDE.md").read_text(encoding="utf-8").strip() != "@AGENTS.md":
        raise ValueError("A ponte CLAUDE.md deve apontar para AGENTS.md.")
    novos = set(git("ls-files", "--others", "--exclude-standard", "-z").split("\0"))
    # União evita esconder mudança no índice restaurando só a cópia local ou renomeando um teste.
    delta = novos | set(git("diff", "--no-renames", "--name-only", "-z", ref, "--").split("\0"))
    delta.update(git("diff", "--cached", "--no-renames", "--name-only", "-z", ref, "--").split("\0"))
    # Um commit já alterou a regra mesmo se o índice e o disco voltaram ao conteúdo da base.
    if ref != rev:
        delta.update(git("diff", "--no-renames", "--name-only", "-z", ref, rev, "--").split("\0"))
    if any(map(sensivel, delta)):
        raise ValueError("O conjunto de mudanças inclui um caminho sensível. Revisão manual necessária.")
    return rev, sum(1 for nome in delta if critico(nome))


def pendencias() -> bool:
    # No Windows, o gerador pode trocar apenas a quebra de linha sem mudar o blob do Git.
    return bool(git("diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only", "-z", "HEAD", "--")
                or git("diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD", "--")
                or git("ls-files", "--others", "--exclude-standard", "-z")
                or git("ls-files", "--unmerged", "-z"))


def ambiente() -> dict[str, str]:
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", FLUTTER_SUPPRESS_ANALYTICS="true")
    return env


def contar_testes(etapa: tuple, texto: str) -> int | None:
    """Aceita só o resumo final do executor previsto. Zero inclui saída inconclusiva."""
    cmd = etapa[4:7]
    if cmd != ("python", "-m", "unittest") and cmd[:2] != ("flutter", "test"):
        return None
    saida = re.sub(r"\x1b\[[0-9;]*m", "", texto).strip()
    tempo = r"(?:[0-9]+:[0-9]{2}(?::[0-9]{2})? )?"
    if cmd[:2] == ("flutter", "test"):
        resumo = re.search(r"(?m)^" + tempo + r"\+([0-9]{1,9})(?: ~[0-9]+)?: All tests passed!\Z", saida)
    else:
        resumo = re.search(r"(?m)^Ran ([0-9]{1,9}) tests? in [0-9]+(?:\.[0-9]+)?s\s+"
                           r"OK(?: \((?:skipped=[0-9]{1,9}(?:, expected failures=[0-9]{1,9})?"
                           r"|expected failures=[0-9]{1,9})\))?\Z", saida)
    if not resumo:
        return 0
    # Procure também finais truncados de qualquer uma das suítes antes do único sucesso.
    anterior = saida[:resumo.start()]
    if re.search(r"(?m)^[ \t]*(?:Ran\b|OK\b|FAILED\b)|All tests passed!"
                 r"|: (?:Some tests failed|No tests ran|All tests skipped)\b", anterior):
        return 0
    barra = re.compile(tempo + r"\+[0-9]+(?: ~[0-9]+)?(?: -([0-9]+))?(?:: *|$)")
    finais = ("All tests passed!", "Some tests failed", "No tests ran", "All tests skipped")
    for linha in anterior.splitlines():
        msg = linha.strip()
        prefixo = barra.match(msg)
        if prefixo:
            if prefixo[1] and prefixo[1].strip("0"):
                return 0
            msg = msg[prefixo.end():]
        # O nome normal de um teste pode começar com "All tests for ...".
        if msg.startswith(finais) or (msg.startswith(("All", "Some", "No")) and
                                      any(fim.startswith(msg) for fim in finais)):
            return 0
    ignorados = sum(map(int, re.findall(r"=([0-9]+)", resumo[0])))
    return max(0, int(resumo[1]) - ignorados)


def executar(etapa: tuple, env: dict[str, str]) -> dict:
    rotulo, _, pasta, limite, *cmd = etapa
    inicio = time.monotonic()
    if cmd[0] == "python":
        cmd[:1] = [sys.executable, "-B"]
    try:
        p = subprocess.run(cmd, cwd=RAIZ / pasta, env=env, timeout=limite,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        rc = p.returncode
        if rc:
            info = f"saída {rc}. Repetir em {pasta}: {subprocess.list2cmdline(cmd)}"
        else:
            quantidade = contar_testes(etapa, p.stdout)
            if quantidade == 0:
                rc, info = 1, "Suíte sem teste aprovado ou sem resumo conclusivo."
            elif quantidade is not None:
                return dict(nome=rotulo, codigo=0, segundos=round(time.monotonic() - inicio, 2),
                            detalhe=f"{quantidade} teste(s)", testes=quantidade)
            elif m := re.search(r"\b(\d+) idiomas, (\d+) chaves", p.stdout):
                info = f"{m[1]} idiomas, {m[2]} chaves"
            else:
                info = "ok"
    except subprocess.TimeoutExpired:
        rc, info = 124, f"tempo limite de {limite}s"
    except OSError as exc:
        rc, info = 127, f"ferramenta ou diretório indisponível ({type(exc).__name__})"
    return dict(nome=rotulo, codigo=rc, segundos=round(time.monotonic() - inicio, 2), detalhe=info[:240])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("modo", nargs="?", choices=("rapido", "completo", "release"), default="completo")
    ap.add_argument("--json", action="store_true", help="Resumo sem logs brutos.")
    ap.add_argument("--base", help="SHA independente. Havendo mudança de critério, encerra com código 3.")
    ap.add_argument("--revisao", help="No modo completo, comprovar o SHA inteiro em uma cópia limpa.")
    args = ap.parse_args()
    inicio = time.monotonic()
    saida = dict(formato=2, projeto=PROJETO, modo=args.modo, revisao=None, revisao_conferida=False,
                 protegidos=None, etapas=[], aviso="")
    rc = 0
    try:
        revisao, protegidos = guarda(args.base)
        saida.update(revisao=revisao, protegidos=protegidos)
        if args.revisao is not None:
            if args.modo != "completo" or args.revisao.lower() != revisao:
                raise ValueError("Use completo --revisao com o SHA integral do HEAD a comprovar.")
            if pendencias():
                raise ValueError("A prova da revisão exige cópia e índice limpos antes dos testes.")
        saida["etapas"].append(dict(nome="Contrato do checkout", codigo=0,
                                    segundos=round(time.monotonic()-inicio, 2), detalhe="ok"))
        if args.modo == "release" and not MOBILE:
            raise ValueError("Release de aplicativo só se aplica aos projetos móveis.")
        if args.modo == "release":
            if pendencias() or git("rev-parse", "@{upstream}").strip() != revisao:
                raise ValueError("A preparação requer cópia limpa e upstream local sincronizado.")
        env = ambiente()
        for etapa in ETAPAS:
            if args.modo == "rapido" and etapa[1] == "completo":
                continue
            resultado = executar(etapa, env)
            saida["etapas"].append(resultado)
            if not args.json:
                print(f"{'FALHA' if resultado['codigo'] else 'OK'} | {etapa[0]} | {resultado['detalhe']}", flush=True)
            if resultado["codigo"]:
                rc = 1
        if args.revisao is not None and pendencias():
            raise ValueError("A cópia ou o índice mudou durante a prova da revisão.")
        if git("rev-parse", "HEAD").strip() != revisao:
            raise ValueError("A revisão mudou durante os testes. Valide de novo.")
        if args.modo == "release":
            if pendencias() or git("rev-parse", "@{upstream}").strip() != revisao:
                raise ValueError("A cópia ou o upstream local mudou durante a preparação.")
            saida["aviso"] = "Pré-verificação. Exige auditoria, teste físico e aprovação do João. Sem envio."
        if protegidos:
            saida["aviso"] += f" {protegidos} caminho(s) protegido(s). Exigir revisão independente."
            if args.base and not rc:
                rc = 3
        saida["revisao_conferida"] = args.revisao is not None and rc == 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        rc = 2
        saida["aviso"] = str(exc) if isinstance(exc, ValueError) else f"Pré-condição indisponível ({type(exc).__name__})."
    saida.update(estado={0: "PASSOU", 1: "FALHOU", 2: "BLOQUEADO", 3: "REVISAO"}[rc],
                 segundos=round(time.monotonic() - inicio, 2), codigo=rc)
    if args.json:
        print(json.dumps(saida, ensure_ascii=True))
    else:
        print(f"{PROJETO} | {(saida['revisao'] or '?')[:12]} | {args.modo} | {saida['estado']} | {saida['segundos']}s")
        if saida["aviso"]:
            print(saida["aviso"].strip())
    return rc


if __name__ == "__main__":
    sys.exit(main())
