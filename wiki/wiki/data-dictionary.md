# Data dictionary

| Local input | Purpose |
| --- | --- |
| `notas_clinicas.csv` | One note per `nota_id`. `texto` holds clinical text. `sexo_biologico_codigo` informs applicability. `paciente_id`, `tipo_identificador` and `medico_id` are local metadata. |
| `etiquetas.csv` | Reference `resultado` and seven criterion statuses joined by `nota_id`. |
| `ejemplos_aceptacion.json` | Local acceptance cases used by the integration test. |

`cumple` means the criterion holds. For an exclusion this disqualifies the record. `no_cumple` means the criterion fails, `sin_info` means unresolved and `no_aplica` means inapplicable. See [rules](eligibility-rules.md).
