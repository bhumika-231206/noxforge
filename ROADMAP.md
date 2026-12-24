# NoxForge / Roadmap

[English](#english) · [Français](#français) · [Model atlas](MODELS.md) · [Compatibility](SUPPORT.md) · [Contribute](CONTRIBUTING.md)

## English

**Current stage — CLI preview. Next gate — evidence from real machines.** Numbers are proposed milestones, not published releases or deadlines. Core features stay free. A model in the atlas is a candidate until a specific configuration is reproduced.

| Stage | What changes for the user | Complete when |
|---|---|---|
| Now · CLI | Search candidates, list served models, chat with one text file, benchmark Ollama | Implemented with mock HTTP tests. Real runtime validation open |
| 0.2 · Runtime validation | Reproduce chat on four servers. Import llama-bench output. Compare runs with a Markdown table | Each supported server has a versioned smoke report. Parser fixtures cover failures and missing counters |
| 0.3 · Performance lab | Compare CPU, GPU and mixed offload settings without editing command lines | Two machines repeat the same sweep. Raw results show variance, backend and memory. Settings revert on exit |
| 0.4 · Desktop | Pick a model, switch chats, attach files, stop generation, export or erase history | A clean install completes a two-turn streaming conversation offline. Unsupported features are disabled with a reason |
| 0.5 · Vision and documents | Ask about a screenshot, scanned PDF or diagram using a 27–32B reference model or a smaller fallback | Tests identify an image detail and cite a PDF page. File size and memory limits are enforced |
| 0.6 · Portable library | Move an external SSD between machines, search local sources and cite passages | Relative paths survive drive changes. A disconnected machine restores the index and opens cited passages |
| 0.7 · Community profiles | Review, redact, import and optionally share benchmark reports | Schema validation rejects malformed data. Reports contain no conversations. No upload without explicit action |
| 0.8 · Specialist tools | Add transcription first, then image generation, speech, restoration, video and 3D | Each adapter passes a local fixture, supports cancellation and documents output files, license and resource limits |
| 1.0 · Stable core | Manual model selection plus optional fast, quality and automatic modes | Versioned settings migrate, tests pass offline and routing gives a reason with manual override |

## Français

**Prochain objectif concret** — faire tourner le même scénario sur un portable et un serveur, puis publier des mesures comparables. Les numéros indiquent l’ordre proposé. Aucune date de sortie n’est promise.

### Maintenant · Le terminal

- [x] Rechercher une famille dans le catalogue hors ligne et lister les modèles du serveur.
- [x] Choisir un modèle, discuter et joindre un fichier UTF-8 de 16 Kio maximum.
- [x] Mesurer la génération avec plusieurs nombres de threads sous Ollama et exporter les essais en JSON.
- [ ] Valider chaque moteur avec de vrais modèles et publier les versions utilisées.

### 0.2–0.3 · Mesurer avant d’optimiser

1. **Référence** — tester un petit modèle sur CPU, puis le même fichier avec accélération quand le moteur le permet. Conserver quantification, contexte, prompt et alimentation identiques.
2. **Mesures** — distinguer chargement à froid, premier token, traitement du prompt et génération. Ajouter RAM, VRAM, énergie et température uniquement si les compteurs existent.
3. **Réglages** — comparer threads, couches GPU, batch, Flash Attention, cache KV et contextes 2K, 4K et 8K. Tester les quantifications séparément avec un contrôle de qualité.
4. **Résultat attendu** — obtenir un tableau reproductible avec médiane, dispersion, erreurs et réglages demandés puis observés. L’utilisateur valide avant toute application persistante.

### 0.4–0.5 · Chat graphique et multimodal

- Sélecteur de modèle avec type de fichiers accepté, mémoire estimée et avertissement en cas de dépassement.
- Réponses progressives, bouton d’arrêt, historique local facultatif, suppression et export.
- Capture d’écran puis PDF texte, OCR et documents scannés. Premier test visé sur Qwen3.5-27B ou Gemma 3 27B avec un modèle léger de secours.
- **Validation** — retrouver une information visible uniquement sur une image et citer la page exacte d’un PDF en restant hors ligne.

### 0.6–0.7 · SSD et communauté

- Catalogue de fichiers avec taille réelle, empreinte, version, licence, moteur et dépendances. Vérification de l’espace libre avant import.
- Wikipédia FR/EN sans images via Kiwix, RFC, documentation Linux, Python et réseaux. Recherche lexicale puis vectorielle sélective, citations et mises à jour incrémentales.
- Profils matériels séparés par machine. Prévisualisation et suppression des données personnelles avant partage volontaire.
- **Validation** — changer la lettre du SSD, retrouver les modèles, consulter une source sans réseau et importer un rapport sans exécuter de code.

### 0.8–1.0 · Outils spécialisés et routage

- Commencer par Whisper, puis intégrer les outils d’image, de voix, de restauration, de vidéo et de 3D via des processus séparés.
- Conserver le choix manuel. Les modes rapide, qualité et automatique devront expliquer le choix du modèle, la mémoire requise et les limites observées.
- **Validation** — annuler un traitement, retrouver les fichiers produits et refuser un choix automatique sans perdre la conversation.

### Recherche sans échéance / Research backlog

Multi-agents, plugins isolés, calcul distribué sur plusieurs machines, entraînement léger, prévision statistique et robotique en simulation. These experiments require separate permission, isolation and evaluation designs. They are outside the stable-core commitment.

## Decisions / Décisions

Open an issue with one user problem, hardware, a reproducible example and a pass condition. Maintainers prioritize reproducible failures, privacy and cross-platform usability. A feature moves to implemented when code, tests and docs land together. Real hardware verification requires a linked report.
