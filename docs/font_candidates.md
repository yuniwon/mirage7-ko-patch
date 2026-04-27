# Korean Font Candidates

Updated: 2026-04-27

## Recommendation

Use an OFL-licensed Korean font and build a TextMeshPro SDF font asset or fallback for Hangul.

The installed game currently ships LiberationSans TMP assets with no Hangul coverage. Text translation alone is not enough; Korean will likely render as tofu/missing glyphs until font assets are patched.

## Primary Candidate: Noto Sans CJK KR

- Use for: default UI, subtitles, item text, diary body, broad fallback.
- Why: large Hangul/Hanja/punctuation coverage, conservative shape, reliable for Unity TMP fallback.
- License: SIL Open Font License according to Noto documentation.
- Source: https://notofonts.github.io/noto-docs/website/use/

Implementation note: prefer static OTF/TTF files over variable fonts for Unity/TMP compatibility unless the exact Unity font import path is verified.

## Secondary Candidate: Pretendard

- Use for: cleaner modern UI if the game's text panels need a sharper Korean screen look.
- Why: good Korean UI readability and compact proportions, often more polished than raw Noto Sans for interface text.
- License: SIL Open Font License 1.1 in the upstream repository.
- Source: https://github.com/orioncactus/pretendard/blob/main/LICENSE

Implementation note: if the font is subset or modified, do not keep the reserved font name unless the license permits the exact distribution form. For a launcher/distribution package, include the license text.

## Optional Lore Candidate: Noto Serif CJK KR

- Use for: diary, lore pages, plaques, storybook-style documents if the game allows per-context font assignment.
- Why: better literary tone for long lore passages.
- License: Noto family documentation states Noto fonts are under OFL.
- Source: https://notofonts.github.io/noto-docs/website/use/

## Practical Choice for First Test

Start with Noto Sans CJK KR as the single fallback font.

Reasons:

- highest chance of complete glyph coverage
- least style risk across UI and narrative text
- easiest to diagnose if Korean still fails to render

After the first in-game test, compare Noto Sans CJK KR and Pretendard in:

- small objective text
- menu labels
- diary body text
- final dialogue subtitle/dialogue boxes

## Distribution Checklist

- Include font license text in the release package if font binaries are bundled.
- Do not bundle fonts from the local Windows font folder unless their license has been verified separately.
- Keep font binaries out of Git until the final font choice and packaging path are decided.
- Record the exact font file name, version, source URL, and license in release notes.
