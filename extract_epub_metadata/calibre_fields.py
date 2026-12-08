"""
Mode 2 ("Populate standard Calibre fields") and Mode 3 ("Map metadata to
custom columns"): write recovered metadata directly into real Calibre
fields, bypassing FanFicFare's own "Update Calibre Metadata from Saved
Metadata Column" action entirely.

This deliberately hardcodes FanFicFare's own *default* AO3 field-
composition rules (plugin-defaults.ini) rather than reimplementing its
general personal.ini/replace_metadata templating engine (~1700 lines
across fanficfare/story.py + fanficfare/configurable.py). It will never have FFF's full per-site
customizability; it's a simpler no-round-trip-needed path for the common
case, not a full FFF replacement.

compute_standard_fields() is pure (no Calibre import needed) and unit-
testable the same way as mapping.py/serialize.py -- it formats plain
descriptions as escaped HTML, keeps HTML anthology descriptions (plain ones
become paragraphs), and
defers sanitizing until writing, so it stays importable outside Calibre (Calibre's own
sanitize_comments_html(), which FFF itself uses, needs a real
`calibre.library` package). apply_standard_fields() and
apply_custom_column_mapping() need a live `db`
(calibre.db.cache.Cache, i.e. self.gui.current_db.new_api), do the
sanitization at write time, and can only be exercised via calibre-debug
against a real library.
"""
import re


# FFF's default include_subject_tags for AO3 (plugin-defaults.ini) is:
# extratags, genre, category, characters, ships, status -- where genre and
# category are themselves composites (include_in_genre: genre,
# freeformtags, ao3categories; include_in_category: category, fandoms).
# Flattened here since we're not reimplementing the composite engine --
# 'genre' is included directly rather than reconstructed, which is a no-op
# for AO3/FFF-sourced books (our pipeline never synthesizes a 'genre' key
# for those) but picks up real, distinct data for sites that report their
# own raw genre, e.g. fanfiction.net's "Genre: Romance/Mystery" (confirmed
# against tests/fixtures/fichub-ffnet-composite.epub). Rating and warnings are still
# intentionally excluded, matching FFF's own default (not part of
# include_subject_tags either).
TAG_SOURCE_KEYS = (
    'fandoms', 'ships', 'characters', 'freeformtags', 'ao3categories',
    'genre', 'status', 'extratags',
)


_HTML_TAG_RE = re.compile(r'<[A-Za-z/][^>]*>')


def _anthology_comments(description):
    """An anthology's outer description may be HTML (kept as is) or, as in
    FanFicFare-made anthologies, plain text with one story per line and blank
    lines between. Plain text becomes one paragraph per block, keeping line
    breaks, since Calibre's sanitize_comments_html() would otherwise run it
    all into one paragraph."""
    if _HTML_TAG_RE.search(description):
        return description
    from html import escape
    paragraphs = []
    for block in re.split(r'\n\s*\n', description.strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if lines:
            paragraphs.append('<p>%s</p>' % '<br />'.join(escape(line) for line in lines))
    return '\n'.join(paragraphs)


def compute_standard_fields(fields, anthology_pubdate=False):
    """
    fields: the dict mapping.py::extract_fields() produces.
    Returns a sparse dict of whatever standard Calibre fields can be
    computed: title, authors, tags, comments (HTML, unsanitized), series,
    pubdate, language. Missing source data means a missing key, not a
    fabricated default.

    `series` is passed through as FFF's own "Name [N]" string verbatim --
    Calibre's own db.new_api.set_field('series', ...) parses the trailing
    "[N]" into series/series_index itself (verified via calibre-debug),
    so no parsing is needed here.
    """
    computed = {}

    if fields.get('title'):
        computed['title'] = fields['title']

    author = fields.get('author')
    if author:
        computed['authors'] = author if isinstance(author, list) else [author]

    tags = []
    seen = set()
    for key in (('collectionTags',) if fields.get('collectionType') else TAG_SOURCE_KEYS):
        value = fields.get(key)
        if not value:
            continue
        values = value if isinstance(value, list) else [value]
        for v in values:
            if v and v not in seen:
                seen.add(v)
                tags.append(v)
    if tags:
        computed['tags'] = sorted(tags)

    if fields.get('description'):
        if fields.get('collectionType'):
            computed['comments'] = _anthology_comments(fields['description'])
        else:
            from html import escape
            description = escape(fields['description']).replace('\n', '<br />')
            computed['comments'] = '<p>%s</p>' % description

    series_raw = fields.get('series')
    if series_raw:
        computed['series'] = series_raw

    if fields.get('datePublished'):
        computed['pubdate'] = fields['datePublished']
    elif (anthology_pubdate and fields.get('collectionType')
          and fields.get('collectionEarliestPublished')):
        # Opt-in, like FanFicFare's own anthologies: the earliest story's date.
        computed['pubdate'] = fields['collectionEarliestPublished']

    if fields.get('language'):
        computed['language'] = fields['language']
    elif fields.get('collectionType') and fields.get('langcode'):
        computed['language'] = fields['langcode']

    return computed


STANDARD_FIELD_MAP = {
    'title': 'title', 'authors': 'authors', 'tags': 'tags',
    'comments': 'comments', 'series': 'series', 'pubdate': 'pubdate',
    'language': 'languages',
}


def missing_tags(current, new):
    """The tags in `new` the book doesn't have yet. As in Calibre, capitals
    and extra spaces don't make a different tag, and Calibre stores a comma
    inside a tag as a semicolon."""
    def key(tag):
        return ' '.join(tag.split()).replace(',', ';').lower()
    seen = {key(tag) for tag in current or ()}
    missing = []
    for tag in new:
        if key(tag) not in seen:
            seen.add(key(tag))
            missing.append(tag)
    return missing


def plan_standard_fields(db, book_id, computed, overwrite, add_tags=False):
    pending, skipped = {}, {}
    for key, value in computed.items():
        target = STANDARD_FIELD_MAP.get(key)
        if target is None:
            continue
        # Adding tags removes nothing, so it doesn't wait for Overwrite.
        if (not overwrite and not (add_tags and key == 'tags')
                and standard_field_is_populated(target, db.field_for(target, book_id))):
            skipped[key] = value
        else:
            pending[key] = value
    return pending, skipped


def standard_field_is_populated(field, value):
    """Calibre's blank date and localized Unknown author are placeholders."""
    if field == 'pubdate':
        from calibre.utils.date import is_date_undefined
        return not is_date_undefined(value)
    if field == 'authors' and value:
        import builtins
        translate = getattr(builtins, '_', lambda text: text)
        return list(value) not in (['Unknown'], [translate('Unknown')])
    return bool(value)


def value_matches(current, new):
    """True only when the stored value is certainly what writing `new` would
    leave there; anything uncertain counts as a change and is written."""
    import datetime
    if current is None or new is None:
        return False
    if isinstance(new, (list, tuple)):
        return isinstance(current, (list, tuple)) and tuple(current) == tuple(new)
    if isinstance(new, bool) or isinstance(current, bool):
        return type(current) is type(new) and current == new
    if isinstance(new, datetime.datetime):
        # Compare like with like; mixing a naive and an aware time is a guess.
        return (isinstance(current, datetime.datetime)
                and (new.tzinfo is None) == (current.tzinfo is None) and current == new)
    if isinstance(new, (str, int, float)):
        return type(current) is type(new) and current == new
    return False


def _stored_standard_value(key, value):
    """What apply_standard_fields() hands to Calibre for `key`, or None when
    that can't be worked out here (outside Calibre)."""
    try:
        if key == 'comments':
            from calibre.library.comments import sanitize_comments_html
            return sanitize_comments_html(value)
        if key == 'language':
            from calibre.utils.localization import canonicalize_lang
            return [canonicalize_lang(value)]
    except Exception:
        return None
    return value


def split_unchanged_standard(db, book_id, pending, add_tags=False):
    """Move standard fields whose stored value already matches into a
    separate dict, so the preview can say they are up to date. With
    `add_tags`, pending tags are cut down to the ones the book lacks."""
    changes, unchanged = {}, {}
    for key, value in pending.items():
        target = STANDARD_FIELD_MAP[key]
        if key == 'series':
            # "Name [N]": Calibre stores the name and the number separately.
            match = re.match(r'^(.*\S)\s*\[(\d+(?:\.\d+)?)\]$', value or '')
            same = bool(match and db.field_for('series', book_id) == match.group(1)
                        and db.field_for('series_index', book_id) == float(match.group(2)))
        elif key == 'tags' and add_tags:
            missing = missing_tags(db.field_for('tags', book_id), value)
            if missing:
                changes[key] = missing
            else:
                unchanged[key] = value
            continue
        else:
            same = value_matches(db.field_for(target, book_id), _stored_standard_value(key, value))
        if same:
            unchanged[key] = value
        else:
            changes[key] = value
    return changes, unchanged


def split_unchanged_custom(db, book_id, pending):
    """The same for mapped custom columns."""
    changes, unchanged = {}, {}
    for column_key, value in pending.items():
        if value_matches(db.field_for(column_key, book_id), value):
            unchanged[column_key] = value
        else:
            changes[column_key] = value
    return changes, unchanged


def write_field(db, book_id, field, value, written):
    """Track actual database changes, including progress before an error."""
    changed = db.set_field(field, {book_id: value})
    if book_id in changed:
        written.append(field)


def apply_standard_fields(db, book_id, computed, overwrite, written=None, add_tags=False):
    """
    Writes `computed` (compute_standard_fields()'s output) into the book's
    real Calibre fields via db.new_api.set_field(). Only touches a field
    if `overwrite` is True, or the book doesn't already have a value there
    -- same overwrite-if-enabled pattern already used for the Saved
    Metadata column and identifiers in action.py. Returns the list of
    Calibre field names actually written, for the preview/summary.

    With `add_tags`, tags are appended to the book's current ones (read now,
    so later edits are kept), whatever `overwrite` says.
    """
    from calibre.library.comments import sanitize_comments_html

    written = [] if written is None else written
    for computed_key, calibre_field in STANDARD_FIELD_MAP.items():
        if computed_key not in computed:
            continue
        if computed_key == 'tags' and add_tags:
            current = list(db.field_for('tags', book_id) or ())
            missing = missing_tags(current, computed[computed_key])
            # allow_case_change=False: a tag the library already spells another
            # way keeps that spelling, here and on every other book.
            if missing and book_id in db.set_field(
                    'tags', {book_id: current + missing}, allow_case_change=False):
                written.append('tags')
            continue
        if not overwrite and standard_field_is_populated(calibre_field, db.field_for(calibre_field, book_id)):
            continue
        value = computed[computed_key]
        if computed_key == 'comments':
            value = sanitize_comments_html(value)
        elif calibre_field == 'languages':
            value = [value]
        write_field(db, book_id, calibre_field, value, written)
    return written


# --- Mode 3: custom column mapping -----------------------------------------
#
# Every metadata key this plugin can offer for mapping, categorized by
# "kind" -- drives which Calibre custom-column datatypes each key is
# offered for (below) and how its value gets coerced at write time.
# 'text' = scalar string, 'list' = list of strings, 'int' = real int,
# 'datetime' = real datetime.datetime. Deliberately a fixed, hardcoded
# list (like FFF's own permitted_values table) rather than derived from
# whatever a given book's `fields` dict happens to contain, since the
# mapping is configured once, not per-book.
KEY_KINDS = {
    'title': 'text', 'description': 'text', 'rating': 'text', 'language': 'text',
    'langcode': 'text', 'site': 'text', 'siteabbrev': 'text', 'status': 'text',
    'storyId': 'text', 'storyUrl': 'text', 'sectionUrl': 'text', 'waybackUrl': 'text',
    'chapterslashtotal': 'text', 'formatname': 'text', 'formatext': 'text',
    'byline': 'text', 'series': 'text', 'seriesUrl': 'text',
    'fandoms': 'list', 'ships': 'list', 'characters': 'list', 'warnings': 'list',
    'freeformtags': 'list', 'ao3categories': 'list', 'author': 'list',
    'authorId': 'list', 'authorUrl': 'list', 'lastupdate': 'list',
    'numWords': 'int', 'numChapters': 'int', 'numChaptersTotal': 'int',
    'datePublished': 'datetime', 'dateUpdated': 'datetime', 'dateCreated': 'datetime',
    'collectionUrl': 'text', 'collectionTags': 'list', 'collectionStatus': 'text',
    'collectionStoryCount': 'int', 'collectionCompletedCount': 'int',
    'collectionUnknownCount': 'int',
    'collectionChapterCount': 'int', 'collectionDateBegun': 'datetime',
    'collectionDateUpdated': 'datetime',
    'collectionStoryReport': 'text',
    # True/False lines from a FanFicFare title page; Yes/No columns only.
    'subscribed': 'bool', 'bookmarked': 'bool', 'markedforlater': 'bool',
}

# Synthetic boolean key, not in `fields` directly -- derived from `status`
# at write time (mirrors FFF's status-C/status-I permitted_values entries).
STATUS_COMPLETE_KEY = 'status-C (Completed = checked)'

# Every key the mapping-config UI can offer a row for, KEY_KINDS plus the
# synthetic boolean key -- a stable public list so callers (dialogs.py)
# don't need to reach into KEY_KINDS' internals directly.
ALL_METADATA_KEYS = tuple(KEY_KINDS.keys()) + (STATUS_COMPLETE_KEY,)

# "Anthologies too": a story field whose column can, when ticked, take
# the matching anthology-wide value instead. Values follow FanFicFare's own
# anthology rules (collections.py). Status is the series status the file
# records, never worked out from the stories.
ANTHOLOGY_RATING_HIGHEST = 'highest'
ANTHOLOGY_RATING_ALL = 'all'
ANTHOLOGY_PAIRS = {
    'status': 'collectionSeriesStatus',
    STATUS_COMPLETE_KEY: 'collectionSeriesStatus',
    'datePublished': 'collectionEarliestPublished',
    'dateUpdated': 'collectionLatestUpdated',
    'numChapters': 'collectionChapterCount',
    'fandoms': 'collectionFandoms',
    'characters': 'collectionCharacters',
    'ships': 'collectionShips',
    'rating': {ANTHOLOGY_RATING_HIGHEST: 'collectionHighestRating',
               ANTHOLOGY_RATING_ALL: 'collectionRatings'},
}

# Hover help for each "Anthologies too" control (wording matches SETTINGS.md).
ANTHOLOGY_HELP = {
    'status': 'For anthologies: the series status the file records ("Completed" or '
              '"In-Progress"). Left empty when none is recorded; never worked out from the stories.',
    STATUS_COMPLETE_KEY: 'For anthologies: yes when the series is marked complete.',
    'datePublished': "For anthologies: the earliest story's published date.",
    'dateUpdated': "For anthologies: the latest story's updated date.",
    'numChapters': "For anthologies: chapters across all stories, added up. Blank if any "
                   "story's count is unknown.",
    'fandoms': "For anthologies: every story's fandoms, combined and listed once.",
    'characters': "For anthologies: every story's characters, combined and listed once.",
    'ships': "For anthologies: every story's relationships, combined and listed once.",
    'rating': 'For anthologies. Highest: the highest rating on the site\'s own scale; left '
              'empty when the stories come from different sites or any story is "Not Rated". '
              'All: every rating used in the anthology, comma separated.',
}

def _fields_for_column(fields, metadata_key, anthology_choices):
    """The fields one mapped column reads: for an anthology whose row is
    ticked, the story field is replaced by the anthology value (or left
    empty when the file has none)."""
    choice = (anthology_choices or {}).get(metadata_key)
    if not choice or not fields.get('collectionType') or metadata_key not in ANTHOLOGY_PAIRS:
        return fields
    source = ANTHOLOGY_PAIRS[metadata_key]
    if isinstance(source, dict):
        source = source.get(choice)
        if not source:
            return fields
    target = 'status' if metadata_key == STATUS_COMPLETE_KEY else metadata_key
    view = dict(fields)
    if fields.get(source) not in (None, '', []):
        view[target] = fields[source]
    else:
        view.pop(target, None)
    return view

# Calibre custom-column datatypes this plugin knows how to write to.
SUPPORTED_DATATYPES = (
    'text', 'comments', 'enumeration', 'series', 'bool', 'int', 'float', 'datetime',
)

# Friendlier display names for the mapping-config UI, since the raw
# KEY_KINDS keys are FanFicFare's own internal vocabulary (some are
# self-explanatory, several are jargon). Falls back to the raw key for
# anything not listed here.
FIELD_LABELS = {
    'title': 'Title',
    'author': 'Author(s)',
    'authorId': 'Author ID',
    'authorUrl': 'Author URL',
    'byline': 'Byline',
    'description': 'Summary',
    'rating': 'Rating',
    'language': 'Language',
    'langcode': 'Language Code',
    'site': 'Site',
    'siteabbrev': 'Site Abbreviation',
    'status': 'Status',
    'storyId': 'Story ID',
    'storyUrl': 'Story URL',
    'sectionUrl': 'Story URL (Section)',
    'series': 'Series',
    'seriesUrl': 'Series URL',
    'waybackUrl': 'Wayback Machine URL',
    'chapterslashtotal': 'Chapters (Downloaded/Total)',
    'formatname': 'File Format',
    'formatext': 'File Extension',
    'fandoms': 'Fandom(s)',
    'ships': 'Relationship(s)',
    'characters': 'Characters',
    'warnings': 'Archive Warnings',
    'freeformtags': 'Additional Tags',
    'ao3categories': 'AO3 Category (M/M, F/F, Gen...)',
    'lastupdate': 'Last Update (text)',
    'numWords': 'Word Count',
    'numChapters': 'Chapter Count',
    'numChaptersTotal': 'Total Chapters (if known)',
    'datePublished': 'Date Published',
    'dateUpdated': 'Date Updated',
    'dateCreated': 'Date Recovered',
    STATUS_COMPLETE_KEY: 'Completed? (yes/no)',
    'subscribed': 'Subscribed? (yes/no)',
    'bookmarked': 'Bookmarked? (yes/no)',
    'markedforlater': 'Marked for Later? (yes/no)',
    'collectionUrl': 'Anthology URL',
    'collectionTags': 'Anthology Tags (from EPUB)',
    'collectionStatus': 'Series Completion (from saved page)',
    'collectionStoryCount': 'Anthology Story/Work Count',
    'collectionCompletedCount': 'Anthology Completed Story Count',
    'collectionUnknownCount': 'Anthology Unknown Status Count',
    'collectionChapterCount': 'Anthology Total Chapters',
    'collectionDateBegun': 'Series Begun (from saved page)',
    'collectionDateUpdated': 'Series Updated (from saved page)',
    'collectionStoryReport': 'Anthology Story Report',
}

# Explains what each field actually means/where it comes from -- shown as
# a tooltip on the field's label in the mapping dialog, since the
# friendlier names above don't always make that obvious on their own.
FIELD_HELP = {
    'title': "The story's title.",
    'author': "Each author's name, kept separate.",
    'authorId': "The site's username for the author.",
    'authorUrl': "Link to the author's profile.",
    'byline': 'All author names as one line of text, e.g. "Name1, Name2".',
    'description': "The story's summary.",
    'rating': 'Content rating, e.g. "Teen And Up Audiences" or "Mature".',
    'language': 'Full language name, e.g. "English".',
    'langcode': 'Short language code, e.g. "en".',
    'site': 'The domain the story was posted on, e.g. "archiveofourown.org".',
    'siteabbrev': 'Short site code FanFicFare uses internally, e.g. "ao3".',
    'status': '"Completed" or "In-Progress".',
    'storyId': "The site's internal ID number for this story.",
    'storyUrl': 'Link to the original story.',
    'sectionUrl': 'Same as Story URL, unless only part of the story was recovered.',
    'series': 'First series this work is part of, as "Name [N]" (Calibre splits out the '
              'number itself).',
    'seriesUrl': "Link to that series' page.",
    'waybackUrl': 'The Internet Archive snapshot this copy was downloaded from, when it '
                  'came from the Wayback Machine rather than the live site.',
    'chapterslashtotal': 'Chapters recovered vs. total chapters, e.g. "12/12".',
    'numChaptersTotal': 'The final planned chapter count, only present when the source itself '
                         'reports one -- absent (not zero) for an open-ended, still-updating '
                         'work whose author hasn\'t set a total.',
    'formatname': 'The file the metadata came from: "epub", "txt", "pdf" or "html".',
    'formatext': 'The matching file extension, e.g. ".epub".',
    'fandoms': 'The fandom(s)/canon(s) this story is set in.',
    'ships': 'Relationships/pairings, as tagged on the source site.',
    'characters': 'Characters, as tagged on the source site.',
    'warnings': "Archive warnings, e.g. \"Major Character Death\".",
    'freeformtags': "AO3's freeform/additional tags.",
    'ao3categories': 'AO3 category, e.g. "M/M", "F/F", "Gen".',
    'lastupdate': 'Last-update text FanFicFare uses, e.g. "Last Update Year/Month: 2024/03".',
    'numChapters': 'Number of chapters in the saved copy.',
    'datePublished': 'When the story was first published, as recorded in the file.',
    'dateUpdated': 'When the story was last updated, as recorded in the file.',
    'dateCreated': 'When the file was downloaded, if it records this; otherwise when this '
                   'plugin ran. Not a date from the story itself.',
    STATUS_COMPLETE_KEY: 'True if the recovered status is "Completed", false otherwise.',
    'subscribed': 'Whether the downloader was subscribed to this work on AO3 when it was '
                  'downloaded. Only recovered from a FanFicFare title page that has an "I Subscribed" '
                  'line, otherwise left blank. Not recovered for anthologies.',
    'bookmarked': 'Whether the downloader had bookmarked this work on AO3 when it was '
                  'downloaded. Only recovered from a FanFicFare title page that has an '
                  '"I Bookmarked Story" line, otherwise left blank. Not recovered for anthologies.',
    'markedforlater': 'Whether the downloader had marked this work for later on AO3 when it was '
                      'downloaded. Only recovered from a FanFicFare title page that has an '
                      '"I Marked for Later" line, otherwise left blank. Not recovered for anthologies.',
    'collectionUrl': "The anthology or series URL, not an individual story's.",
    'collectionTags': 'Tags recorded for the anthology as a whole.',
    'collectionDateBegun': 'When the series was begun, from a saved series page.',
    'collectionDateUpdated': 'When the series was last updated, from a saved series page.',
    'collectionStatus': "Whether a saved series page marks the series complete. It doesn't describe each story.",
    'collectionStoryCount': 'Stories found in the anthology, or the work count on a saved series page.',
    'collectionCompletedCount': "Stories known to be complete. Blank if no story's status is known.",
    'collectionUnknownCount': 'Stories with no recognizable completion status.',
    'numWords': "The story's word count. For anthologies, a reliable total across all stories, or a total stated on a saved series page.",
    'collectionChapterCount': "Total chapters across all stories. Blank if any story's count is unknown.",
    'collectionStoryReport': ('A text report of each story in the anthology: "N/M fics complete.", '
                              'then each story\'s status, chapters, words, author, link and dates. '
                              'Long text columns only.'),
}


def field_label(metadata_key):
    return FIELD_LABELS.get(metadata_key, metadata_key)


def field_help(metadata_key):
    return FIELD_HELP.get(metadata_key, '')


def _kind_compatible(kind, datatype, is_multiple):
    """
    Shared compatibility rule between a metadata key's `kind`
    (KEY_KINDS-style: 'text'/'list'/'int'/'datetime') and a custom
    column's datatype/is_multiple -- used both to list which metadata
    keys suit a given column (permitted_keys_for_datatype) and, in
    reverse, which columns suit a given key (compatible_columns_for_key).
    List-kind values are offered for non-multiple text/comments/
    enumeration columns too, since _coerce_for_column joins them
    (', ' or ' & ' for "contains names" columns) rather than rejecting them.
    """
    if datatype in ('int', 'float'):
        return kind == 'int'
    if datatype == 'datetime':
        return kind == 'datetime'
    if datatype == 'series':
        return kind == 'text'
    if datatype in ('text', 'comments', 'enumeration'):
        return kind in ('text', 'list')
    if datatype == 'bool':
        return kind == 'bool'
    return False


def permitted_keys_for_datatype(datatype, is_multiple=False):
    """
    Returns the list of metadata keys (KEY_KINDS keys, plus the synthetic
    STATUS_COMPLETE_KEY where relevant) that make sense to offer for a
    custom column of the given Calibre datatype.
    """
    if datatype == 'bool':
        return [STATUS_COMPLETE_KEY] + [k for k, kind in KEY_KINDS.items() if kind == 'bool']
    return [k for k, kind in KEY_KINDS.items() if _kind_compatible(kind, datatype, is_multiple)
            and (k != 'collectionStoryReport' or datatype == 'comments')]


def compatible_columns_for_key(metadata_key, custom_columns):
    """
    Reverse of permitted_keys_for_datatype: given a metadata key, which of
    `custom_columns` (a field_metadata-shaped dict, e.g.
    db.field_metadata.custom_field_metadata()) can it be written to?
    """
    if metadata_key == STATUS_COMPLETE_KEY:
        return [key for key, column in custom_columns.items()
                if column['datatype'] == 'bool']
    if metadata_key == 'collectionStoryReport':
        # A multi-line report: Long text columns only, as before.
        return [key for key, column in custom_columns.items()
                if column['datatype'] == 'comments']
    kind = KEY_KINDS.get(metadata_key)
    if kind is None:
        return []
    return [key for key, column in custom_columns.items()
            if column['datatype'] in SUPPORTED_DATATYPES
            and _kind_compatible(kind, column['datatype'], bool(column.get('is_multiple')))]


def _coerce_for_column(fields, metadata_key, column):
    """
    Returns (value, ok) for writing `metadata_key`'s value from `fields`
    into a column with the given field_metadata dict, coerced to what that
    datatype expects. ok=False means "don't write anything for this book"
    (missing source data, or -- for enumeration columns -- the value isn't
    one of the column's allowed enum_values, which Calibre would otherwise
    silently no-op on anyway; skip it explicitly instead).
    """
    datatype = column['datatype']
    is_multiple = bool(column.get('is_multiple'))
    is_names = bool((column.get('display') or {}).get('is_names'))

    if metadata_key == STATUS_COMPLETE_KEY:
        status = fields.get('status')
        if not status:
            return None, False
        return (status == 'Completed'), True

    value = fields.get(metadata_key)
    if value is None or value == '' or value == []:
        return None, False
    if metadata_key == 'description' and fields.get('collectionType'):
        from .extractors._text import html_to_text
        value = html_to_text(value)
    kind = KEY_KINDS.get(metadata_key)
    if kind == 'bool':
        # False is a real "no", so only a missing line leaves the column alone.
        if datatype == 'bool' and isinstance(value, bool):
            return value, True
        return None, False
    values = value if isinstance(value, list) else [value]

    if datatype in ('int', 'float'):
        if kind != 'int':
            return None, False
        return value, True

    if datatype == 'datetime':
        if kind != 'datetime':
            return None, False
        return value, True

    if datatype == 'series':
        return values[0], True

    if datatype in ('text', 'comments', 'enumeration'):
        if is_multiple:
            return values, True
        joined = (' & ' if is_names else ', ').join(str(v) for v in values)
        if datatype == 'enumeration':
            enum_values = (column.get('display') or {}).get('enum_values') or []
            if joined not in enum_values:
                return None, False
        return joined, True

    return None, False


def compute_custom_column_values(fields, mapping, column_metadata, anthology_choices=None):
    """
    mapping: {column_lookup_key: metadata_key} as configured in
        plugin_prefs (metadata_key may be STATUS_COMPLETE_KEY).
    column_metadata: db.field_metadata.custom_field_metadata() (or an
        equivalent dict), used to look up each column's datatype/
        is_multiple/is_names/enum_values.
    Pure (no db writes) -- returns {column_lookup_key: value} for whatever
    mapped columns have a coercible value for these fields. A column is
    silently omitted (not an error) if its source key is missing/empty/
    incompatible with that column's datatype -- an incomplete mapping is a
    normal state (unlike Mode 1's required destination column). Used both
    to preview what Mode 3 would write and, via apply_custom_column_mapping,
    to actually write it.
    anthology_choices: {metadata_key: True | 'highest' | 'all'} for rows
        ticked "Anthologies too" (see ANTHOLOGY_PAIRS).
    """
    computed = {}
    for column_key, metadata_key in mapping.items():
        column = column_metadata.get(column_key)
        if not column:
            continue
        source_fields = _fields_for_column(fields, metadata_key, anthology_choices)
        value, ok = _coerce_for_column(source_fields, metadata_key, column)
        if ok:
            computed[column_key] = value
    return computed


def custom_column_is_populated(column, value):
    """Yes/No and number columns count "No" and 0 as filled; a 0-star rating is empty."""
    if (column or {}).get('datatype') in ('bool', 'int', 'float'):
        return value is not None
    return bool(value)


def plan_custom_columns(db, book_id, computed, mapping, column_metadata, overwrite_fields,
                        overwrite_all=False):
    """Split computed custom values for the preview.

    Returns (to write, skipped because already filled, fill-only column keys).
    overwrite_fields: {metadata_key: True} for mapping rows ticked "Overwrite";
    other columns are only filled when empty, and stay fill-only at write time.
    overwrite_all: the settings' "Overwrite all mapped columns"; overrides the
    individual ticks without changing them.
    """
    pending, skipped, fill_only = {}, {}, set()
    for column_key, value in computed.items():
        if overwrite_all or (overwrite_fields or {}).get(mapping.get(column_key)):
            pending[column_key] = value
        elif custom_column_is_populated(column_metadata.get(column_key),
                                        db.field_for(column_key, book_id)):
            skipped[column_key] = value
        else:
            pending[column_key] = value
            fill_only.add(column_key)
    return pending, skipped, fill_only


def apply_custom_column_mapping(db, book_id, computed_values, written=None, fill_only=(),
                                column_metadata=None):
    """
    Writes `computed_values` (compute_custom_column_values()'s output) via
    db.new_api.set_field(). Returns the list of column lookup keys written.
    A `fill_only` column that was filled since the preview is kept (same
    re-check as standard fields).
    """
    written = [] if written is None else written
    for column_key, value in computed_values.items():
        if column_key in fill_only and custom_column_is_populated(
                (column_metadata or {}).get(column_key), db.field_for(column_key, book_id)):
            continue
        write_field(db, book_id, column_key, value, written)
    return written
