![Kit LGPD + ISO 27001](assets/banner.webp)

# Kit de avaliação LGPD + ISO 27001

[English version](README.en.md)

Ferramenta em Python que mede a maturidade de segurança e privacidade de uma empresa e mostra, em um só relatório, onde ela está exposta na **ISO/IEC 27001:2022**, no **NIST Cybersecurity Framework 2.0** e na **LGPD**.

Avaliações de segurança costumam olhar só para controles técnicos, e avaliações de LGPD costumam olhar só para documentos. Este kit liga os dois: cada controle avaliado está mapeado para a função do NIST CSF e para o artigo da LGPD que ele ajuda a cumprir. Assim, uma lacuna técnica (por exemplo, falta de monitoramento) aparece também como risco jurídico (dificuldade de cumprir o art. 48, que trata da comunicação de incidentes).

## O que o relatório mostra

- Maturidade geral, de 0 a 3, ponderada pelo peso de cada controle
- Maturidade por função do NIST CSF 2.0 e por tema da ISO 27001
- Exposição por artigo da LGPD
- Lacunas priorizadas por impacto, com a observação de quem avaliou

![Maturidade por função do NIST CSF 2.0](relatorio_exemplo/maturidade_nist.png)

Veja o [relatório completo de exemplo](relatorio_exemplo/relatorio.md), gerado para uma empresa fictícia.

## Como usar

Requer Python 3.9 ou mais recente.

```bash
pip install -r requirements.txt

# 1. Gere um questionário em branco
python avaliar.py --gerar-modelo minhas_respostas.yaml

# 2. Preencha a nota (0 a 3) e a observação de cada controle

# 3. Gere o relatório
python avaliar.py minhas_respostas.yaml --saida relatorio
```

Para ver o resultado sem preencher nada, rode o exemplo:

```bash
python avaliar.py exemplos/respostas_exemplo.yaml --saida relatorio_exemplo
```

## Escala de maturidade

| Nota | Nível | Significado |
| --- | --- | --- |
| 0 | Inexistente | O controle não existe |
| 1 | Inicial | Existe de forma informal ou só em parte da empresa |
| 2 | Definido | Documentado, aprovado e aplicado na maior parte da empresa |
| 3 | Gerenciado | Aplicado em toda a empresa, medido e revisado periodicamente |

A meta padrão é 2 (Definido). Controles abaixo da meta viram lacunas, com prioridade = peso × (2 − nota). Alta: 4 ou mais. Média: 3. Baixa: 1 ou 2.

## O que é avaliado

São 31 itens: a avaliação de riscos (cláusula 6.1.2) e 30 controles do Anexo A da ISO 27001:2022, escolhidos por serem os que mais pesam em incidentes e na LGPD. Eles cobrem governança, fornecedores, gestão de incidentes, coleta de evidências, continuidade, acessos, MFA, vulnerabilidades, logs, monitoramento, backup, criptografia e desenvolvimento seguro.

O mapa fica em [`dados/controles.yaml`](dados/controles.yaml). Para incluir controles, mudar pesos ou ajustar o mapeamento, basta editar esse arquivo. O script valida a estrutura e avisa se algo estiver errado.

## Estrutura

```
avaliar.py                  script principal
dados/controles.yaml        mapa ISO 27001 x NIST CSF 2.0 x LGPD, perguntas e pesos
exemplos/                   respostas de uma empresa fictícia
relatorio_exemplo/          relatório gerado a partir do exemplo
tests/                      testes automatizados (pytest)
```

## Limites

- É uma ferramenta de apoio. Não substitui auditoria de certificação nem parecer jurídico.
- O mapeamento entre as três referências é uma interpretação do autor e pode ser ajustado.
- Os títulos e descrições dos controles são resumos próprios. O texto da ISO/IEC 27001 não é reproduzido; para a redação oficial, consulte a norma.

## Autor

Victor Sansalone, advogado e profissional de segurança da informação, com atuação em LGPD, resposta a incidentes e exercícios de Red e Blue Team. [LinkedIn](https://www.linkedin.com/in/victor-sansalone-5137b0140)

## Licença

[MIT](LICENSE)
