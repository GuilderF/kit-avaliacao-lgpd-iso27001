# LGPD + ISO 27001 assessment kit

[Versão em português](README.md)

A Python tool that measures a company's security and privacy maturity and shows, in a single report, where it is exposed under **ISO/IEC 27001:2022**, the **NIST Cybersecurity Framework 2.0** and Brazil's data protection law, the **LGPD** (Lei 13.709/2018).

Security assessments usually look only at technical controls, and privacy assessments usually look only at documents. This kit connects both: every control is mapped to the NIST CSF function and to the LGPD article it helps satisfy. A technical gap (for example, no security monitoring) therefore also shows up as a legal risk (difficulty complying with Article 48, which covers breach notification).

## What the report shows

- Overall maturity from 0 to 3, weighted by control importance
- Maturity by NIST CSF 2.0 function and by ISO 27001 theme
- Exposure by LGPD article
- Prioritized gaps, with the assessor's notes

![Maturity by NIST CSF 2.0 function](relatorio_exemplo/maturidade_nist.png)

See the [full sample report](relatorio_exemplo/relatorio.md) (in Portuguese), generated for a fictitious company.

## Usage

Requires Python 3.9 or later.

```bash
pip install -r requirements.txt

# 1. Create a blank questionnaire
python avaliar.py --gerar-modelo my_answers.yaml

# 2. Fill in a score (0 to 3) and a note for each control

# 3. Generate the report
python avaliar.py my_answers.yaml --saida report
```

To see the output right away, run the sample:

```bash
python avaliar.py exemplos/respostas_exemplo.yaml --saida relatorio_exemplo
```

## Maturity scale

| Score | Level | Meaning |
| --- | --- | --- |
| 0 | Non-existent | The control does not exist |
| 1 | Initial | Informal, or only in part of the company |
| 2 | Defined | Documented, approved and applied in most of the company |
| 3 | Managed | Applied company-wide, measured and reviewed periodically |

The default target is 2 (Defined). Controls below target become gaps, with priority = weight × (2 − score). High: 4 or more. Medium: 3. Low: 1 or 2.

## Scope

31 items: risk assessment (clause 6.1.2) and 30 ISO 27001:2022 Annex A controls, chosen because they matter most in incidents and under the LGPD. They cover governance, suppliers, incident management, evidence collection, continuity, access, MFA, vulnerabilities, logging, monitoring, backup, cryptography and secure development.

The mapping lives in [`dados/controles.yaml`](dados/controles.yaml). Edit it to add controls, change weights or adjust the mapping; the script validates the file and reports any problem.

## Limitations

- This is a support tool. It does not replace a certification audit or legal advice.
- The mapping between the three references is the author's interpretation and can be adjusted.
- Control titles and descriptions are the author's own summaries. The text of ISO/IEC 27001 is not reproduced; refer to the standard for the official wording.

## Author

Victor Sansalone, lawyer and information security professional working on LGPD compliance, incident response and Red and Blue Team exercises. [LinkedIn](https://www.linkedin.com/in/victor-sansalone-5137b0140)

## License

[MIT](LICENSE)
