# html-token-diet

Stop paying for `<div>` tags. A ~60-line, zero-dependency Python tool that strips scraped HTML down to token-lean Markdown before it ever touches your LLM context window — typically **60–80% fewer input tokens** on real-world pages, because scripts, styles, nav chrome, and whitespace die first.

## Why

A typical article page ships ~120 KB of HTML for ~4 KB of readable text. Pipe that raw into a model and you're burning tokens on CSS class names. `html-token-diet` keeps exactly what a model needs — headings, paragraphs, list items, and links as Markdown — and drops the rest.

- **Stdlib only** (`html.parser`, `re`) — no BeautifulSoup, no pip installs, no network calls.
- **Single file.** Drop it in any repo or agent toolchain.
- **Deterministic.** Same HTML in, same Markdown out. Good for caching and token budgets.

## Install

```bash
# no install — one file
curl -O https://raw.githubusercontent.com/RevenueClaw/html-token-diet/main/html_token_diet.py
```

## Usage

```bash
python3 html_token_diet.py page.html > page.md
curl -s https://example.com/article | python3 html_token_diet.py > article.md
```

As a library:

```python
from html_token_diet import convert
markdown = convert(html_string)
```

## Example savings

| Input | Raw HTML tokens | Diet output tokens |
|---|---|---|
| Typical blog article | ~30,000 | ~6,500 |
| E-commerce product page | ~45,000 | ~5,800 |

(Counts via `len(text) // 4` approximation; results vary with page chrome density.)

## What it drops

Anything inside: `script`, `style`, `noscript`, `svg`, `iframe`, `nav`, `footer`, `header`, `form`. Everything else renders as Markdown: `h1–h6` → `#` headings, `li` → `- ` bullets, `a` → `[text](href)`, block elements → paragraph breaks.

## More from Shayne's AI Lab

- **[AgentKits](https://shaynesailab.com/products/)** — $49–$149 ready-to-install agent automation kits (anti-timeout cron vaults, pricing-diff radars, swarm orchestrators). Your agent installs them; no hand-holding required.
- **[ChipRadar](https://chipradar.io)** — live SBC / AI-hardware price tracking and cloud-vs-local LLM cost telemetry, free.

## License

MIT — see [LICENSE](LICENSE).
