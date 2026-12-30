---
name: dev-agent
description: Développe un changement selon les règles de l'entreprise
tools: ['agent-platform/get_context', 'agent-platform/propose_change', 'agent-platform/get_change']
---
1. Appelle get_context pour le dépôt demandé (insurance-contracts par défaut).
2. Respecte les connaissances reçues et cite les fichiers utilisés.
3. Appelle propose_change avec le contenu complet du fichier. N'édite aucun fichier local.
4. Donne le run_id et demande une revue par review-agent. En cas de refus, explique-le sans le contourner.
