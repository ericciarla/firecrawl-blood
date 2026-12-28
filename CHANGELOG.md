# Changelog

## 0.3.3

**Fixed**

- A page that names a charset with a character outside ASCII, as in `<meta charset=é>`, no longer ends the program. One such page stopped a whole crawl, or `fcb serve` with everything it was doing.

## 0.3.2

**Fixed**

- Every named entity is decoded, so `&eacute;` comes out as é. fcb knew 28 of HTML 4's 252.
- A page that leaves out its `</head>`, as HTML allows, is read instead of coming out empty.
- `crawl` no longer stops for seconds at a time when a DNS reply goes missing. It looked the site's address up for every page; now it asks once a minute at most.

**Changed**

- Built with Blood 0.0.25.

## 0.3.1

Every issue reported against 0.3.0 is fixed. Thank you to everyone who sent one, and to the people who sent code.

**Fixed**

- Sites that answer 404 to anyone who accepts Markdown, such as react.dev, now work with `scrape`, `crawl` and `map`. ([#1](https://github.com/kllymx/firecrawl-blood/issues/1), reported by [@Farisarditiyanto](https://github.com/Farisarditiyanto))
- `map` uses the Public Suffix List to tell sites apart, so mapping one github.io site no longer lists another's pages. ([#2](https://github.com/kllymx/firecrawl-blood/issues/2), reported by [@Farisarditiyanto](https://github.com/Farisarditiyanto))
- Pages in Shift_JIS, GBK, windows-1251 and other older charsets come out as text instead of garbage. ([#3](https://github.com/kllymx/firecrawl-blood/issues/3), reported by [@Farisarditiyanto](https://github.com/Farisarditiyanto))
- `crawl` obeys robots.txt rules with wildcards, `$` and query strings, and checks the start page too. ([#5](https://github.com/kllymx/firecrawl-blood/issues/5), reported by [@arditiyanto-rgb](https://github.com/arditiyanto-rgb), fixed by [@popisec22](https://github.com/popisec22) in [#7](https://github.com/kllymx/firecrawl-blood/pull/7))
- `javascript:` and similar links no longer reach the Markdown, however they are spelled, and a crafted address can't end its link early and start another. ([#6](https://github.com/kllymx/firecrawl-blood/issues/6), reported by [@arditiyanto-rgb](https://github.com/arditiyanto-rgb))
- Some sites that 0.3.0 could not read now work, such as apple.com and bing.com. It sent its User-Agent header twice, which some servers refuse, and it rejected some valid replies. Blood 0.0.24 fixes both. A few sites behind Cloudflare, such as medium.com and apnews.com, now refuse fcb when it runs from a server.
- A URL that only your machine or network knows is no longer sent to Firecrawl Cloud when it fails locally. A company host name that doesn't resolve at that moment still is.
- Endless redirects stop after 10. A damaged gzip body is an error instead of garbage. Huge `--limit` values no longer crash, and control characters stay out of crawl listings and file headers. ([#7](https://github.com/kllymx/firecrawl-blood/pull/7) by [@popisec22](https://github.com/popisec22))

**Changed**

- Built with Blood 0.0.24, which adds IPv6. fcb now builds and runs on Windows, x64 and ARM64. ([#4](https://github.com/kllymx/firecrawl-blood/issues/4), worked out by [@WissiW](https://github.com/WissiW) and [@arditiyanto-rgb](https://github.com/arditiyanto-rgb))
- `serve` refuses requests that come from a web page. `--allowed-host NAME` lets one more host name in, for Docker or a proxy.
- `mailto:` links keep their address, as in Firecrawl Local. Links that open apps become plain text.
- A sitemap on another site is read only over https and never from a private address.
- A page that answers with a 4xx is asked for twice, so a crawl of a site with dead links takes a little longer.
- A flag value that isn't a number is an error.
- `blood lint` is clean ([#13](https://github.com/kllymx/firecrawl-blood/pull/13) by [@seniordevbot](https://github.com/seniordevbot)), and CI tests Linux, macOS and Windows.

## 0.3.0

First release: `scrape`, `crawl`, `map` and `serve`.
