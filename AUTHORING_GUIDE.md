# Authoring and publishing card sets

A publisher catalog lists independently importable card sets. Each set has its own stable UUID, content version, manifest and local assets. See the published example sets in `sets/`. See the [draft content specification](CONTENT_STANDARD.md) for the format contract. Draft reference schemas and validators are available in this repository; the canonical standard is maintained separately.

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

### Card pictures

These are authoring recommendations, not additional import restrictions. A valid picture that does not qualify for fill is shown whole, without filling the card. Existing file type, encoded file size, decoded pixel count and total set asset limits still apply.

**Shape**
- Use 2:3 portrait (width:height). For landscape-only sets, use 3:2.
- The app fills the card with a single eligible picture when its width/height is 0.60 to 0.75 inclusive, or 1.33 to 1.67 inclusive for landscape-only sets, and the minimum width below is met. Trim the edges evenly. For multiple images on a face, retain the existing block layout rather than treating them as a single full-card picture.

**Size**
- Recommended: 1200 × 1800 pixels (1800 × 1200 for landscape-only sets).
- Minimum width to fill the card: 600 pixels (900 for landscape-only sets). Do not upscale a low-resolution source merely to qualify for fill.

**Safe area**
- Keep the subject and essential detail clear of the top 10%, bottom 30% and 6% at each side of the picture. Labels and card text may cover these areas, and edges may be trimmed.
- Review the finished composition with these areas masked. If cropping would remove essential detail, choose a different crop or retain a whole-image composition outside the fill range.

**File**
- Use JPEG at about 80% quality for photographs, ideally under 500 KB.
- Use PNG for diagrams and line art. PNGs with transparent or partially transparent pixels are shown whole on a plain background, even if their dimensions qualify for fill.

**Content**
- Use one picture per card face. Existing valid multi-image faces remain supported.
- Do not put text in the picture that repeats the question or gives away the answer.
- Pictures that must be seen edge to edge, such as maps and charts, should use a shape outside the fill range.
- Every picture needs meaningful alt text that does not reveal the answer. Put the creator, license (with a license link where applicable), source link and any modifications in the image block’s optional credit string. Use the same Markdown subset as card text, including links. If the image is public domain, state that status. Credit is separate from alt; do not add photo attribution as front or back text. Omit credit when no attribution is supplied; an image without the field remains valid. Preserve applicable attribution and license requirements.

## Update an existing set

- Never change a set UUID. Keep a card's ID for wording, factual corrections, image replacements of the same subject, reordering and category changes.
- If a card's meaning changes substantially, retire its old ID and create a new one. Never reuse an unrelated retired ID.
- Increment `contentVersion` whenever published content changes, including imagery, metadata, categories and order.
- Update the matching catalog entry as necessary. Adding unrelated sets does not change existing sets' versions.

## Validate and publish

Use the reference set and catalog validators before publishing. Confirm required assets decode, remain within bounds, and exactly match their referenced paths. Verify that any supplied image credit is nonblank, accurately identifies the source and license, and preserves required links and notices. Do not publish sets using credit until the app supports the field. Review factual content independently; validation alone cannot establish accuracy. Commit the manifest, its assets and the catalog entry together. A failed import or update must leave the user's existing library intact. Oversized, corrupt, missing or unsupported images are not automatically repaired or resized by the app.

Share the repository URL for catalog import. Portable local imports are single-set ZIP archives (.cardset or compatible .zip) with `set.json` at the archive root and the required assets alongside it. A text-only `set.json` can also be imported directly.

## Author with AI

Give your assistant the current standard, schemas and validator, and a relevant example. Specify the topic, audience, number of cards, whether there are answers, and image needs. Ask it to verify factual answers, preserve identities during updates, follow the image guidance above, record sources and licenses in image credit, and return validated complete set directories. Never publish private source notes or the AI review materials.
