# Design recipes

What made the second version of haiyang8625coder.github.io feel alive, and the CSS that does it. All of it is in `../assets/example-src.html`.

## The hero (from the avatar)

| Piece | How | Watch out |
|---|---|---|
| Sky | `linear-gradient(180deg, 5 stops)` from night blue to the horizon colour of the avatar | Keep the hero one look in both themes; set its colours explicitly |
| Stars | a `<canvas>` with ~width/9 dots, alpha twinkling with `sin()`; stop the loop under `prefers-reduced-motion` | Scale by `devicePixelRatio` (max 2) |
| Sun | a blurred radial-gradient circle with a 9 s `rise` keyframe | |
| Skyline | inline SVG of plain rects, a few landmarks hinted (towers, a wheel), tiny lit windows | Original shapes only, `preserveAspectRatio="xMidYMax slice"` |
| Water | a band with repeating 1 px lines, masked to an ellipse under the sun, slowly moving | |
| Typing roles | delete then type a word every 3.2 s; words in both languages | Start from a visible word (the page must be complete at rest) |
| Terminal | real result lines in a `<pre>`; JS hides and replays them line by line once | The full text is in the HTML, so screenshots and no-JS still show it. Label invented commands as summaries |
| Avatar | round, border in the accent colour, gentle float, overlapping the terminal corner | |

## Below the hero

- **Stats strip** pulled up over the hero edge (`margin-top:-64px`), 4 cards, gradient numbers.
- **Bento about**: one wide text card, one gradient "Now" card with a pulsing dot, one "how I work" 3-step card (a real sequence, so numbering is honest), one card with two marquees of tech words (pause on hover, duplicated list for a seamless loop, `aria-hidden` on the copy).
- **Charts from real results**: two thin bars per row (before in rose, after in green), widths = count / total.
- **Project cards**: a coloured stage, a fake browser window (dots + URL pill) holding the screenshot, `translateY(-18%)` on hover over 2.4 s so the page "scrolls". Apps get two phone frames that move apart on hover.
- **Video rail**: `grid-auto-flow: column`, `scroll-snap-type: x mandatory`, arrow buttons that `scrollBy` 80 % of the width.
- **Timeline**: three stages with coloured nodes; on phones it becomes a vertical line with nodes on the left.
- **Contact band** repeats the sunset; footer in the night colour.

## Rules that kept it clean

- Colour tokens on `:root`, dark values under `prefers-color-scheme` and `[data-theme="dark"]`, `body` has an explicit background.
- Fonts: a characterful display face (Bricolage Grotesque), a plain body face (IBM Plex Sans), a mono face for labels and data, and Noto Sans SC as the Chinese fallback in every stack.
- Side gutter `max(20px, env(safe-area-inset-left))`; every grid stacks under ~820 px; the rail is the only thing that scrolls sideways.
- All motion off under `prefers-reduced-motion`.
- In an Artifact, external images are blocked: inline them (`build.py artifact`). On GitHub Pages use files (`build.py pages`).
- YouTube embeds don't work in Artifacts: link out with thumbnails.
