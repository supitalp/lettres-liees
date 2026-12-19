# Les lettres liées

Jeu pour enfant : tracer au doigt les lettres en écriture liée (cursive romande),
avec un score sur 100, des étoiles, des records et des niveaux à débloquer.

Le jeu est une seule page HTML, sans serveur. Il s'installe sur le téléphone comme une app
(PWA) et marche hors ligne après la première ouverture.

## Contenu

| Chemin | Rôle |
|---|---|
| `src/game.src.html` | Source du jeu (contient le marqueur `/*DATA*/`) |
| `data/liee-lettres-N.json` | Tracés des lettres exportés depuis l'annotateur (le plus grand N est utilisé) |
| `src/sw.template.js` | Service worker (hors ligne), la version est ajoutée au build |
| `build.py` | Construit `public/` |
| `tools/make_icons.py` | Regénère les icônes à partir du tracé du « l » (demande Pillow) |
| `public/` | Le site publié tel quel (index.html, manifest, sw.js, icônes) |
| `.github/workflows/pages.yml` | Publie `public/` sur GitHub Pages à chaque push sur `main` |

La police NE FR Typo Libre n'est pas nécessaire au jeu : les lettres sont stockées
comme des courbes dans les données.

## Mettre à jour le jeu

```sh
cp <nouveau>/game.src.html src/           # et/ou un nouvel export dans data/
python3 build.py                          # regénère public/
git add -A && git commit -m "…" && git push
```

`public/` est committé : la publication ne fait que copier ce dossier.

## Publier sur GitHub Pages (une seule fois)

1. Créer un repo sur GitHub (vide, sans README), puis :
   `git remote add origin git@github.com:<compte>/lettres-liees.git && git push -u origin main`
2. Dans le repo : Settings > Pages > Build and deployment > Source : **GitHub Actions**.
3. Le jeu est publié sur `https://<compte>.github.io/lettres-liees/`.

## Installer sur Android

Ouvrir l'adresse dans Chrome, puis menu ⋮ > « Ajouter à l'écran d'accueil » > Installer.
Sur iPhone : Safari > Partager > « Sur l'écran d'accueil ».

Les records et les réglages restent dans le téléphone (localStorage), propres à cette adresse.
