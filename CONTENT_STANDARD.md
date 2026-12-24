# Portable card-set format | Draft specification

Version: 1.0 candidate (optional image credit added; schemaVersion remains 1)  
Date: December 23, 2026  
Status: Recommended implementation contract, subject to prototype validation. Not a registered or finalized standard.

## 1. Recommendation and research

Use UTF-8 JSON as the manifest, CommonMark-derived Markdown for human-authored text, and a directory of referenced media. The canonical specification, schemas, authoring guide, example sets and validators are intended for a dedicated standard repository, separate from the private app repository and publisher content repositories. This draft is available in the publisher repository for reference. For portable distribution, package the same directory in ZIP.

This defines a small domain-specific interchange format using widely implemented open specifications. The review found no clearly suitable existing format that combines our lightweight two-sided cards, mixed assessment, categories, stable revision identities, portable offline media and source-independent publishing model.

| Candidate | Assessment |
| --- | --- |
| 1EdTech QTI | Formal educational assessment interchange; XML item model supports substantially more assessment structure than our self-reported outcomes require. Appropriate if future LMS interoperability becomes a priority. |
| Anki text/deck packages | Established flashcard interchange in practice. Text import is convenient but does not capture the required metadata and portable media contract alone. Packaged decks reflect Anki's own notes, card templates, display and study model. Could build adapters later. |
| OpenCards | Uses Markdown or presentation files as flashcard material, useful precedent for author-friendly content but not a fit for our revision and session-independent metadata contract. |
| RSS / Atom | Useful syndication concepts; channel/item and update metadata do not directly define complete set snapshots, two sides, categories, removal or media packaging. Could publish a feed announcing changes later; do not use as the primary interchange format. |
| XML | Valid option with XSD validation and namespaces. More markup for simple sets and unnecessary for required features. |
| Markdown / CSV | Good authoring/interchange for simple text lists; insufficient by themselves for structured mixed media, versioned metadata and category checks. |
| JSON + JSON Schema | Native Swift Codable decoding, widely supported AI authoring, simple structured metadata, straightforward validation, and clean Git diffs. Markdown text retains common formatting. |

## 2. Normative conventions

The included set.schema.json and catalog.schema.json are JSON Schema Draft 2020-12 structural validators for individual sets and publisher catalogs respectively. The set schema includes optional image credit metadata. The set schemaVersion remains 1. This prose also defines semantic constraints (such as unique IDs, referential integrity and asset validation) that the schema cannot enforce. Both must pass. Implement runtime validation in Swift; do not depend on Python on the device.

MUST = required. SHOULD = recommendation. This document is a proposed v1 contract, not an adopted industry flashcard standard. The scope is authored content only. Preferences, sessions, history and backups are separate private formats.

### 2.1 File structure

Each set is a self-contained directory with a manifest named set.json. A standalone repository or portable package contains a single set at its root.

```
example-set/
  set.json
  README.md           # optional author instructions
  assets/
    bird.jpg
    map.png
```

- A public GitHub repository uses either root set.json for a standalone set or root catalog.json for a publisher catalog (see section 2.7). The importer resolves the default branch to a commit and fetches all content from that immutable commit. No private repositories, submodules or Git LFS pointers in v1.
- A text-only unbundled set.json may be imported directly. For local file distribution, sets with referenced media MUST be distributed with their local assets in a portable ZIP archive with set.json at its root. Proposed native file extension: .cardset (ZIP bytes); accept compatible .zip through the in-app picker.
- Relative asset paths are case-sensitive, use slash-separated POSIX paths under assets/, and cannot escape the package. No absolute paths, URLs, drive prefixes, dot/dot-dot components, symlinks or encoded traversal. For v1, directory and basename components use only ASCII letters, digits, underscores and hyphens, followed by the supported lowercase image extension. Maximum path length is 256 characters.
- The app validates and caches all referenced assets before making a set available. Unreferenced files do not affect presentation; reject unsafe archive members even if unreferenced.

### 2.2 Manifest fields

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| schemaVersion | integer | Yes | Format version: 1 for this specification. |
| id | UUID string (canonical lower-case) | Yes | Globally stable authored set identity; generate once. |
| contentVersion | positive integer | Yes | Monotonically increasing author revision, independent of schemaVersion (maximum 9,007,199,254,740,991). |
| title | nonempty string | Yes | Set title. |
| description | string | No | Plain-text description. |
| author | string | No | Attribution. |
| language | string | No | BCP 47 language tag, e.g. en or en-US. |
| license | string | No | License identifier or description, only when the author can grant it. SPDX identifier preferred when applicable. |
| orientation | enum | No | adaptive (default), landscape-only. |
| reversible | boolean | No | false by default. |
| categories | ordered array | No | Optional category objects; default empty. |
| cards | ordered nonempty array | Yes | Card objects, in authored presentation order. |
| extensions | object | No | Namespaced optional informational metadata; readers may ignore. Must not set core behavior. |

Version choices are deliberately simple integers. Content version increases for any distributed change including assets or metadata. A same-ID, same-contentVersion package with differing bytes is an authoring error; do not silently adopt it. An older revision is not applied automatically. The importer may compare a digest of the exact manifest and referenced assets as well as revision/source commit. Commit hash identifies a source snapshot, not a portable content version.

Unsupported schemaVersion MUST fail with an explanatory message and retain the installed copy. A future incompatible format increments schemaVersion; migrations and compatibility must be explicit. New behavior-defining fields require a version understood by the reader. Unknown top-level/card/block fields are rejected rather than silently changing semantics. Namespaced extensions are informational only. The optional image credit field is an additive attribution field in this draft of v1. Existing v1 sets without credit remain valid. Earlier strict v1 readers may reject the new field; do not distribute sets using credit until the app supports it.

### 2.3 Categories

Each category object contains id and title. ID is a stable lowercase slug (ASCII letters/digits separated optionally by hyphens/underscores); title is user-visible. Category IDs MUST be unique within a set. A card can belong to zero or one category in v1. A card.category MUST match a declared id, or be absent. Reserve uncategorized for the app-generated Uncategorized group. Do not author a category with that ID. Display Uncategorized only when applicable. Renaming a category should preserve its ID.

### 2.4 Cards

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| id | lowercase slug | Yes | Unique within set, stable across revisions. |
| title | nonempty string | No | Short index label, required when front contains no text block. |
| category | category id | No | If absent, Uncategorized. |
| assessable | boolean | No | false by default. True requires a nonempty back. |
| front | ordered nonempty array of blocks | Yes | Primary content, rendered by the app. |
| back | ordered array of blocks | No | Optional secondary content; absent/empty means no content. |

Cards belong to one set. Personal identity is (set UUID, card ID), never title, index or text. Authors keep IDs when correcting or clarifying a card, but assign a new ID if its meaning changes substantially. Revising an answer under an existing ID preserves its history. Never reuse retired IDs for unrelated cards. The ordered cards array determines authored sequence.

If a card has no text block on its front, supply an informative index title. Avoid revealing answers in the title or accessibility description where possible. An accessible alternative to a visual-only exercise may require author-provided equivalent text.

### 2.5 Content blocks

Each face contains zero or more ordered blocks; the front must contain at least one supported block. The app chooses typography, layout and image fit.

Text:

```json
{"type":"text","text":"Canberra.\n\nChosen as Australia's capital in 1908."}
```

Images:

```json
{"type":"image","path":"assets/okapi.jpg","alt":"Dark brown hoofed mammal with large ears, pale face and striped upper legs.","credit":"Photo: Trisha Shears from Louisville, Kentucky, United States. [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/). [Source photograph](https://commons.wikimedia.org/wiki/File%3AOkapi001.jpg). JPEG recompressed for whole-image presentation."}
```

- Text is nonblank Unicode; default interpretation is the supported Markdown subset (paragraphs, headings, emphasis, lists, line breaks, standard inline links). No raw HTML, scripts, remote images, arbitrary CSS or embedded media markup. Render unsupported Markdown constructs safely as text where possible; do not create active HTML. Links require explicit user action, use allowed schemes and never auto-fetch. Images use image blocks rather than Markdown image syntax.
- Image uses a validated local .png, .jpg or .jpeg file. Other image formats can be evaluated in later revisions. alt is a nonblank accessibility description. An image block MAY include credit, an optional nonblank string containing image attribution in the same supported Markdown subset as text, including inline links. Record the creator, license (link to the license where applicable), source link and any modifications; identify public-domain status where applicable. Credit is separate from alt and card face text. The app must make the credit accessible to users, including its links, without treating it as a question, answer or an additional content block. It may be shown separately from the card face to avoid revealing answers. Do not duplicate credit as card text. Text blocks do not support credit. An absent credit remains valid. The app uses fill for eligible pictures and whole-image fit otherwise, as described in Card pictures below. Do not specify pixel size, cropping, font, colors or layout in the manifest.
- This discriminated block structure permits future audio/video blocks in a future version. Audio/video are not valid v1 block types; fail clearly rather than silently omit them.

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
- Every picture needs meaningful alt text that does not reveal the answer, and a recorded source, creator and license or public-domain status. Put attribution and any cropping, resizing or other modifications in the image block’s credit field. Preserve applicable attribution and license requirements.

### 2.6 Example

```json
{
  "schemaVersion": 1,
  "id": "a8c54798-79cb-498b-8933-591036f7a1b9",
  "contentVersion": 1,
  "title": "General Knowledge",
  "categories": [{"id":"geography","title":"Geography"}],
  "cards": [
    {
      "id":"capital-australia",
      "category":"geography",
      "assessable":true,
      "front":[{"type":"text","text":"What is the capital of Australia?"}],
      "back":[{"type":"text","text":"**Canberra.**\n\nChosen in 1908."}]
    },
    {
      "id":"planet-day",
      "assessable":true,
      "front":[{"type":"text","text":"Which planet has the shortest day?"}],
      "back":[{"type":"text","text":"Jupiter."}]
    }
  ]
}
```

The second card is Uncategorized. See the included examples for conversation, mixed assessability and image-only fronts.

### 2.7 Publisher catalog

A publisher may maintain multiple independently versioned sets in one public repository. Catalog schema version 1 is a draft companion format, independent of the set schema version. The individual set directories follow section 2.1 without modification.

```
publisher-repository/
  catalog.json
  README.md
  sets/
    conversation/
      set.json
    trivia/
      set.json
    visual/
      set.json
      assets/
        shape.png
```

The root MUST contain exactly one of set.json and catalog.json. Catalog entries MUST identify self-contained sets in the same repository. A catalog is discovery metadata, not a set or a subscription.

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| schemaVersion | integer | Yes | Catalog format version: 1. |
| title | nonblank string | Yes | Publisher catalog title. |
| sets | array | Yes | Ordered list of entries; may be empty. |

Each entry:

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| id | canonical lower-case UUID | Yes | Same stable identity as the referenced set.json. |
| title | nonblank string | Yes | Same title as the referenced set. |
| path | string | Yes | Repository-relative manifest path, e.g. sets/trivia/set.json. |
| description | string | No | If present, same description as the referenced set. |
| cardCount | positive integer | No | If present, exact number of cards in the referenced set. |

```json
{
  "schemaVersion": 1,
  "title": "Example publisher",
  "sets": [
    {
      "id": "093a7346-3585-44f8-9d07-f9cfa6fcea05",
      "title": "Conversation starters",
      "path": "sets/conversation/set.json"
    }
  ]
}
```

- Entries MUST have unique IDs and unique paths. The ID and any listing metadata MUST match the referenced manifest. The manifest remains authoritative for card content, version and metadata.
- Draft path convention: sets/<directory>/set.json, where the directory is a nonempty ASCII letters/digits/underscore/hyphen name. Paths are case-sensitive, at most 256 characters, and cannot use URLs, traversal, symlinks or encoded components. Asset paths resolve relative to the selected set directory, not the repository root. Nested catalogs are not supported.
- Follow the catalog schema and semantic checks, including the JSON nesting limit of 64 levels. Proposed prototype limits: 5 MB catalog, 1,000 entries. Validate these limits with representative publishers.
- A directory may move if the catalog entry retains the set ID and points to the new valid manifest. Publish changes to the catalog and affected manifests/assets together. Each set retains its own contentVersion; a catalog edit alone does not imply a new set revision.
- The catalog does not contain personal state. Unknown schema versions or fields are rejected. Portable packages remain single-set packages; catalog imports use public repository URLs.

## 3. Import and distribution

Use one validation/import pipeline for bundled samples, local files, source links and repository URLs. A valid manifest alone is insufficient if required assets are missing.

### Repository import

1. Accept a canonical public https://github.com/OWNER/REPO URL (optional trailing slash or .git suffix). Normalize; reject other hosts/path shapes, embedded credentials, query parameters and arbitrary redirects unless explicitly supported.
2. Resolve default branch and immutable commit ID. Identify the root manifest type. For a standalone repository retrieve root set.json. For a publisher repository validate catalog.json, display the available sets and let the user select individual sets. A catalog entry is only a listing until its set is validated. Never mix files from different commits.
3. Fetch the selected set manifests and required assets from that commit. Enforce bounds, validate structure, semantic relations and decoded image contents, including catalog-to-manifest identity and metadata. Compare set identity with installed library. Preview title, author, description, revision, card count and categories; confirm.
4. Stage each validated package and atomically publish local data per set. Record canonical repository source, source model, set ID, manifest path, revision, commit, integrity digest and last-check status. Allow per-set opt-in to auto-check. Report errors per selected set; do not partially install an invalid individual set.
5. On later checks, compare the commit/revision; retrieve only when necessary. For catalog sources resolve the installed set ID through the latest valid catalog, including a moved path. Confirm the referenced manifest has the same ID and apply the normal per-set revision rules. Do not import newly listed sets or notify about unrelated catalog changes. A missing entry, identity mismatch or unavailable/invalid source leaves the prior set and personal state intact and reports failure. Notify in-app once when a new valid revision of that set is applied. Honor cache validators and rate limits. A repository changing between standalone and catalog layouts requires a separate source-transition decision.

Manual import of a revision with the same set ID and valid newer content should use the update preview, not create another library identity. Different source with the same ID needs explicit source-change approval. Repeated import of identical content is a no-op.

### Share links

Proposed canonical shape after app naming/domain selection: https://<controlled-host>/import?repo=<percent-encoded GitHub repository URL>. For a specific catalog-listed set, add &set=<canonical set UUID>; resolve the UUID using the catalog, never a user-supplied path. Without a set parameter, a publisher link opens its catalog. A missing or invalid referenced set fails explicitly. A static page with the associated domain file supports iOS Universal Links and gives non-app recipients a way to copy the repo URL. A registered custom URL scheme can be a fallback or early prototype; prove links in Messages, Mail and Safari. Ordinary github.com URLs cannot be claimed by this app. No server-side accounts/API required. Do not publish a new domain or website without approval. All deep links must validate their parameters and show an import preview before changing local data.

### File import/export

Text-only sets can import standalone JSON. Use .cardset package for general sharing/export; it contains set.json and referenced media, not the user's interaction history. The share sheet may also provide the app-compatible source link. Use a distinct private backup format and identifier; never mistake backups for shareable sets.

## 4. Validation and trust boundary

Structural validation: required fields, types, enums, versions, nonempty front, assessable back, image-only title, identifier patterns and supported block types.

Semantic validation: duplicate card/category IDs, unknown category references, reserved IDs, canonical UUID, whitespace-only text, alt or supplied credit, safe paths, real media type and decode, all referenced assets present, stable source identity, monotonic revision. Reject duplicate JSON object keys if detected; make parser behavior deterministic. Apply the same untrusted-input rules to catalogs, including duplicate entry IDs/paths, safe paths and matching set metadata. Enforce input and resource limits before fully decoding, including JSON nesting depth, actual expanded archive size, file count, path length and image dimensions. Reject archive traversal, symlinks, duplicate normalized paths, encrypted archives and nested archives. Treat publisher-supplied links, names and text as untrusted.

Agreed JSON nesting limit: 64 levels; reject JSON nested more than 64 levels. Existing image and set asset limits: 5 MiB (5,242,880 bytes) per encoded image, 250 MiB total expanded asset bytes and 25,000,000 decoded pixels per image. Other proposed prototype limits (not product commitments): 5,000 cards/set, 5 MB manifest, at most 10,000 archive entries, maximum 16 blocks per face. Verify with representative sets and devices. Return specific errors; allow no partial import of an individual set. Transport over HTTPS. The app must not execute instructions in content or access private data based on it.

## 5. Authoring workflow

- Copy an example set, choose a new UUID using a standard UUID generator, make meaningful unique card IDs and set contentVersion to 1.
- Add categories at set level and refer to their IDs.
- Write short clear card fronts, accurate answers, brief explanations, meaningful alt text and image credit. Review factual content and rights to all assets before publishing.
- Keep assets in the stated folder; no remote image dependencies. Run the validator and correct all failures.
- On published updates, increment contentVersion and preserve IDs unless replacing the meaning. Publish manifest and assets together in a single commit.
- For a publisher repository, maintain catalog.json with a unique entry for each published set. Validate the catalog and every referenced set before publication. See AUTHORING_GUIDE.md for the author workflow and AI instructions.
- Keep a README with attribution, license and source information. Separate the license of the specification from each author's content license. A public specification license has not yet been selected; no new license is granted by publishing this draft for reference.

A release-ready CLI validator is a later development output. Draft reference schemas and structural/semantic directory validators are included in this repository, along with tests for image credit. The reference handoff also includes three small standalone fixtures and a publisher catalog fixture reusing those same set identities.

## 6. References consulted

- 1EdTech QTI: https://www.1edtech.org/standards/qti
- QTI specifications: https://www.1edtech.org/standards/qti/index
- Anki supported imports: https://docs.ankiweb.net/importing/intro.html
- Anki collection/note/deck model: https://docs.ankiweb.net/getting-started.html
- OpenCards: https://opencards.info/
- RSS 2.0: https://www.rssboard.org/rss-specification
- JSON Schema Draft 2020-12: https://json-schema.org/draft/2020-12
- CommonMark specification: https://spec.commonmark.org/
- GitHub repository Contents API: https://docs.github.com/en/rest/repos/contents
- Apple associated domains: https://developer.apple.com/documentation/xcode/supporting-associated-domains
