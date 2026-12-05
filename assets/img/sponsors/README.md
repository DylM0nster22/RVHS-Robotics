# Sponsor logos

Drop a sponsor's logo here, then point to it from `assets/data/donors.json`:

```json
{
  "sponsors": {
    "Acme Machine": {
      "logo": "assets/img/sponsors/acme-machine.png"
    }
  }
}
```

- Name the file after the sponsor, lowercase and hyphenated (for example `intech-machine.webp`).
- PNG, WebP, SVG, and JPG all work. Team partners show a wide logo on a plaque; cash donors show a small logo beside their name.
- Transparent or white backgrounds work on the default white plaque. Add `"theme": "dark"` in `assets/data/donors.json` to place a dark-background logo on a black plaque instead.
- Keep files small (under 100 KB). A logo replaces the donor's initials on the wall.
- Ask the sponsor for permission before publishing a logo, and check with the school before adding business marks.

Donors without a logo show their initials instead, so no file is required for a gift to appear.
