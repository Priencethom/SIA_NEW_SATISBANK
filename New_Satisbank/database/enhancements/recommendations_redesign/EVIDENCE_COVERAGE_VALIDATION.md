# Evidence coverage

The UI displays the engine's actual weighted coverage to two decimals with a teal 0–100 meter. It also reports assessable and applicable criterion COUNTS; those unweighted counts are not the coverage formula.

Approved formula, unchanged:
coverage percent = 100 × sum(assessed criterion weights) / sum(applicable criterion weights).

The existing configuration remains version 7.1, minimum coverage 70%, minimum two assessable criteria, positive relevant service/financial/access evidence, a valid score above the configured minimum and all existing operational/research evidence gates. Coverage alone never creates a recommendation. Unknown/unsupported criteria lower coverage; their absence is not a confirmed nonmatch.

The initial isolated fixture has assessed weight 13 out of applicable weight 15, yielding 86.6666666667%, despite 4 of 6 criteria being assessable. This difference is intentional and explained by the weighted tooltip and documentation. Changing stored importance values uses the original engine, never a browser calculation.

Exact tooltip: “Indicates how much of your applicable weighted banking preferences can be assessed using eligible supporting evidence.”

Scores and coverage persist under every display filter/sort. The original threshold/edge-condition engine tests pass. Coverage is not model accuracy, confidence or financial safety.
