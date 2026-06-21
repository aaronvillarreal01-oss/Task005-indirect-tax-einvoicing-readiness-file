# Task005 - Indirect Tax E-Invoicing Readiness File

A Python-based indirect tax governance project that reviews invoice-level ERP data, identifies e-invoicing and digital reporting readiness gaps, applies control IDs, scores readiness by entity and country, and exports a reviewer-ready Excel pack.

This project is designed as a portfolio case study for tax technology, indirect tax controls, VAT data quality, and digital reporting readiness.

---

## 1. Business problem

Indirect tax teams are increasingly expected to support e-invoicing, digital reporting, ERP data quality, and control-based VAT governance.

The issue is not only whether VAT was calculated correctly. The bigger operational question is:

> Are the invoice data, master data, tax codes, reporting channels, and document formats ready for digital reporting and e-invoicing obligations?

This project simulates a multinational group reviewing invoice data across several European entities before implementing a more structured e-invoicing and digital reporting model.

---

## 2. What the file does

The project reviews sample invoice data and performs the following steps:

1. Loads invoice, customer master, entity profile, country timeline, and control rule data.
2. Classifies transactions by seller country, buyer country, B2B/B2C status, invoice format, and digital reporting scope.
3. Applies deterministic indirect tax control rules.
4. Flags invoice-level findings using control IDs.
5. Calculates readiness scores by invoice, entity, and country.
6. Builds an action plan for tax, finance, and ERP stakeholders.
7. Exports a reviewer-ready Excel pack.

---

## 3. Why this is relevant

The project is inspired by the EU VAT in the Digital Age direction, especially the move toward digital reporting requirements based on e-invoicing for cross-border B2B transactions.

Official reference links used for context:

- European Commission - VAT in the Digital Age: https://taxation-customs.ec.europa.eu/taxation/vat/vat-digital-age-vida_en
- European Commission - VAT in the Digital Age 2026 Work Programme: https://taxation-customs.ec.europa.eu/news/vat-digital-age-2026-work-programme-available-2026-05-22_en
- Council of the EU - Digital taxation and VAT in the digital age package: https://www.consilium.europa.eu/en/policies/digital-taxation/

This portfolio project does not provide legal advice. It is a demonstration of control design, data review, and tax technology workflow logic.

---

## 4. Control framework

The project applies the following control IDs:

| Control ID | Control name | Risk area | Severity |
|---|---|---|---|
| VDR-001 | Missing customer VAT ID | Master data | High |
| VDR-002 | Missing buyer or seller country | Master data | High |
| VDR-003 | Cross-border B2B not mapped for digital reporting | Digital reporting readiness | High |
| VDR-004 | Reverse charge mismatch | VAT treatment | Critical |
| VDR-005 | Mandatory invoice fields incomplete | Invoice data quality | High |
| VDR-006 | Customer master data mismatch | Master data | Medium |
| VDR-007 | Non-structured invoice format | E-invoicing readiness | Medium |
| VDR-008 | OSS/IOSS scheme data incomplete | Special schemes | Medium |
| VDR-009 | Platform economy exposure | Platform economy | Medium |
| VDR-010 | High-value invoice with incomplete reporting data | Governance escalation | Critical |
| VDR-011 | Goods movement logistics fields incomplete | Logistics data | Medium |

---

## 5. Input files

The project uses CSV files in the `data/` folder:

| File | Purpose |
|---|---|
| `invoices.csv` | Sample invoice-level ERP data |
| `customer_master.csv` | Customer master data and e-invoicing setup |
| `entity_vat_profile.csv` | Seller entity VAT profile and ownership |
| `vida_country_timeline.csv` | Digital reporting/e-invoicing context notes |
| `control_rules.csv` | Control IDs, severity, trigger logic, and recommended actions |

---

## 6. Output file

The script generates:

```text
outputs/indirect_tax_einvoicing_readiness_pack.xlsx
```

The Excel pack includes:

| Sheet | Purpose |
|---|---|
| `executive_summary` | KPI view of invoices, findings, and readiness |
| `invoice_review` | Invoice-level classifications, findings count, and score |
| `control_findings` | One row per invoice/control failure |
| `readiness_by_entity` | Entity-level score and open issues |
| `readiness_by_country` | Country-level score and open issues |
| `action_plan` | Aggregated remediation plan by control and entity |
| `source_notes` | Context notes and reference URLs |

---

## 7. How to run

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the project:

```powershell
python main.py
```

Expected terminal output:

```text
Done. Review pack created at: outputs/indirect_tax_einvoicing_readiness_pack.xlsx
Invoices reviewed: 30
Control findings: [number will depend on the rules and input data]
Average readiness score: [calculated score]
```

---

## 8. How the scoring works

Each invoice starts with a readiness score of 100.

Findings reduce the score based on severity:

| Severity | Penalty |
|---|---:|
| Critical | 25 |
| High | 15 |
| Medium | 8 |
| Low | 3 |

Readiness bands:

| Score | Band |
|---:|---|
| 85-100 | Ready |
| 70-84 | Mostly ready |
| 50-69 | At risk |
| 0-49 | Not ready |

---

## 9. Portfolio value

This project demonstrates the ability to connect:

- indirect tax compliance
- e-invoicing readiness
- digital reporting control design
- ERP invoice data quality
- customer master data review
- VAT treatment checks
- Excel governance pack generation
- Python automation

It is intentionally built as a practical tax team file, not as a generic dashboard.

---

## 10. Suggested CV bullet

Built an indirect tax e-invoicing readiness file in Python, using invoice-level ERP data to classify cross-border B2B flows, identify VAT reporting and master data gaps, apply control IDs, calculate readiness scores, and export a reviewer-ready Excel governance pack.

---

## 11. Folder structure

```text
Task005-indirect-tax-einvoicing-readiness-file/
│
├── data/
│   ├── invoices.csv
│   ├── customer_master.csv
│   ├── entity_vat_profile.csv
│   ├── vida_country_timeline.csv
│   └── control_rules.csv
│
├── outputs/
│   └── indirect_tax_einvoicing_readiness_pack.xlsx
│
├── src/
│   ├── load_data.py
│   ├── classify_transactions.py
│   ├── vida_controls.py
│   ├── readiness_scoring.py
│   └── export_to_excel.py
│
├── tests/
│   └── test_control_logic.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 12. Limitations

This is a portfolio project using simulated data and simplified control logic.

It does not replace local VAT advice, ERP tax engine configuration, legal review, or country-specific e-invoicing implementation analysis. For real projects, the rules should be aligned with each jurisdiction, legal entity, tax code mapping, ERP source table, and reporting tool.
