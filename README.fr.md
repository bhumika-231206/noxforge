![NoxForge](banner.svg)
 
**[Feuille de route détaillée](ROADMAP.md#français) · [Catalogue des IA](MODELS.md) · [Moteurs et dépannage](SUPPORT.md) · [Participer](CONTRIBUTING.md)**

| Étape | Ce que tu pourras faire |
|---|---|
| **Disponible** | Chat texte avec quatre profils de serveur, catalogue hors ligne et benchmark Ollama |
| **En priorité** | Valider les moteurs sur de vraies machines, intégrer llama-bench et comparer CPU/GPU |
| **Ensuite** | Interface graphique, images, PDF, bibliothèque SSD et recherche avec sources |
| **Plus tard** | Profils communautaires, audio, vidéo, 3D et routage automatique |



[English](README.md) · [Protocole](BENCHMARKS.md) · [Contribuer](CONTRIBUTING.md)

# Quels réglages conviennent à ton PC ?

NoxForge permet de discuter avec une IA locale, de lui joindre un fichier texte et de comparer plusieurs nombres de threads CPU. Cette première version gratuite fonctionne dans le terminal avec Python 3.10 ou plus récent et un serveur local. Les exemples ci-dessous utilisent Ollama. Les trois profils v1 partagent le même adaptateur. Le benchmark fonctionne uniquement avec Ollama.

## Démarrage sous Windows
```powershell
git clone https://github.com/rafael12g/noxforge.git
cd noxforge
py noxforge.py catalog vision
py noxforge.py models
```

Remplace le modèle par un nom exact de la liste. Tape `/quit` pour sortir du chat.

```powershell
py noxforge.py chat qwen2.5:3b --file README.fr.md
py noxforge.py bench qwen2.5:3b --threads 2 4 6 8 --runs 3 --out run.json
```

Le fichier UTF-8 facultatif est limité à 16 Kio. Le moteur reçoit son contenu et les messages. Vérifie sa configuration avant tout usage confidentiel.

Chaque réglage a un essai de chauffe puis trois mesures. Le classement repose sur la médiane des tokens générés par seconde. Le programme ne modifie aucun réglage permanent. Relis le JSON avant de le partager volontairement.

## Autres moteurs

```powershell
py noxforge.py models --engine llama.cpp
py noxforge.py chat MODEL_ID --engine llama.cpp --file README.fr.md
```

Remplace MODEL_ID par un identifiant affiché. Pour LM Studio utilise lmstudio et pour vLLM utilise vllm. [Voir les ports et les limites](SUPPORT.md). Le catalogue liste les pistes du projet, indépendamment des modèles installés.

[Lire les critères de chaque version](ROADMAP.md#français) · [Proposer un test](https://github.com/rafael12g/noxforge/issues/new/choose)
