# House kit, vendored core files

Copied from the shared UI kit package that the Pages and CI workflows already pin (commit
`bc5dfecfb03e344fe875751192bd4330da2f4d2e`), from its built `dist/` folder. Comments are stripped;
the rules and values are unchanged.

- `tokens.css`: colour, type and shape tokens (light, dark, and `auto`, which follows the reader's setting)
- `fonts.css` and `fonts/`: the self-hosted faces (Fraunces, Source Serif 4, IBM Plex Sans Condensed,
  IBM Plex Mono) with their SIL Open Font Licences

No word lists or project token files are copied. `scripts/build_standalone_html_editions.py` copies
this folder next to every studio's standalone HTML editions (`<studio>/house/`), so those pages make
no outside font or style request. To update, copy the same files from a newer pinned kit build.
