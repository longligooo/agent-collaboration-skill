<a name="top"></a>

<h1 align="center">Agent Collaboration Skill</h1>

<p align="center"><strong>Passez le relais entre Codex, Claude Code et Cursor sans copier l’historique des conversations.</strong></p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <strong>Français</strong> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#readme-quick-start">Lancer la démo</a> · <a href="#readme-installation">Installation</a> · <a href="#readme-validation">Résultats</a> · <a href="#readme-reference">Références</a>
</p>

Les agents se coordonnent à l’aide de fichiers Markdown et JSON partagés dans le projet, sans service cloud dédié.

<a name="readme-quick-start"></a>

## Le passage de relais en pratique

Lors d’une revue de code, un agent repère un bug. L’agent chargé du développement le corrige, puis sa session redémarre et la demande initiale réapparaît. **Doit-il refaire le travail ?**

Lancez la démo en local avec Git et Python 3.9 ou une version ultérieure. Elle exécute un véritable test de non-régression dans un projet temporaire, sans modèle, clé d’API ni service en arrière-plan.

```sh
git clone https://github.com/longligooo/agent-collaboration-skill.git agent-collaboration
cd agent-collaboration
python benchmarks/demo.py
```

```text
lead -> scout      NEW
scout -> builder   NEW
builder restarts   DUPLICATE
lead inbox         NEW REVIEW
```

`builder` a déjà répondu. C’est à `lead` de vérifier le correctif. L’ordonnanceur peut déterminer à qui revient la prochaine étape avant même de solliciter un modèle.

<a name="readme-installation"></a>

## Utiliser la compétence dans votre projet

1. **Indiquez à vos outils où trouver [SKILL.md](SKILL.md).** Copiez le dossier cloné ou créez un lien symbolique vers ce dossier à l’emplacement `~/.agents/skills/agent-collaboration/` pour Codex ou `~/.claude/skills/agent-collaboration/` pour Claude Code. Dans Cursor, indiquez le chemin absolu de `SKILL.md` dans une règle du projet. Consultez le [guide de configuration](references/tool-adapters.md).
2. **Ouvrez le même projet dans deux sessions.** Les deux sessions doivent pouvoir lire et modifier les mêmes fichiers de travail, y compris ceux du dossier local `.ai-collab/`. Deux clones distincts ne partagent pas automatiquement ces données.
3. **Attribuez un nom fixe à chaque participant.** Essayez les consignes suivantes sur une petite modification facile à vérifier.

<a name="readme-tickets"></a>

**Session 1 · lead**

> Utilise agent-collaboration. Tu es lead et tu coordonnes le travail. Rédige une spécification et un ticket pour supprimer les doublons dans une liste d’étiquettes en conservant l’ordre de première apparition. Prévois un test de non-régression. Arrête-toi dès que le ticket est rédigé.

Après avoir vérifié le ticket, poursuivez dans la même session.

> Crée un fil de discussion nommé label-order et publie un message pour attribuer ce ticket à builder. Vérifie toi-même le résultat. Ne modifie pas les fichiers du produit et ne fais aucun commit.

**Session 2 · builder**

> Utilise agent-collaboration. Tu es builder. Consulte le fil label-order, lis le ticket et la spécification, puis réalise et teste la modification demandée. Envoie à lead les éléments nécessaires à la revue, dont les résultats des tests. Ne fais aucun commit.

Revenez à la session de **lead** et demandez-lui de consulter `label-order`, puis de comparer les modifications et les résultats des tests aux exigences du ticket. En mode manuel, un bref rappel suffit. Inutile de copier la réponse de l’autre session.

<a name="readme-workflow"></a>

## Que reste-t-il après un redémarrage ?

| Question | Où trouver la réponse ? |
| --- | --- |
| Qu’avions-nous prévu de livrer ? | [La spécification et le ticket](references/tickets.md) consignent les décisions et les critères d’acceptation. |
| Quels problèmes la revue a-t-elle révélés ? | Chaque échange est conservé dans un fichier Markdown immuable, avec les éléments à l’appui et un identifiant stable par problème. |
| À qui de jouer ? | Chaque destinataire dispose d’un signal JSON et de son propre historique des messages traités. |
| Peut-on accepter cette version ? | Vérifiez la revue et les tests requis. L’option [Tâches de développement](references/coding-tasks.md) associe les justificatifs et les revues indépendantes à la version en cours. |

Utilisez des fils distincts pour les travaux en parallèle. Dans un même fil, publiez les messages dans l’ordre. Pour chaque destinataire, le signal pointe vers le dernier message qui lui est adressé. L’accusé de réception ne vaut pas approbation du code.

<a name="readme-validation"></a>

## Résultats des mesures

Nous avons testé **54 passages de relais** sur de petites tâches Python avec des sous-agents Codex. Chaque groupe a traité neuf tâches trois fois. Une nouvelle session a repris le travail après chaque revue. Les deux groupes pouvaient laisser des fichiers.

| Mesure | Fichiers partagés | Avec le skill |
| --- | ---: | ---: |
| Livraisons réussissant tous les tests cachés | 27/27 | 27/27 |
| Défauts révélés par un contre-exemple valide | 18/18 | 18/18 |
| Reprises préservant les acquis et les décisions | 9/9 | 9/9 |
| Doublons ignorés sans écriture | 9/9 | 9/9 |
| Demandes de transmission d’informations manquantes | 0 | 0 |
| Fichier de revue resté identique¹ | 9/27 | 27/27 |

Chaque groupe a réussi **180 contrôles sur 180**. Le protocole expérimental prévoyait les réveils. Nous n’avons pas mesuré le temps humain ni observé de différence de qualité sur ces tâches.

¹ Un contrôle a posteriori a montré que deux lots du groupe témoin regroupaient revue et livraison dans un seul fichier, en conservant la section de revue. Le skill garde chaque revue publiée dans son propre fichier, vérifiable après livraison.

[Méthode et limites](benchmarks/README.md) · [Relevés de chaque essai](benchmarks/results/observations.json) · [Recalculer le tableau](benchmarks/score.py)

<a name="readme-automatic-multi-round-collaboration"></a>
<a name="readme-security-and-scope"></a>

## Automatiser le passage de relais

Écrire dans un fichier ne suffit pas à relancer une conversation. Commencez en mode manuel, puis choisissez entre [l’envoi de messages aux sessions ouvertes](references/scoped-listeners.md) et [les échanges sans intervention humaine](references/tool-adapters.md#automatic-wake-up-with-collabpy-watch). Vérifiez d’abord les autorisations de chaque outil. Ne placez aucun secret dans les fichiers partagés. Recevoir un message n’autorise jamais à déployer, à faire un commit ou à pousser des modifications.

<a name="readme-reference"></a>

[Exemples détaillés](references/examples.md) · [Guide des rôles](references/role-workflows.md) · [Protocole](references/protocol.md) · [Formats de fichiers](references/artifact-format.md) · [Licence MIT](LICENSE)
