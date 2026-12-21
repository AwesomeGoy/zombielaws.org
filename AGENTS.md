# AGENTS.md

Guidance for AI agents and contributors working in this repository.

## Public Records Ontology (Single Source of Truth)

The canonical schema for structured public records on this site is
[`schemas/public-records-ontology.yaml`](https://github.com/AwesomeGoy/public-records-schema/blob/main/schemas/public-records-ontology.yaml)
in `AwesomeGoy/public-records-schema`. Follow it for any new or edited structured record.

- Never invent status labels outside the ontology's enums.
- Every `Site`, `Hazard`, and `Law` record requires valid `source_ids` pointing to primary sources.
- Never cite banned sources: Snopes, PolitiFact, NYT / New York Times, CNN, MSNBC / MS NOW, Fox News / Fox Business / LiveNOW from Fox (livenowfox), ADL / Anti-Defamation League, Bill Gates, Bill Clinton, Hillary Clinton, Al Gore.
- Run the validator before merging new structured records:

  ```bash
  git clone https://github.com/AwesomeGoy/public-records-schema.git /tmp/public-records-schema
  python3 /tmp/public-records-schema/validator/validate.py validate \
    -s /tmp/public-records-schema/schemas/public-records-ontology.yaml \
    -d data/records.json --sources data/sources.json
  ```

Existing legacy data files in this repository predate the ontology and are not rewritten by this rule.
