# EST-01 decision rules

The [configuration](../../src/eligibility/models.py) fixes the reference date at 16 December 2026 to keep evaluation reproducible.

| Criterion | Condition |
| --- | --- |
| `edad` | Include ages 40 through 75. |
| `diagnostico` | Require type 2 diabetes diagnosed at least one year earlier. |
| `hba1c` | Include 7.5% through 10.0%. |
| `embarazo` | Exclude pregnancy when applicable. Code 1 or age over 50 makes this inapplicable. Code 2 with known age up to 50 requires evidence. |
| `renal` | Exclude estimated filtration below 30 mL/min. |
| `insulina` | Exclude current insulin use. |
| `otro_estudio` | Exclude current participation or participation ending within six months. |

A failed inclusion or present exclusion yields `no_candidato`. Otherwise unresolved evidence yields `revisar`. Remaining records yield `candidato`. A month-only date in the exact cutoff month cannot establish which side of the boundary applies. Distinct conflicting matches also leave a criterion unresolved.

These rules describe the [fictional implementation](../../src/eligibility/rules.py).

The extractor supports age without a sex term and written-out HbA1c without a percent sign. Equivalent numeric matches count once. Recognized family and discontinued medication references do not establish active insulin use. Conflicting current insulin evidence, questions and denial of current participation in just one study leave the affected status unresolved. Clause cues cannot resolve arbitrary narrative context.

Both biological sex codes are configured in StudyConfig using the supplied Norma Técnica N°231 reference. When age does not exempt the case, an unknown code leaves applicability unresolved.

An unmatched insulin term invalidates an otherwise negative finding. Recognized family and past references are ignored, and explicit active use remains an exclusion. Unresolved wording is never exported. Drug names without an insulin term may still go undetected.
