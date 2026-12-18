# Search and filter behavior

Public incident search is intentionally forgiving: whitespace is trimmed, short pauses are debounced, and obsolete requests are cancelled so an older response cannot replace newer results. State and city filters are coupled; changing state clears the selected city.

When no records match, show the active context and offer a route back to broader exploration.
