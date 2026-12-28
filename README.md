# Flashcard sets

A collection of independently importable card sets for the Flashcard App, including conversation starters, trivia and study material.

## Using the sets

The repository URL is the source for the app's publisher catalog:

https://github.com/mcleodm3/flashcard-sets

When catalog import is available in the app, open Import, paste the repository URL and choose the sets you want. Each set is imported and updated independently.

The catalog contains five onboarding sets and 290 cards, including 50 photograph-based cards. Image source and license information is stored in the image block’s credit field and also recorded in each visual set’s PHOTO_CREDITS.md.

The license specified in each set's manifest applies only to the card text. Photographs retain their individual licenses, as documented in their image credits.

## Repository structure

```
catalog.json
sets/
  <set-name>/
    set.json
    assets/       # optional
```

The root catalog lists the published sets by stable ID, title and manifest path. Every set is self-contained and versioned independently.

## Authoring and updates

See [AUTHORING_GUIDE.md](AUTHORING_GUIDE.md) for set structure, image rules, stable IDs, versioning and publishing. The [draft content standard](CONTENT_STANDARD.md) includes the current card-picture recommendations.

- Follow the draft card-set and publisher catalog standards used by the app.
- Give each new set a unique UUID and use stable card IDs within it.
- Keep images and other required files within the set's own directory.
- Validate each set and its catalog entry before publication.
- Increment a set's content version for published changes. Keep existing card IDs when the meaning of a card is unchanged.
- Include appropriate attribution and licensing information for each set.

The canonical specification and reference tools will be published separately after testing. Draft reference schemas and Python directory validators are included here for content authoring; this repository does not contain the app’s source code.

This is a public repository. Do not commit personal usage history, private notes or other personal information.
