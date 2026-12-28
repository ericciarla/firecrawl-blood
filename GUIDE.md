# fcb guide

[Overview and downloads](README.md) · [Commands](#use) · [AI agents](#ai-agents) · [Cloud fallback](#firecrawl-cloud-fallback) · [Safety](#safety) · [Limits](#limits) · [Source build](#build-from-source)

## Use

Start with public URLs. The examples disable cloud retries for this terminal session.

```sh
export FIRECRAWL_CLOUD=off
./fcb scrape https://example.com                 # Firecrawl JSON: {"success":true,"data":{"markdown":...,"metadata":{...}}}
./fcb scrape https://example.com --markdown      # just the markdown
./fcb scrape https://example.com https://example.org   # several pages: a JSON array of envelopes
./fcb scrape https://example.com --full-page     # keep nav, header, footer and asides

./fcb crawl https://docs.firecrawl.dev/ --limit 100 --out docs   # one markdown file per page, an index on stdout
./fcb crawl https://example.com --max-depth 2 --entire-domain --concurrency 32
./fcb map https://docs.firecrawl.dev/ --search scrape --limit 50  # {"success":true,"links":[...]}

./fcb serve --port 3002                          # POST /v2/scrape (and /v1/scrape) on 127.0.0.1
```

Flags follow Local's: `--limit` (crawl 100, map 5000), `--max-depth`, `--entire-domain`, `--concurrency` (8, max 64), `--out`, `--ignore-robots`, `--timeout MS`, `--public-only`.

`crawl` runs `--concurrency` workers. Each one fetches a page, converts it and queues its links, and pages come back in queue order. `--out` writes `0001-docs.firecrawl.dev_page.md` files with `url` and `title` front matter, the same names Local uses. Without `--out` it prints one JSON document with every page.

`map` lists subdomains too. The [Public Suffix List](https://publicsuffix.org/) decides where a site ends, as in Local: `docs.example.co.uk` belongs to `example.co.uk`, but `someone.github.io` and `another.github.io` are separate sites.

`serve` runs up to 32 scrapes at once and answers the Firecrawl SDKs. With the Python SDK:

```python
from firecrawl import Firecrawl
fc = Firecrawl(api_key="fc-local", api_url="http://127.0.0.1:3002")
print(fc.scrape("https://example.com/").markdown[:200])
```

## AI agents

`fcb init` gives Firecrawl's tools to the AI tools on your machine: Claude Code, Claude Desktop, Cursor, Windsurf, Gemini CLI and Codex. No Node.js, no port.

```sh
fcb init --dry-run          # says what would change
fcb init                    # adds the server to every tool it finds
fcb init --agent codex      # only this one
fcb init --public-only      # the tools can't read this machine or its network
```

Each tool's settings file gets an entry `firecrawl` that runs `fcb mcp`. Everything else in the file stays as it was, comments included, and the old file is kept beside it as `.firecrawl-bak`. Your API key is never written: Gemini CLI and Codex are told the variable's name, and Claude Code passes it on by itself. Claude Desktop, Cursor and Windsurf may not see your shell's variables. `fcb init` says so when one is set.

`fcb mcp` is the server itself, on stdin and stdout, with the names, inputs and answers of [firecrawl-mcp](https://github.com/firecrawl/firecrawl-mcp-server) 3.47.0.

| Tools | Where they run |
|---|---|
| `firecrawl_scrape`, `firecrawl_map`, `firecrawl_crawl`, `firecrawl_check_crawl_status`, `firecrawl_parse`, `firecrawl_batch_*` with `scrape` | On this machine |
| `firecrawl_search` | Firecrawl Cloud |
| The rest, such as `firecrawl_interact` and `firecrawl_monitor_*` | Firecrawl Cloud, listed when `FIRECRAWL_API_KEY` is set |

With `FIRECRAWL_CLOUD=off` only the first row is listed. A call that names a private address is never sent to the Cloud.

An answer has at most 40,000 characters, because agents cut longer ones or put them in a file. A longer page, crawl or map comes in parts: the answer says what is missing and which call reads on. `--max-chars N` changes the limit, and 0 removes it. Crawls and batches end with the session. Batch exports (JSON, JSONL, CSV, TSV, Markdown, XLSX, ZIP) are files in your temporary folder.

## Firecrawl Cloud fallback

By default, `scrape` and `serve` can retry a page through Firecrawl Cloud after a connection failure, a bot check, or a response that fcb can't parse locally, such as a PDF. Cloud results carry `"source": "firecrawl-cloud"`. `crawl` and `map` don't use that fallback.

| Variable | Effect |
|---|---|
| `FIRECRAWL_CLOUD=off` | Never call the cloud. Unset means on, as in Local. |
| `FIRECRAWL_API_KEY` | A cloud retry can use your account's credits. Without a key, the request is subject to keyless access limits. |
| `FIRECRAWL_API_URL` | Cloud endpoint (default `https://api.firecrawl.dev`). Use only an HTTPS endpoint you trust. |

The cloud request includes the full URL (including query parameters), Markdown format, `onlyMainContent`, the fcb origin and version, and your API key as a bearer token if set. Don't use signed links, credentials or private data. Set `FIRECRAWL_CLOUD=off` before starting the CLI or server to keep requests local to your machine and the target site.

fcb doesn't send these to the cloud: a private, loopback or link-local address, a name that resolves to one, a name without a dot, or an ending such as `.local`, `.internal` or `.lan`. You get the local result or error instead. Any other company host name can still be sent when the page fails locally, such as one that doesn't resolve because your VPN is off, or one with a public address. Set `FIRECRAWL_CLOUD=off` if that matters.

## Safety

- Cloud metadata and link-local addresses (169.254.0.0/16, 100.100.100.200, fe80::/10, and their IPv4-mapped forms) are always refused, after DNS resolution.
- `serve` listens on 127.0.0.1 only and has no client authentication. Don't expose it to the network. It refuses localhost and private network targets unless you pass `--allow-private`, and requests that come from a web page: an `Origin` or `Host` that is not this machine gets a 403. `--allowed-host NAME` (repeatable) accepts one more name, for a container that calls `host.docker.internal` or a reverse proxy that passes its own `Host`.
- On the command line, `scrape`, `crawl`, `map` and `mcp` can reach your LAN, as Local's do. `--public-only` turns that off.
- **Markdown from a page is still untrusted.** The links fcb writes lead only to `http`, `https`, `mailto` and `tel` addresses, its images only to `http` and `https`, and neither an address nor brackets in a link's text can end the link early. The rest is the page's own words, as in Local: text that is itself Markdown or HTML comes through as written, and so do pages served as plain text or Markdown. Sanitize it before you render it.
- A sitemap on another site, such as a CDN, is read only over https and never from a private address, whoever names it: robots.txt, a redirect or a sitemap index. The pages it lists are crawled only if they are on the site you asked for.
- **Certificates on macOS** are checked against Mozilla's CA list, compiled in as of Dec 3, 2026 (`roots.blood`). This skips the system Keychain, which is slow to read. If a site's CA is not on that list, fcb tries again with the Keychain. Two things follow: a CA you marked as distrusted in the Keychain is still trusted if Mozilla lists it, and the list only changes when fcb is rebuilt. `FCB_KEYCHAIN=1` uses only the Keychain. The fallback has a unit test with a stand-in, not a test against a real Keychain-only CA.

## Limits

- **TLS 1.3 only.** TLS 1.2-only sites fail locally. Cloud fallback may help for `scrape` and `serve`.
- **Strict HTTP/1.1 parser.** Some servers' replies are rejected as malformed (`bad reply at byte N`). No HTTP/2 client.
- **No JavaScript rendering, PDFs or Office files locally.** A JavaScript-heavy page may return incomplete Markdown without triggering a retry.
- **Charsets come from what the page declares:** a byte-order mark, the `Content-Type` header, or a `<meta>` tag near the top, as in browsers. A page that declares nothing is read as UTF-8, with no guessing. `fcb file` reads UTF-8 only.
- **The HTML-to-markdown converter is a streaming tag scanner, not a WHATWG tree builder.** That is a large part of why it is fast. It keeps a little more boilerplate than Local on some sites, leaves a named entity without its semicolon (`&eacute` for `&eacute;`) as written, and slows down on absurd nesting (20,000 nested lists took 0.9 s).
- **Pre-alpha everything.** Blood changes weekly, has no package registry, and its TLS has had no audit.

## Build from source

You need Clang 16 or newer (Xcode's command line tools on macOS). From the repository root, download and review the [Blood installer](https://github.com/anomalyco/blood/blob/427981f4d5a53da52eaa1f70b75170bd23c2de46/tools/install/install.sh) before running it.

```sh
curl -fsSLO https://raw.githubusercontent.com/anomalyco/blood/427981f4d5a53da52eaa1f70b75170bd23c2de46/tools/install/install.sh
```

```sh
sh install.sh --version 0.0.25          # about 240 MB in ~/.blood
export PATH="$HOME/.blood/bin:$PATH"

blood pkg fetch     # the http and html packages, pinned to v0.0.25 in package.lock
blood test          # ok ... passed=50 failed=0
blood build         # writes ./fcb (optimized; about 6 s on an M5 Max, 22 s on a 4-core VM)
```

On a pre-Haswell x86-64 CPU, build with `BLOOD_CPU=generic blood build`.

### Windows

Blood calls its own Windows support experimental. Install it with [its Windows notes](https://github.com/anomalyco/blood/blob/427981f4d5a53da52eaa1f70b75170bd23c2de46/docs/windows-bootstrap.md#install-it), which also list the LLVM and Visual Studio parts it needs. Then, from the repository root:

```powershell
blood pkg fetch
blood test
blood build -o fcb.exe
blood build --target aarch64-pc-windows-msvc -o fcb-arm64.exe   # for ARM64, from the x64 compiler
```

[CI](.github/workflows/test.yml) builds fcb on Windows x64 and ARM64, then scrapes a page over HTTPS and runs the crawl and serve tests with the result. [@WissiW](https://github.com/WissiW) and [@arditiyanto-rgb](https://github.com/arditiyanto-rgb) got it working on their own machines first ([#4](https://github.com/kllymx/firecrawl-blood/issues/4)).

## Layout

| File | What it does |
|---|---|
| `main.blood` | CLI, JSON envelopes, `crawl --out` files |
| `fetch.blood` | Request headers, redirects, gzip, certificate roots, the metadata-address guard |
| `charset.blood` | Text from bytes in any charset a page declares |
| `scrape.blood` | One page: fetch, block detection, Cloud fallback |
| `cloud.blood` | Firecrawl Cloud fallback |
| `html.blood` | HTML to markdown, main-content rules, metadata |
| `crawl.blood` | robots.txt, sitemaps, `map`, the crawl worker pool |
| `serve.blood` | `/v2/scrape` server |
| `mcp_host.blood` | `fcb mcp` and `fcb init`: what the MCP package needs from the program |
| `pkg/mcp` | The MCP server and `init`. `tools.blood` is generated by `tools/mktools.mjs` from firecrawl-mcp |
| `tests/*_hostile.py` | sites, addresses and callers that misbehave, on loopback: `python3 tests/crawl_hostile.py ./fcb` |
| `roots.blood` | Mozilla's CA certificates, generated by `tools/mkroots.py` |
| `suffixes.blood` | the Public Suffix List and its lookup, generated by `tools/mksuffixes.py` |
| `charset_tables.blood` | The WHATWG charset tables, generated by `tools/mkcharsets.py` |
| `*_tests.blood` | unit tests |
