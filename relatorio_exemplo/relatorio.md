# Relatório de maturidade: Exemplo Logística S.A. (fictícia)

Data da avaliação: 2026-12-01 · Avaliador: Avaliação de demonstração · Mapa de controles v1.0

> Ferramenta de apoio. Não substitui auditoria de certificação nem parecer jurídico. O mapeamento entre ISO 27001, NIST CSF e LGPD é uma interpretação do autor.

## Resumo

- **Maturidade geral (média ponderada pelo peso):** 1,2 de 3 (39%), nível Inicial
- **Controles avaliados:** 31 de 31
- **Abaixo da meta (nota menor que 2):** 21
- **Lacunas de prioridade alta:** 6

## Maturidade por função do NIST CSF 2.0

![Maturidade por função do NIST CSF 2.0](maturidade_nist.png)

| Função | Média | Controles |
| --- | --- | --- |
| Governar (GV) | 1,3 | 9 |
| Identificar (ID) | 0,8 | 4 |
| Proteger (PR) | 1,4 | 16 |
| Detectar (DE) | 1,0 | 4 |
| Responder (RS) | 0,7 | 3 |
| Recuperar (RC) | 1,0 | 1 |

## Maturidade por tema da ISO/IEC 27001:2022

![Maturidade por tema da ISO 27001](maturidade_iso.png)

| Tema | Média | Controles |
| --- | --- | --- |
| Cláusulas de gestão | 1,0 | 1 |
| Organizacional | 0,9 | 16 |
| Pessoas | 2,0 | 3 |
| Tecnológico | 1,4 | 11 |

## Exposição por artigo da LGPD

Média das notas dos controles ligados a cada artigo. Abaixo de 2, o artigo pede atenção.

| Artigo | O que trata | Média | Controles | Situação |
| --- | --- | --- | --- | --- |
| Art. 6º | Princípios, incluindo segurança, prevenção e prestação de contas | 1,0 | 5.28, 5.34, 8.15 | Atenção |
| Art. 11 | Tratamento de dados pessoais sensíveis | 0,0 | 5.12 | Atenção |
| Art. 15 | Término do tratamento | 0,0 | 8.10 | Atenção |
| Art. 16 | Eliminação dos dados após o término do tratamento | 0,0 | 8.10 | Atenção |
| Art. 33 | Transferência internacional de dados | 1,0 | 5.23 | Atenção |
| Art. 37 | Registro das operações de tratamento | 1,5 | 5.9, 5.34 | Atenção |
| Art. 38 | Relatório de impacto à proteção de dados (RIPD) | 1,5 | 6.1.2, 5.34 | Atenção |
| Art. 39 | Operador trata dados conforme instruções do controlador | 0,5 | 5.19, 5.20 | Atenção |
| Art. 41 | Encarregado pelo tratamento de dados (DPO) | 1,5 | 5.2, 5.34 | Atenção |
| Art. 42 | Responsabilidade por danos e solidariedade do operador | 0,0 | 5.19 | Atenção |
| Art. 46 | Medidas de segurança técnicas e administrativas, desde a concepção | 1,4 | 5.1, 5.15, 5.18, 5.20, 5.23, 5.30, 8.2, 8.5, 8.7, 8.8, 8.13, 8.15, 8.16, 8.20, 8.24, 8.25 | Atenção |
| Art. 47 | Dever de segurança de quem participa do tratamento, mesmo após o término | 2,0 | 5.18, 6.6 | Adequado |
| Art. 48 | Comunicação de incidente de segurança à ANPD e aos titulares | 1,0 | 5.24, 5.25, 5.26, 6.8, 8.24 | Atenção |
| Art. 49 | Sistemas estruturados para atender requisitos de segurança | 1,0 | 8.25 | Atenção |
| Art. 50 | Boas práticas e programa de governança em privacidade | 1,1 | 6.1.2, 5.1, 5.2, 5.24, 5.35, 6.3, 8.16 | Atenção |

## Lacunas priorizadas

Prioridade = peso × (2 − nota). Alta: 4 ou mais · Média: 3 · Baixa: 1 ou 2.

| Prioridade | Controle | Nota | Peso | NIST CSF | LGPD | Observação |
| --- | --- | --- | --- | --- | --- | --- |
| Alta (6) | 5.19 Segurança na relação com fornecedores | 0 | 3 | GV.SC | Art. 39; Art. 42 | Fornecedores contratados sem avaliação de segurança |
| Alta (6) | 5.25 Avaliação de eventos de segurança | 0 | 3 | DE.AE | Art. 48 | Sem critério para avaliar risco ou dano relevante aos titulares |
| Alta (6) | 8.16 Monitoramento de atividades | 0 | 3 | DE.CM | Art. 46; Art. 50, §2º, I, h | Sem monitoramento centralizado |
| Alta (4) | 5.12 Classificação da informação | 0 | 2 | ID.AM, PR.DS | Art. 11 | Não há critério de classificação |
| Alta (4) | 5.28 Coleta de evidências | 0 | 2 | RS.AN | Art. 6º, X | Sem procedimento de preservação de evidências |
| Alta (4) | 8.10 Exclusão de informações | 0 | 2 | PR.DS | Art. 15; Art. 16 | Sem prazos de retenção definidos |
| Média (3) | 6.1.2 Avaliação de riscos de segurança da informação | 1 | 3 | ID.RA, GV.RM | Art. 38; Art. 50, §2º, I, d | Riscos levantados uma vez, em planilha, sem revisão desde então |
| Média (3) | 5.9 Inventário de informações e ativos | 1 | 3 | ID.AM | Art. 37 | Inventário de TI existe, mas não identifica bases com dados pessoais |
| Média (3) | 5.18 Direitos de acesso | 1 | 3 | PR.AA | Art. 46; Art. 47 | Contas de ex-colaboradores encontradas ativas na amostra |
| Média (3) | 5.20 Segurança nos contratos com fornecedores | 1 | 3 | GV.SC | Art. 39; Art. 46 | Cláusula de confidencialidade genérica, sem prazo para aviso de incidente |
| Média (3) | 5.24 Planejamento da gestão de incidentes | 1 | 3 | RS.MA | Art. 48; Art. 50, §2º, I, g | Plano de TI sem papel do jurídico nem da comunicação |
| Média (3) | 5.26 Resposta a incidentes | 1 | 3 | RS.MI, RS.CO | Art. 48 | Último incidente tratado sem registro das ações |
| Média (3) | 5.30 Prontidão de TIC para continuidade | 1 | 3 | RC.RP, PR.IR | Art. 46 | Prazos de recuperação definidos, nunca testados |
| Média (3) | 8.2 Direitos de acesso privilegiado | 1 | 3 | PR.AA | Art. 46 | Conta administrativa compartilhada pela equipe de TI |
| Média (3) | 8.8 Gestão de vulnerabilidades técnicas | 1 | 3 | ID.RA | Art. 46 | Varredura trimestral, sem prazo para correção |
| Média (3) | 8.15 Registro de logs | 1 | 3 | PR.PS | Art. 6º, X; Art. 46 | Logs locais, sobrescritos em 7 dias |
| Baixa (2) | 5.2 Papéis e responsabilidades em segurança | 1 | 2 | GV.RR | Art. 41; Art. 50 | Encarregado indicado informalmente, sem ato de nomeação |
| Baixa (2) | 5.23 Segurança no uso de serviços em nuvem | 1 | 2 | GV.SC, PR.DS | Art. 33; Art. 46 | Três serviços de nuvem sem dono definido |
| Baixa (2) | 5.35 Revisão independente da segurança | 1 | 2 | GV.OV | Art. 50, §2º, I, h | Uma auditoria externa em 2023 |
| Baixa (2) | 6.8 Relato de eventos de segurança | 1 | 2 | DE.AE | Art. 48 | Relatos chegam por e-mail ao suporte, sem registro |
| Baixa (2) | 8.25 Ciclo de desenvolvimento seguro | 1 | 2 | PR.PS | Art. 46, §2º; Art. 49 | Requisitos de segurança só em projetos grandes |

## Escala usada

- **0** Inexistente: o controle não existe.
- **1** Inicial: existe de forma informal ou só em parte da empresa.
- **2** Definido: está documentado, aprovado e aplicado na maior parte da empresa.
- **3** Gerenciado: está aplicado em toda a empresa, é medido e revisado periodicamente.
