# Changelog

## [1.4.4] - 2026-12-10

- **Tags: add, don't replace** is a new setting under Update standard Calibre metadata.
  Tags already on a book are never removed, even with Overwrite ticked; only
  missing ones are added, and the preview lists them. Other fields are not affected.
  Off by default.

## [1.4.3] - 2026-12-02

- **Overwrite all mapped columns:** a new setting under Update custom columns replaces
  values in every mapped column, whatever its own Overwrite tick says. The individual
  ticks are kept (greyed out in the column mapping window) and apply again when it's
  turned off. Off by default.
- fanfiction.net stories: bracketed pairings such as `[A, B]` no longer leave stray
  brackets in tags. The names become characters and the pair is kept as a ship (`A/B`).
  Slash-joined genres such as `Hurt/Comfort/Romance` are split into separate genres,
  spelled as FanFicFare spells them (`Hurt-Comfort`, `Romance`).

## [1.4.2] - 2026-11-26

- New installs start with **Update standard Calibre metadata** on and **Save all extracted
  metadata** off, so the first run works without choosing a column. Existing settings
  don't change.
- The settings window lists **Update standard Calibre metadata** first, then **Update
  custom columns**, then **Save all extracted metadata** (for FanFicFare).
- Each book's preview starts with a short summary: how many standard fields and custom
  columns were found, how many will be written, kept or are already up to date, what
  happens to Saved Metadata, and whether anything will be written at all.
- The preview lists values Calibre already holds as **Already up to date** instead of
  values to write. A book with nothing new says "Everything is already up to date" and
  can't be selected.
- After writing, the message counts books that were already up to date, for example
  "Updated 0 of 1 selected book(s). 1 already up to date; nothing needed changing."
- Fix: settings are shared by all your libraries. Pressing OK in a library that lacks some
  of your columns no longer removes those column mappings, their Overwrite and
  Anthologies too ticks, or the Saved Metadata column for your other libraries. Such
  columns show as "not in this library".
- Fix: the message no longer says anthologies don't receive Saved Metadata after every
  anthology run. The preview mentions it only when Save all extracted metadata is on.

## [1.4.1] - 2026-11-25

- Fix: FanFicFare title pages that include its optional AO3 lines (Chapters/Total Chapters,
  Total Chapters, AO3 Categories and Freeform Tags) are now read. Chapter Count, AO3 Category
  and Additional Tags columns filled for these books were left empty before.
- Fix: the series and series link are now read from FanFicFare's linked Series line.
- New: Subscribed, Bookmarked and Marked for Later (yes/no) can be written to Yes/No
  columns. They come from FanFicFare title pages that have the "I Subscribed", "I Bookmarked
  Story" or "I Marked for Later" lines, which FanFicFare writes only when it was logged in
  to AO3 and the entries are in its title-page list. They show the state on download day, and
  books without the lines stay blank. They aren't filled for anthologies.
- Fix: labels an author typed inside a story's summary (a bold "Status:" or "Warnings:")
  no longer replace the real values on FanFicFare title pages.
- Fix: anthology chapter totals now count stories whose title page has only the
  "Chapters/Total Chapters" line.
- Fix: stories linked through m.fanfiction.net are recognized as fanfiction.net.
- Books you already ran need to be extracted again to pick these up.

## [1.4.0] - 2026-11-18

- Custom columns get an **Overwrite** tick per row in the column mapping. Unticked
  columns are only filled when empty; ticked ones are replaced, as before. All rows are
  off by default, so **tick the columns you want kept up to date** (for example Status
  or the Anthology Story Report, which 1.3.0 always refreshed).
  The preview lists columns kept because they already have a value. When upgrading from
  1.2.x or earlier with the anthology report set to overwrite, its tick starts on.
- "Also for anthologies" in the column mapping is now called **Anthologies too**, and
  comes after **Overwrite**.
- The column mapping's headings stay in place while you scroll.

## [1.3.1] - 2026-11-15

- Read AO3 HTML downloads directly, as Calibre stores them (ZIP, or HTML), with no
  conversion to EPUB. AO3 currently offers only HTML downloads. Title and author replace
  Calibre's "Title - author - fandom" and "Unknown". Saved web pages and other HTML still
  need converting to EPUB first.
- Read AO3 EPUBs made with ficdownloader: tags, series, chapters, dates, status,
  summary and the story link from its "About" page.
- Fix: AO3 Saver EPUBs now get their authors (co-authors listed separately), summary
  and the original AO3 link instead of the AO3 Saver address, so FanFicFare can update them.
- Recover the series, series link and author link from FanFicFare title pages when
  the file records them nowhere else, as in shared FanFicFare downloads.

## [1.3.0] - 2026-11-08

- Anthologies can fill your story columns: tick **Also for anthologies** in the column
  mapping for Status (the series status), Completed?, Date Published (earliest story),
  Date Updated (latest story), Chapter Count, Fandom(s), Characters and Relationship(s).
  Rating can use the highest rating or list them all. Off by default.
- Optionally set Calibre's Published date for anthologies to the earliest story's date.
- The anthology report is now the **Anthology Story Report** field in the column mapping,
  with the same text. The separate "Extract story status from anthology" menu item and the
  Anthology Status settings tab are removed; your report column is added to the mapping
  automatically. Mapped columns are always refreshed, so the report's own overwrite
  setting no longer applies.
- Fix: anthology Comments written by standard metadata lost their line breaks; plain-text
  anthology descriptions now keep one paragraph per line, as when Calibre imports the file.
- Store fanfiction.net ratings as FanFicFare does ("M" rather than "Fiction M"),
  whichever tool saved the file.

## [1.2.2] - 2026-11-06

- Recover the fandom from FanFicFare title pages of AO3 and fanfiction.net EPUBs,
  where it is listed under Category. Fandom columns and Tags now include it.
- Rename the AO3 Category mapping field to "AO3 Category (M/M, F/F, Gen...)" so it is
  not mistaken for FanFicFare's Category.
- Use "anthology", FanFicFare's term, instead of "collection" in field labels,
  hover help, previews and documentation. Existing column mappings are kept.
- Add a [Settings and fields](SETTINGS.md) guide, and hover help for every
  custom-column field. Date Recovered's help now says it uses the file's download date when recorded.

## [1.2.1] - 2026-11-05

- Rename the plugin to Extract Fanfic Metadata, as it also reads TXT and AO3 PDF files.
  Calibre treats this as a new plugin; remove Extract Epub Metadata after installing it.
  Settings and the toolbar button are kept. Recovery behavior is unchanged.

## [1.2.0] - 2026-11-03

- Read recognizable AO3-generated PDF headers directly through the existing preview
  and write modes. EPUB and TXT remain preferred; unsupported PDF layouts are explained.
- Recover clean titles, bylines, summaries, plural Categories and explicit story
  links from more AO3 HTML-to-EPUB conversions.
- Add synthetic PDF fixtures and isolated Calibre PDF checks.

## [1.1.0] - 2026-10-23

### Fixed
- Refresh the book list, selected Book Details and tag browser after metadata
  writes, so counts and chapters appear without running another plugin. The same
  refresh follows anthology-report writes; books with no changes are not refreshed.

### Added
- FicLab EPUB extraction from marked front matter: labeled counts, status, rating,
  explicit matching author profiles, and uncategorized tags. Summary word counts
  take precedence over EPUB extent; date offsets are preserved. Checked against
  four fanfiction.net exports from FicLab 1.0.111 and 1.0.113.
- Separate TXT readers for spaced/wrapped archive headers and AO3/SquidgeWorld
  PDF-style prefaces. PDF pairing categories remain separate from fandoms.
- Partial recovery from detached PDF columns: retain explicit facts, omit uncertain
  author/tag assignments, and explain the omissions in the preview.
- Direct TXT archive-header extraction, checked against five distinct fanfiction.net
  stories. Supports optional fields, label aliases, English/Spanish text, dated
  timestamps, and grouped counts through the existing preview and write modes.
- TXT is used for books without EPUB. Opening headers are bounded, chapter notes
  are excluded, missing URLs are not guessed, and unrecognized headers are explained.

### Development
- Public regression tests now use synthetic EPUB/TXT examples with descriptive
  filenames and titles. Original source stories are retained privately and are
  excluded from the repository and release packages.

## [1.0.0] - 2026-10-01

### Added
- Explicit support for AO3 EPUBs downloaded with ao3downloader, verified against five
  real downloads, including coauthored and ongoing works, with Calibre writes and
  FanFicFare Saved Metadata round trips.
- A conservative labelled-header fallback for PDF-reflow EPUBs: title, rating, fandom,
  pairing, warning text, exact word counts, and explicitly marked original LiveJournal
  post URLs. Approximate counts and dates embedded in author notes are skipped.
- Collection-aware metadata extraction for epubmerge anthologies and EPUBs with a primary
  series URL, including safe outer metadata and explicitly available series facts.
- Anthology totals use the ordinary Word Count mapping. Calculated totals require reliable
  counts for every story; additional collection mappings cover work counts and series facts.
- Per-story authors, URLs, dates, summaries, ratings, and warnings in anthology previews;
  compact reports include authors, URLs, and dates.
- Regression checks using the expanded real EPUB fixtures and a separate real-Calibre
  scratch-library smoke check.

### Changed
- Requires Calibre 6.0 or newer; Calibre 5.x is no longer supported. Verified on 6.0 and 9.15.
- Author ID and Author URL are recovered only from explicit metadata or links, rather than
  derived from a bare author name. Some OPF-only books will no longer fill those mapped columns
  or include those fields in Saved Metadata.
- Saved Metadata is skipped when the URL FanFicFare will use is missing or unsupported;
  standard metadata and custom-column updates remain available. An existing Calibre URL/URI
  takes precedence over the URL recovered from the EPUB, matching FanFicFare's behavior.
- Ordinary Calibre Comments are written as escaped HTML paragraphs with preserved line breaks.
  Collection Comments retain their outer rich description.

### Fixed
- Series names come from AO3's series links without surrounding navigation text.
- Anonymous and other bare author names no longer produce invented AO3 profile URLs.
- OPF summaries preserve paragraph breaks and decode HTML entities; generated link markup
  escapes names, titles, and attribute values.
- Standard updates fill blank Calibre publication dates and Unknown authors without overwrite.
- All-unknown anthology statuses no longer write a misleading completed count.
- Conflicting Saved Metadata destinations cannot be selected in configuration; validation
  occurs before closing on Calibre versions that support the hook.
- Unsupported FanFicFare imports are explained in previews and zero-update confirmations.
- FanFicFare support checks respect existing Calibre identifiers, including planned original
  URL additions when a book has a Wayback URI.
- The real-Calibre harness computes its counts, checks multiple FFF fields, exercises independent
  overwrite flags and preview selection, and explicitly enables assertions under optimized Python.
- AO3 download bylines preserve coauthors as separate names, IDs, and profile URLs,
  including when conversion splits the byline into a second preface document.
- EPUBs without a matching PDF header no longer fail while recording extraction sources.
- Collections cannot be mistaken for their first story or written as FFF Saved Metadata.
- Saved Metadata destinations cannot also receive custom mappings or anthology reports.
- Previews show standard fields, custom columns, then raw metadata, explain kept values,
  and disable writing when there are no eligible changes.
- Confirmation counts actual changed books; per-book write failures retain and report
  partial changes while allowing subsequent books to continue.
- Space-grouped AO3 word counts are read in full. Ambiguous anthology counts are skipped.

## [0.3.0-beta] - 2026-09-25

### Added
- AO3 works recovered from an Internet Archive **Wayback Machine** snapshot. The
  snapshot URL (`web.archive.org/web/<timestamp>/https://archiveofourown.org/works/…`) is
  unwrapped to the canonical AO3 URL for the story URL, so site, story ID, author link and
  FanFicFare's adapter lookup all work as for a direct AO3 download. The snapshot URL is kept as
  a new **Wayback Machine URL** field (`waybackUrl`) in the Saved Metadata, also mappable to a
  custom column.
- Tags, rating, warnings, fandom, relationships, characters, language, stats and summary are
  recovered from AO3's *work page* metadata block (as WebToEpub saves it), not just from the
  preface of AO3's own downloads. Works with both WebToEpub's "Information" page and a whole
  AO3 page saved by the "Save as eBook" browser extension (which strips all CSS
  classes); the latter also yields the work's title and author from the page.
- AO3's own **PDF** downloads converted to EPUB (e.g. in Calibre): rating, warnings, category,
  fandoms, relationships, characters, tags, series, stats, title, author and summary are read
  from the preserved AO3 preface page.
- **Series** is now recovered (from AO3 downloads, AO3 work pages and AO3 PDFs) — FanFicFare's
  own `series`/`seriesUrl` keys, written to Calibre's Series field by "Update standard Calibre
  metadata" and mappable to a custom column.

### Fixed
- Story URLs on AO3's old `download.archiveofourown.org` host are recognized, and normalized to
  `https://archiveofourown.org/works/…`.
- Calibre's "Unknown" placeholder author is no longer treated as a real author name (it produced
  an AO3 profile link for a user called "Unknown").
- "Update standard Calibre metadata" read the wrong series key (FanFicFare's *second* series).
- A whole AO3 page saved as an EPUB carries the *page's* metadata in the EPUB itself — the
  browser-tab title ("Title - author - Fandom [Archive of Our Own]"), "Organization for
  Transformative Works" as author, and AO3's site tagline as description. Those no longer
  override the real title/author/summary recovered from the page.
- The `url` identifier is now added even when the book already has a `uri` identifier, if that
  `uri` is a Wayback Machine snapshot (Calibre imports one from these EPUBs). FanFicFare reads
  `url` first, so it now gets the real AO3 URL; the snapshot `uri` is left in place.
- AO3 stats with no whitespace between entries ("Chapters:1/1Comments:41") no longer turn a
  finished work into In-Progress with no chapter total.

## [0.2.1-beta] - 2026-08-27

### Added
- A separate **Total Chapters (if known)** field, mappable to its own custom column —
  previously the only way to get a chapter total was the combined "x/y" text field, with no way
  to get just the total as its own number (e.g. for a template column that composes its own
  "x/y" display from two separate int columns). Absent, not zero, when the source itself doesn't
  know the total yet (an open-ended, still-updating work).
- The custom column mapping dialog now labels its two columns ("Extracted Field" / "Write To
  Column"), so it's clear at a glance which side is this plugin's data and which is your Calibre
  column — the dropdown lists every column that's merely *type-compatible*, not just ones that
  are semantically related, which could look like a mismatch without the header.

### Fixed
- A FanFicFare-downloaded EPUB whose spine has Calibre's own auto-inserted cover page (commonly
  named literally `titlepage.xhtml`) ahead of the real title page could lose its entire
  category/genre/status/dates/chapters/words silently — the extractor gave up on the first
  title-page-shaped file it found even when that file turned out to have no actual content.
- AO3 singularizes some of its own preface labels when there's exactly one tag in that category
  ("Relationship:" instead of "Relationships:" for a single-pairing work) — only the plural form
  was recognized, so ships were silently dropped entirely for any single-relationship work.

## [0.2.0-beta] - 2026-07-28

### Added
- Recovers metadata from fanfiction.net stories, from two additional sources beyond the
  original AO3/FanFicFare-focused extraction:
  - Front-matter pages generated by [fichub.net](https://fichub.net) (recovers fandom, rating,
    status, chapters/words, dates, and more).
  - fanfiction.net's own native story-info page, as saved by the
    [WebToEpub](https://github.com/dteviot/WebToEpub) browser extension (recovers the same
    fields, plus author profile link/ID and fandom from the site's own breadcrumb).
- **Show confirmation after writing** — a new toggle (on both the Extraction and Anthology
  Status tabs) to turn off the "Updated N of M books" popup after a run.

### Fixed
- A book with a fandom recovered from fanfiction.net would lose it from Tags the moment
  FanFicFare's own "Update Calibre Metadata from Saved Metadata Column" action ran — FFF has no
  fanfiction.net-specific config, so it reads the fandom from a different metadata key than it
  does for AO3. Verified fixed directly against FanFicFare's own Tags-computation logic.
- A title page whose chapter count was reported as "n/?" (final count not yet known) could crash
  Calibre outright when writing to an integer custom column.
- Some title pages (e.g. from fichub.net) use a plain `<p>Label: value</p>` layout instead of
  FanFicFare's own `<b>Label:</b> value` layout; these were previously invisible to extraction
  entirely, silently dropping every field past title and author.
- An EPUB with more than one `<dc:source>` tag in its metadata (as WebToEpub produces — one per
  chapter, plus the cover image) could pick up the cover image URL as the story URL instead of
  the actual story.
- `genre` now also contributes to the Tags composite when directly updating standard Calibre
  metadata (previously only used for the Saved Metadata column).

## [0.1.0-beta] - 2026-07-21

Initial public beta release.

### Added
- **Save all extracted metadata** — writes recovered metadata into a Saved Metadata custom
  column in FanFicFare's own native format, ready for FFF's "Update Calibre Metadata from Saved
  Metadata Column" action.
- **Update standard Calibre metadata** — writes directly to Title, Author, Tags, Series and
  Comments using FanFicFare's default AO3 field-composition rules, no FFF round trip required.
- **Update custom columns** — a configurable mapping from recovered metadata fields to your own
  custom columns.
- **Extract story status from anthology** — a separate action for epubmerge-bundled anthology
  EPUBs (e.g. a downloaded AO3 series), recovering each individual fic's own completion status
  instead of just the bundle's single aggregate status, and writing a per-fic breakdown into a
  column you choose.
- Toolbar dropdown for quick access to both actions plus settings, without needing to select
  books first.
- Preview dialog before any writes, with per-book opt-out, for every mode above.
