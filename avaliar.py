#!/usr/bin/env python3
"""Kit de avaliação LGPD + ISO 27001.

Lê um questionário respondido, calcula a maturidade por tema da ISO/IEC 27001:2022,
por função do NIST CSF 2.0 e por artigo da LGPD, e gera um relatório em Markdown
com gráficos e a lista de lacunas priorizadas.

Uso:
    python avaliar.py exemplos/respostas_exemplo.yaml --saida relatorio_exemplo
    python avaliar.py --gerar-modelo minhas_respostas.yaml
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

import yaml

BASE = Path(__file__).resolve().parent
MAPA_PADRAO = BASE / "dados" / "controles.yaml"
META = 2  # nível "Definido"
NOTA_MAX = 3
TEMAS_ORDEM = ["Cláusulas de gestão", "Organizacional", "Pessoas", "Físico", "Tecnológico"]
FUNCOES_ORDEM = ["GV", "ID", "PR", "DE", "RS", "RC"]
RE_ARTIGO = re.compile(r"Art\.\s*(\d+)")


class ErroValidacao(Exception):
    """Erro em um arquivo de entrada, com mensagem pronta para o usuário."""


# ---------------------------------------------------------------- leitura


def carregar_yaml(caminho: Path) -> dict:
    try:
        with open(caminho, encoding="utf-8") as f:
            dados = yaml.safe_load(f)
    except FileNotFoundError:
        raise ErroValidacao(f"Arquivo não encontrado: {caminho}")
    except yaml.YAMLError as e:
        raise ErroValidacao(f"YAML inválido em {caminho}: {e}")
    if not isinstance(dados, dict):
        raise ErroValidacao(f"{caminho} deve conter um mapa YAML no nível principal.")
    return dados


def artigo_lgpd(ref: str) -> int:
    """'Art. 50, §2º, I, g' -> 50"""
    m = RE_ARTIGO.search(ref)
    if not m:
        raise ErroValidacao(f"Referência à LGPD sem número de artigo: '{ref}'")
    return int(m.group(1))


def carregar_mapa(caminho: Path = MAPA_PADRAO) -> dict:
    mapa = carregar_yaml(caminho)
    for chave in ("escala", "nist_csf", "funcoes_nist", "artigos_lgpd", "controles"):
        if chave not in mapa:
            raise ErroValidacao(f"Mapa de controles sem a seção '{chave}'.")

    vistos = set()
    for c in mapa["controles"]:
        cid = str(c.get("id"))
        if cid in vistos:
            raise ErroValidacao(f"Controle repetido no mapa: {cid}")
        vistos.add(cid)
        c["id"] = cid
        if c.get("peso") not in (1, 2, 3):
            raise ErroValidacao(f"Controle {cid}: peso deve ser 1, 2 ou 3.")
        for cat in c.get("nist_csf", []):
            if cat not in mapa["nist_csf"]:
                raise ErroValidacao(f"Controle {cid}: categoria NIST CSF desconhecida '{cat}'.")
        for ref in c.get("lgpd", []):
            art = artigo_lgpd(ref)
            if art not in mapa["artigos_lgpd"]:
                raise ErroValidacao(f"Controle {cid}: artigo {art} da LGPD sem resumo em 'artigos_lgpd'.")
    return mapa


def carregar_respostas(caminho: Path, mapa: dict) -> dict:
    dados = carregar_yaml(caminho)
    respostas = dados.get("respostas") or {}
    if not isinstance(respostas, dict):
        raise ErroValidacao("A seção 'respostas' deve ser um mapa: id do controle -> resposta.")

    ids_mapa = {c["id"] for c in mapa["controles"]}
    normalizadas = {}
    for cid, resp in respostas.items():
        cid = str(cid)
        if cid not in ids_mapa:
            raise ErroValidacao(f"Resposta para controle que não existe no mapa: {cid}")
        if isinstance(resp, dict):
            nota, evidencia = resp.get("nota"), resp.get("evidencia") or ""
        else:
            nota, evidencia = resp, ""
        if nota is None:
            continue  # não respondido
        if isinstance(nota, bool) or not isinstance(nota, int) or not 0 <= nota <= NOTA_MAX:
            raise ErroValidacao(f"Controle {cid}: nota deve ser um inteiro de 0 a {NOTA_MAX} (recebido: {nota!r}).")
        normalizadas[cid] = {"nota": nota, "evidencia": str(evidencia).strip()}

    return {
        "empresa": dados.get("empresa", "Empresa não informada"),
        "data": str(dados.get("data", dt.date.today().isoformat())),
        "avaliador": dados.get("avaliador", ""),
        "respostas": normalizadas,
    }


# ---------------------------------------------------------------- cálculo


def media(valores):
    valores = list(valores)
    return sum(valores) / len(valores) if valores else None


def prioridade(peso: int, nota: int) -> int:
    """Distância até a meta multiplicada pelo peso do controle."""
    return peso * max(META - nota, 0)


def rotulo_prioridade(valor: int) -> str:
    if valor >= 4:
        return "Alta"
    if valor == 3:
        return "Média"
    return "Baixa"


def nome_artigo(numero: int) -> str:
    """Artigos 1 a 9 usam ordinal (Art. 6º); os demais, cardinal (Art. 46)."""
    return f"Art. {numero}º" if numero < 10 else f"Art. {numero}"


def calcular(mapa: dict, avaliacao: dict) -> dict:
    respostas = avaliacao["respostas"]
    avaliados, nao_respondidos = [], []
    for c in mapa["controles"]:
        if c["id"] in respostas:
            r = respostas[c["id"]]
            avaliados.append({**c, "nota": r["nota"], "evidencia": r["evidencia"]})
        else:
            nao_respondidos.append(c)

    soma_pesos = sum(c["peso"] for c in avaliados)
    geral = sum(c["nota"] * c["peso"] for c in avaliados) / soma_pesos if soma_pesos else None

    por_tema = {}
    for tema in TEMAS_ORDEM:
        notas = [c["nota"] for c in avaliados if c["tema"] == tema]
        if notas:
            por_tema[tema] = {"media": media(notas), "n": len(notas)}

    por_funcao = {}
    for f in FUNCOES_ORDEM:
        notas = [
            c["nota"] for c in avaliados
            if any(mapa["nist_csf"][cat]["funcao"] == f for cat in c["nist_csf"])
        ]
        if notas:
            por_funcao[f] = {"media": media(notas), "n": len(notas)}

    por_artigo = {}
    for art in sorted(mapa["artigos_lgpd"]):
        ligados = [c for c in avaliados if any(artigo_lgpd(r) == art for r in c["lgpd"])]
        if ligados:
            por_artigo[art] = {
                "media": media(c["nota"] for c in ligados),
                "n": len(ligados),
                "controles": [c["id"] for c in ligados],
            }

    ordem = {c["id"]: i for i, c in enumerate(mapa["controles"])}
    lacunas = [
        {**c, "prioridade": prioridade(c["peso"], c["nota"])}
        for c in avaliados if c["nota"] < META
    ]
    lacunas.sort(key=lambda c: (-c["prioridade"], c["nota"], ordem[c["id"]]))

    return {
        "geral": geral,
        "avaliados": avaliados,
        "nao_respondidos": nao_respondidos,
        "por_tema": por_tema,
        "por_funcao": por_funcao,
        "por_artigo": por_artigo,
        "lacunas": lacunas,
    }


# ---------------------------------------------------------------- gráficos

COR_SERIE = "#257de0"
COR_TEXTO = "#191919"
COR_TEXTO_2 = "#666666"
COR_GRADE = "#e6e6e6"


def grafico_barras(rotulos, valores, titulo, caminho: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    altura = 0.55 * len(rotulos) + 1.4
    fig, ax = plt.subplots(figsize=(7.2, altura), dpi=150)
    y = list(range(len(rotulos)))[::-1]
    ax.barh(y, valores, height=0.5, color=COR_SERIE, zorder=2)
    for yi, v in zip(y, valores):
        ax.text(v + 0.07, yi, fmt(v), va="center", ha="left", fontsize=9, color=COR_TEXTO)

    ax.axvline(META, color=COR_TEXTO_2, linestyle=(0, (4, 3)), linewidth=1, zorder=3)
    ax.text(META + 0.04, len(rotulos) - 0.4, "meta: 2 (Definido)", ha="left", va="bottom",
            fontsize=8, color=COR_TEXTO_2)

    ax.set_yticks(y)
    ax.set_yticklabels(rotulos, fontsize=9, color=COR_TEXTO)
    ax.set_xlim(0, NOTA_MAX + 0.35)
    ax.set_ylim(-0.6, len(rotulos) - 0.1)
    ax.set_xticks([0, 1, 2, 3])
    ax.set_xticklabels(["0\nInexistente", "1\nInicial", "2\nDefinido", "3\nGerenciado"],
                       fontsize=8, color=COR_TEXTO_2)
    ax.grid(axis="x", color=COR_GRADE, linewidth=0.8, zorder=0)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(COR_GRADE)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_title(titulo, loc="left", fontsize=11, color=COR_TEXTO, pad=18)
    fig.tight_layout()
    fig.savefig(caminho, facecolor="white")
    plt.close(fig)


def gerar_graficos(mapa: dict, resultado: dict, saida: Path) -> dict:
    arquivos = {}
    if resultado["por_funcao"]:
        rot = [f"{mapa['funcoes_nist'][f]} ({f})" for f in resultado["por_funcao"]]
        val = [v["media"] for v in resultado["por_funcao"].values()]
        grafico_barras(rot, val, "Maturidade média por função do NIST CSF 2.0",
                       saida / "maturidade_nist.png")
        arquivos["nist"] = "maturidade_nist.png"
    if resultado["por_tema"]:
        rot = list(resultado["por_tema"])
        val = [v["media"] for v in resultado["por_tema"].values()]
        grafico_barras(rot, val, "Maturidade média por tema da ISO/IEC 27001:2022",
                       saida / "maturidade_iso.png")
        arquivos["iso"] = "maturidade_iso.png"
    return arquivos


# ---------------------------------------------------------------- relatório


def fmt(x) -> str:
    return "–" if x is None else f"{x:.1f}".replace(".", ",")


def nivel(valor: float, escala: dict) -> str:
    return escala[int(valor)].split(":")[0]


def gerar_relatorio(mapa: dict, avaliacao: dict, resultado: dict, graficos: dict) -> str:
    escala = mapa["escala"]
    total = len(mapa["controles"])
    n_aval = len(resultado["avaliados"])
    altas = sum(1 for l in resultado["lacunas"] if rotulo_prioridade(l["prioridade"]) == "Alta")
    L = []
    L.append(f"# Relatório de maturidade: {avaliacao['empresa']}\n")
    linha = f"Data da avaliação: {avaliacao['data']}"
    if avaliacao["avaliador"]:
        linha += f" · Avaliador: {avaliacao['avaliador']}"
    L.append(linha + f" · Mapa de controles v{mapa.get('versao', '?')}\n")
    L.append("> Ferramenta de apoio. Não substitui auditoria de certificação nem parecer jurídico. "
             "O mapeamento entre ISO 27001, NIST CSF e LGPD é uma interpretação do autor.\n")

    L.append("## Resumo\n")
    if resultado["geral"] is not None:
        g = resultado["geral"]
        L.append(f"- **Maturidade geral (média ponderada pelo peso):** {fmt(g)} de 3 "
                 f"({g / NOTA_MAX:.0%}), nível {nivel(g, escala)}")
    L.append(f"- **Controles avaliados:** {n_aval} de {total}")
    L.append(f"- **Abaixo da meta (nota menor que {META}):** {len(resultado['lacunas'])}")
    L.append(f"- **Lacunas de prioridade alta:** {altas}\n")

    L.append("## Maturidade por função do NIST CSF 2.0\n")
    if "nist" in graficos:
        L.append(f"![Maturidade por função do NIST CSF 2.0]({graficos['nist']})\n")
    L.append("| Função | Média | Controles |\n| --- | --- | --- |")
    for f, v in resultado["por_funcao"].items():
        L.append(f"| {mapa['funcoes_nist'][f]} ({f}) | {fmt(v['media'])} | {v['n']} |")
    L.append("")

    L.append("## Maturidade por tema da ISO/IEC 27001:2022\n")
    if "iso" in graficos:
        L.append(f"![Maturidade por tema da ISO 27001]({graficos['iso']})\n")
    L.append("| Tema | Média | Controles |\n| --- | --- | --- |")
    for t, v in resultado["por_tema"].items():
        L.append(f"| {t} | {fmt(v['media'])} | {v['n']} |")
    L.append("")

    L.append("## Exposição por artigo da LGPD\n")
    L.append(f"Média das notas dos controles ligados a cada artigo. Abaixo de {META}, o artigo pede atenção.\n")
    L.append("| Artigo | O que trata | Média | Controles | Situação |\n| --- | --- | --- | --- | --- |")
    for art, v in resultado["por_artigo"].items():
        situacao = "Atenção" if v["media"] < META else "Adequado"
        L.append(f"| {nome_artigo(art)} | {mapa['artigos_lgpd'][art]} | {fmt(v['media'])} | "
                 f"{', '.join(v['controles'])} | {situacao} |")
    L.append("")

    L.append("## Lacunas priorizadas\n")
    if not resultado["lacunas"]:
        L.append(f"Nenhum controle abaixo da meta ({META}).\n")
    else:
        L.append(f"Prioridade = peso × ({META} − nota). Alta: 4 ou mais · Média: 3 · Baixa: 1 ou 2.\n")
        L.append("| Prioridade | Controle | Nota | Peso | NIST CSF | LGPD | Observação |\n"
                 "| --- | --- | --- | --- | --- | --- | --- |")
        for c in resultado["lacunas"]:
            L.append(f"| {rotulo_prioridade(c['prioridade'])} ({c['prioridade']}) | "
                     f"{c['id']} {c['titulo']} | {c['nota']} | {c['peso']} | "
                     f"{', '.join(c['nist_csf'])} | {'; '.join(c['lgpd'])} | "
                     f"{c['evidencia'].replace('|', '/') or '–'} |")
        L.append("")

    if resultado["nao_respondidos"]:
        L.append("## Não respondidos\n")
        for c in resultado["nao_respondidos"]:
            L.append(f"- {c['id']} {c['titulo']}")
        L.append("")

    L.append("## Escala usada\n")
    for k in sorted(escala):
        L.append(f"- **{k}** {escala[k]}")
    L.append("")
    return "\n".join(L)


def gerar_modelo(mapa: dict, caminho: Path):
    linhas = [
        "# Questionário de avaliação: preencha 'nota' com 0, 1, 2 ou 3.",
        "# Deixe 'nota: null' para controles que não se aplicam ou não foram avaliados.",
        "# Escala:",
    ]
    for k in sorted(mapa["escala"]):
        linhas.append(f"#   {k} = {mapa['escala'][k]}")
    linhas += ["", 'empresa: "Nome da empresa"', f'data: "{dt.date.today().isoformat()}"',
               'avaliador: ""', "", "respostas:"]
    for c in mapa["controles"]:
        linhas.append(f"  # {c['titulo']}: {c['pergunta']}")
        linhas.append(f'  "{c["id"]}": {{nota: null, evidencia: ""}}')
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- CLI


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Avaliação de maturidade LGPD + ISO 27001 + NIST CSF 2.0")
    p.add_argument("respostas", nargs="?", type=Path, help="arquivo YAML com as respostas")
    p.add_argument("--saida", type=Path, default=Path("relatorio"), help="pasta do relatório (padrão: relatorio)")
    p.add_argument("--mapa", type=Path, default=MAPA_PADRAO, help="mapa de controles (padrão: dados/controles.yaml)")
    p.add_argument("--gerar-modelo", type=Path, metavar="ARQUIVO", help="cria um questionário em branco")
    p.add_argument("--sem-graficos", action="store_true", help="não gera os gráficos PNG")
    args = p.parse_args(argv)

    try:
        mapa = carregar_mapa(args.mapa)
        if args.gerar_modelo:
            gerar_modelo(mapa, args.gerar_modelo)
            print(f"Questionário em branco criado em {args.gerar_modelo}")
            return 0
        if not args.respostas:
            p.error("informe o arquivo de respostas ou use --gerar-modelo")
        avaliacao = carregar_respostas(args.respostas, mapa)
    except ErroValidacao as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1

    resultado = calcular(mapa, avaliacao)
    args.saida.mkdir(parents=True, exist_ok=True)
    graficos = {} if args.sem_graficos else gerar_graficos(mapa, resultado, args.saida)
    relatorio = args.saida / "relatorio.md"
    relatorio.write_text(gerar_relatorio(mapa, avaliacao, resultado, graficos), encoding="utf-8")

    print(f"Relatório gerado em {relatorio}")
    if resultado["geral"] is not None:
        print(f"Maturidade geral: {fmt(resultado['geral'])} de 3 · lacunas: {len(resultado['lacunas'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
