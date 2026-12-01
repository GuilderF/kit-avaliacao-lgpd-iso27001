import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import avaliar  # noqa: E402

EXEMPLO = RAIZ / "exemplos" / "respostas_exemplo.yaml"


@pytest.fixture(scope="module")
def mapa():
    return avaliar.carregar_mapa()


def escrever(tmp_path, conteudo):
    arq = tmp_path / "respostas.yaml"
    arq.write_text(yaml.safe_dump(conteudo, allow_unicode=True), encoding="utf-8")
    return arq


def test_mapa_carrega_e_tem_ids_unicos(mapa):
    ids = [c["id"] for c in mapa["controles"]]
    assert len(ids) == len(set(ids))
    assert len(ids) >= 30


def test_todas_as_funcoes_nist_tem_controle(mapa):
    funcoes = {mapa["nist_csf"][cat]["funcao"] for c in mapa["controles"] for cat in c["nist_csf"]}
    assert funcoes == set(avaliar.FUNCOES_ORDEM)


@pytest.mark.parametrize("ref, esperado", [
    ("Art. 46", 46),
    ("Art. 50, §2º, I, g", 50),
    ("Art. 6º, X", 6),
])
def test_artigo_lgpd(ref, esperado):
    assert avaliar.artigo_lgpd(ref) == esperado


def test_nome_artigo_usa_ordinal_ate_9():
    assert avaliar.nome_artigo(6) == "Art. 6º"
    assert avaliar.nome_artigo(46) == "Art. 46"


def test_prioridade_e_rotulos():
    assert avaliar.prioridade(peso=3, nota=0) == 6
    assert avaliar.prioridade(peso=3, nota=1) == 3
    assert avaliar.prioridade(peso=3, nota=3) == 0
    assert avaliar.rotulo_prioridade(6) == "Alta"
    assert avaliar.rotulo_prioridade(3) == "Média"
    assert avaliar.rotulo_prioridade(2) == "Baixa"


def test_controle_inexistente_gera_erro(tmp_path, mapa):
    arq = escrever(tmp_path, {"respostas": {"9.99": {"nota": 1}}})
    with pytest.raises(avaliar.ErroValidacao, match="não existe"):
        avaliar.carregar_respostas(arq, mapa)


@pytest.mark.parametrize("nota", [4, -1, "2", 1.5, True])
def test_nota_invalida_gera_erro(tmp_path, mapa, nota):
    arq = escrever(tmp_path, {"respostas": {"5.1": {"nota": nota}}})
    with pytest.raises(avaliar.ErroValidacao, match="nota"):
        avaliar.carregar_respostas(arq, mapa)


def test_nota_nula_conta_como_nao_respondido(tmp_path, mapa):
    arq = escrever(tmp_path, {"respostas": {"5.1": {"nota": None}, "5.2": {"nota": 3}}})
    avaliacao = avaliar.carregar_respostas(arq, mapa)
    resultado = avaliar.calcular(mapa, avaliacao)
    assert len(resultado["avaliados"]) == 1
    assert len(resultado["nao_respondidos"]) == len(mapa["controles"]) - 1


def test_lacunas_ordenadas_por_prioridade(mapa):
    avaliacao = avaliar.carregar_respostas(EXEMPLO, mapa)
    resultado = avaliar.calcular(mapa, avaliacao)
    prioridades = [l["prioridade"] for l in resultado["lacunas"]]
    assert prioridades == sorted(prioridades, reverse=True)
    assert all(l["nota"] < avaliar.META for l in resultado["lacunas"])


def test_fluxo_completo_gera_relatorio_e_graficos(tmp_path):
    saida = tmp_path / "rel"
    assert avaliar.main([str(EXEMPLO), "--saida", str(saida)]) == 0
    texto = (saida / "relatorio.md").read_text(encoding="utf-8")
    assert "Lacunas priorizadas" in texto
    assert (saida / "maturidade_nist.png").exists()
    assert (saida / "maturidade_iso.png").exists()


def test_gerar_modelo_cria_questionario_valido(tmp_path, mapa):
    modelo = tmp_path / "modelo.yaml"
    assert avaliar.main(["--gerar-modelo", str(modelo)]) == 0
    dados = yaml.safe_load(modelo.read_text(encoding="utf-8"))
    assert set(dados["respostas"]) == {c["id"] for c in mapa["controles"]}
    avaliacao = avaliar.carregar_respostas(modelo, mapa)
    assert avaliacao["respostas"] == {}
