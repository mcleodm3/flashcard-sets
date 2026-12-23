# Authoring and publishing card sets

A publisher catalog lists independently importable card sets. Each set has its own stable UUID, content version, manifest and local assets. See the published example sets in `sets/`. The canonical content specification, schemas and reference validators are maintained separately.

## Create a set

1. Use a root `set.json` for a standalone repository, or `sets/<set-slug>/set.json` for a publisher catalog. Use the closest published example as a starting point.
2. Generate a new lowercase UUID for a new set. Start its `contentVersion` at 1 and use meaningful, unique lowercase card IDs within the set.
3. Use text and/or local image blocks on the front and back. A front must contain content. Assessable cards need an answer on the back. Define categories when useful; uncategorized cards are supported. Give image-only fronts a useful index title.
4. Verify questions, answers, explanations and media rights before publishing. Do not publish personal notes, usage history or content you cannot distribute.
5. Validate the complete directory, then add its catalog entry with the matching UUID, title, manifest path, optional description and card count.

## Images

Use JPEG (.jpg or .jpeg) for photographs and PNG (.png) for diagrams or transparency. Store images in the set's own `assets/` directory and reference them by safe, case-sensitive relative paths. Do not reference remote image URLs. The following technical limits apply to imports:

| Technical limit | Maximum |
| --- | --- |
| Encoded image file | 5 MiB (5,242,880 bytes) |
| Decoded image dimensions (width × height) | 25,000,000 pixels |
| Total expanded asset bytes per set | 250 MiB |

Authoring recommendations (not import restrictions):

- Aim for 1,600–2,400 pixels on the longest edge and at least 800 pixels on the shortest edge; do not upscale rare low-resolution photos.
- Aim for 250–750 KB per photograph (approximately 500 KB typical; 1 MB recommended maximum). Use approximately 80–85% JPEG quality.
- Preserve the original aspect ratio. Favor portrait or square images where practical, without removing essential content.
- Choose a clear subject, inspect the finished image, and provide meaningful alt text that does not unnecessarily reveal the answer.
- Record source, creator, image-specific license and modifications. Attribute each image on the card back and in a credits file as appropriate. Keep any required license notices and share-alike terms. Do not assume a public image is freely reusable.

## Update an existing set

- Never change a set UUID. Keep a card's ID for wording, factual corrections, image replacements of the same subject, reordering and category changes.
- If a card's meaning changes substantially, retire its old ID and create a new one. Never reuse an unrelated retired ID.
- Increment `contentVersion` whenever published content changes, including imagery, metadata, categories and order.
- Update the matching catalog entry as necessary. Adding unrelated sets does not change existing sets' versions.

## Validate and publish

Use the reference set and catalog validators before publishing. Confirm required assets decode, remain within bounds, and exactly match their referenced paths. Review factual content independently; validation alone cannot establish accuracy. Commit the manifest, its assets and the catalog entry together. A failed import or update must leave the user's existing library intact. Oversized, corrupt, missing or unsupported images are not automatically repaired or resized by the app.

Share the repository URL for catalog import. Portable local imports are single-set ZIP archives (.cardset or compatible .zip) with `set.json` at the archive root and the required assets alongside it. A text-only `set.json` can also be imported directly.

## Author with AI

Give your assistant the current standard, schemas and validator, and a relevant example. Specify the topic, audience, number of cards, whether there are answers, and image needs. Ask it to verify factual answers, preserve identities during updates, follow the image guidance above, record sources and licenses, and return validated complete set directories. Never publish private source notes or the AI review materials.
