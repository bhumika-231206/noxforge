![NoxForge](banner.svg)

[English](README.md) · [Protocole](BENCHMARKS.md) · [Contribuer](CONTRIBUTING.md)

# Quels réglages conviennent à ton PC ?

NoxForge permet de discuter avec une IA locale, de lui joindre un fichier texte et de comparer plusieurs nombres de threads CPU. Cette première version gratuite fonctionne dans le terminal avec Python 3.10 ou plus récent et Ollama lancé avec un modèle local installé.

## Démarrage sous Windows
```powershell
git clone https://github.com/rafael12g/noxforge.git
cd noxforge
py noxforge.py models
```

Remplace le modèle par un nom exact de la liste. Tape `/quit` pour sortir du chat.

```powershell
py noxforge.py chat qwen2.5:3b --file README.fr.md
py noxforge.py bench qwen2.5:3b --threads 2 4 6 8 --runs 3 --out run.json
```

Le fichier UTF-8 facultatif est limité à 16 Kio. Le moteur reçoit son contenu et les messages. Vérifie sa configuration avant tout usage confidentiel.

Chaque réglage a un essai de chauffe puis trois mesures. Le classement repose sur la médiane des tokens générés par seconde. Le programme ne modifie aucun réglage permanent. Relis le JSON avant de le partager volontairement.

## Suite prévue

Priorité à llama.cpp et aux mesures de latence et de mémoire. L’interface graphique, le SSD portable, les images, les PDF, la documentation hors ligne et le routage entre modèles restent à développer. Les retours en français sont bienvenus.
