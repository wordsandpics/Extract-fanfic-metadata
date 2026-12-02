# Extract Fanfic Metadata 1.4.3

Overwrite every custom column at once, and cleaner fanfiction.net tags.

## New

- **Overwrite all mapped columns.** A new setting under **Update custom columns**
  replaces values in every mapped column, whatever its own Overwrite tick says. Your
  individual ticks are kept (greyed out in the column mapping window) and apply again
  when you turn it off. It's off by default.

## Fixed

- **fanfiction.net pairings and genres.** Pairings written in square brackets, such as
  `[A, B]`, no longer leave stray brackets in your tags. The names become characters and
  the pair is kept as a ship (`A/B`). Genres joined with a slash, such as
  `Hurt/Comfort/Romance`, are split into separate genres, spelled as FanFicFare spells
  them (`Hurt-Comfort`, `Romance`).
