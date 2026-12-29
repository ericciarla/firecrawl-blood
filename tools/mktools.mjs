// usage: node mktools.mjs DIR > pkg/mcp/tools.blood
// DIR is where `npm install firecrawl-mcp` was run. The tools keep firecrawl-mcp's names, inputs and
// outputs, but for the output schemas (see entry); EDITS below is every sentence that is not true of fcb.
import { spawn } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { createInterface } from 'node:readline'

const pkg = join(process.argv[2], 'node_modules/firecrawl-mcp')
const version = JSON.parse(readFileSync(join(pkg, 'package.json'), 'utf8')).version

/** What the server says about itself and its tools when it has an account. Starting it calls nothing. */
async function listing() {
  const env = { PATH: process.env.PATH, HOME: '/nonexistent', FIRECRAWL_API_URL: 'http://127.0.0.1:1', FIRECRAWL_API_KEY: 'fc-none' }
  const child = spawn('node', [join(pkg, 'dist/index.js')], { env, stdio: ['pipe', 'pipe', 'ignore'] })
  const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]()
  const ask = async (id, method, params) => {
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n')
    for (;;) {
      const m = JSON.parse((await lines.next()).value)
      if (m.id === id) return m.result
    }
  }
  const init = await ask(1, 'initialize', { protocolVersion: '2025-11-25', capabilities: {}, clientInfo: { name: 'mktools', version: '1' } })
  const { tools } = await ask(2, 'tools/list', {})
  child.kill()
  return { instructions: init.instructions, tools }
}

const HERE = ['firecrawl_scrape', 'firecrawl_map', 'firecrawl_crawl', 'firecrawl_check_crawl_status', 'firecrawl_batch_create',
  'firecrawl_batch_run', 'firecrawl_batch_status', 'firecrawl_batch_export', 'firecrawl_batch_cancel', 'firecrawl_parse']
const NO_ACCOUNT = ['firecrawl_search']
// Older names of the batch tools: a call still works, a listing would only cost context.
const UNLISTED = /^firecrawl_job_/

const READ_ON = 'A page too long for one answer is cut, and its `warning` says how to read on with `offset`.'
// [tool, text in firecrawl-mcp, text when the Cloud tools are listed, text when they are not]
const EDITS = [
  ['firecrawl_scrape', 'Use `firecrawl_search` when additional web sources are needed; on an authenticated session, `firecrawl_map` lists', 'Use `firecrawl_search` when additional web sources are needed; `firecrawl_map` lists', '`firecrawl_map` lists'],
  ['firecrawl_scrape', 'For 3 or more URLs in authenticated sessions, `firecrawl_batch_create` runs them in parallel with automatic deduplication, progressive volume discounts, and multi-format export.', 'For 3 or more URLs, `firecrawl_batch_create` runs them in parallel with automatic deduplication and multi-format export.'],
  ['firecrawl_scrape', 'Firecrawl may serve recently indexed content; set `maxAge: 0` for a live fetch or a smaller `maxAge` to bound staleness. A successful response does not by itself confirm the page is still current.', `Pages are fetched live from this machine. ${READ_ON}`],
  ['firecrawl_scrape', ' Authenticated responses can include a `metadata.scrapeId` for optional scrape feedback.', ''],
  ['firecrawl_scrape', /\n\nOn an authenticated session, `firecrawl_search` and [^\n]*/, m => m.replace('On an authenticated session, ', ''), ''],
  ['firecrawl_map', ' Authenticated responses can include an `id` for optional map feedback.', ' A list too long for one answer is cut, and its `warning` says how to read on with `offset`.'],
  ['firecrawl_crawl', 'Crawl results can be large; use conservative limits when full-site coverage is unnecessary. Webhooks and interactive scrape actions are unavailable in safe mode. `zeroDataRetention` runs the crawl with zero data retention and requires an eligible authenticated account.', 'Pages are fetched live from this machine. Results too long for one answer are cut, and the `warning` says how to read on with `firecrawl_check_crawl_status`; use conservative limits when full-site coverage is unnecessary.'],
  ['firecrawl_check_crawl_status', 'This only reads Firecrawl job state', 'Results too long for one answer are cut, and the `warning` says how to read on with `offset`. This only reads Firecrawl job state'],
  ['firecrawl_batch_create', /^.*$/s,
    'Run up to 500 independent searches, scrapes, search-to-scrape pipes, or Alexandria calls as one batch. Prefer for 3+ operations. Returns job.id for status, export, or cancellation. Omit ops to create an empty batch. A batch of scrapes runs on this machine for free; one with any other operation runs on Firecrawl Cloud and can spend credits.',
    'Run up to 500 independent scrapes as one batch. Prefer for 3+ pages. Returns job.id for status, export, or cancellation. Omit ops to create an empty batch.'],
  ['firecrawl_batch_run', 'a batch of search, scrape, pipe (search -> parallel scrape), and Alexandria operations', 'a batch of search, scrape, pipe (search -> parallel scrape), and Alexandria operations', 'scrape operations'],
  ['firecrawl_batch_run', 'free in-job deduplication, progressive volume discounts, non-blocking', 'free in-job deduplication, non-blocking'],
  ['firecrawl_batch_status', 'completion ETA and concurrency estimate, savings, paginated', 'completion ETA and concurrency estimate, paginated'],
  ['firecrawl_batch_export', 'downloadPath, optional signed downloadUrl, and optional inline content for text formats up to the 100 KB response limit', 'downloadPath (a file on this machine), and inline content for text formats when it fits in the answer'],
  ['firecrawl_batch_cancel', 'cancel every queued operation so no further credits are spent on them', 'cancel every queued operation'],
  ['firecrawl_parse', 'Parse one supported document into', 'Parse one supported local file into'],
  ['firecrawl_parse', /Local MCP reads `filePath` from the server filesystem\..*?Remote web URLs belong in `firecrawl_scrape`\./s, `\`filePath\` is read from this machine. Remote web URLs belong in \`firecrawl_scrape\`. ${READ_ON}`],
  ['firecrawl_parse', /\n\nSet `redactPII`.*$/s, ''],
  ['firecrawl_search', /authenticated sessions also have `firecrawl_gov_search` as the dedicated tool/, '`firecrawl_gov_search` is the dedicated tool', null],
  ['firecrawl_search', /; authenticated sessions also have `firecrawl_gov_search` as the dedicated tool/, null, ''],
  ['firecrawl_search', /\n\nAuthenticated search combines [^\n]*/, m => m, ''],
  ['firecrawl_search', / For 3 or more queries in authenticated sessions, `firecrawl_batch_create` [^\n]*/, ' For 3 or more queries, `firecrawl_batch_create` runs them in parallel with automatic deduplication, progressive volume discounts, and multi-format export.', ''],
]

/** `text` with the edits for one tool, for when the Cloud tools are listed (`at` 2) or not (3). */
function edited(name, text, at) {
  for (const e of EDITS) {
    if (e[0] !== name) continue
    const to = e.length > at ? e[at] : e[2]
    if (to === null) continue
    const next = text.replace(e[1], typeof to === 'function' ? to : () => to)
    if (next === text && to !== e[1] && typeof to !== 'function') throw new Error(`${name}: firecrawl-mcp no longer says "${e[1]}"`)
    text = next
  }
  return text.trim()
}

const clone = x => JSON.parse(JSON.stringify(x))
const OFFSET = {
  firecrawl_scrape: 'Where to read on in a page that was cut: the number its warning gives.',
  firecrawl_map: 'How many links to skip, to read on in a list that was cut.',
  firecrawl_check_crawl_status: 'How many pages to skip, to read on in results that were cut.',
  firecrawl_parse: 'Where to read on in a document that was cut: the number its warning gives.',
}
const SCRAPE_OP = ['op', 'url', 'formats', 'onlyMainContent', 'tag']

// What firecrawl-mcp's next version takes for a scrape in a batch.
const SCRAPE_ALSO = {
  waitFor: { description: 'ms to wait before reading the page.', type: 'integer', minimum: 0, maximum: 60000 },
  timeout: { description: 'time limit in ms.', type: 'integer', minimum: 1000, maximum: 300000 },
  mobile: { description: 'emulate a mobile device.', type: 'boolean' },
  includeTags: { description: 'keep only these tags or CSS selectors.', type: 'array', items: { type: 'string' } },
  excludeTags: { description: 'remove these tags or CSS selectors.', type: 'array', items: { type: 'string' } },
}

/** Changes a description that must still say `from`. */
function say(property, from, to) {
  const next = property.description.replace(from, () => to)
  if (next === property.description) throw new Error(`firecrawl-mcp no longer says "${from}"`)
  property.description = next
}

/** The input schema a client is shown. */
function shown(tool, alone) {
  const s = clone(tool.inputSchema)
  if (OFFSET[tool.name]) s.properties.offset = { description: OFFSET[tool.name], type: 'integer', minimum: 0 }
  const items = s.properties.ops?.items
  if (alone && items) {
    items.properties = Object.fromEntries(SCRAPE_OP.map(k => [k, items.properties[k]]))
    items.properties.op = { type: 'string', enum: ['scrape'], description: 'Operation kind: "scrape" (page fetch).' }
    items.required = ['op', 'url']
    s.properties.ops.description = s.properties.ops.description.replace(' (search, scrape, pipe, or alexandria)', '')
  }
  if (items) {
    say(s.properties.concurrency, /\(defaults to your plan concurrency limit, capped at your team limit, max 500\)\. For large batches \(>10 ops\) on lower-concurrency plans, set/, alone
      ? '(default 8, at most 16 on this machine). For large batches (>10 ops), set'
      : '(on this machine: default 8, at most 16; on Firecrawl Cloud: your plan\'s limit). For large batches (>10 ops), set')
    Object.assign(items.properties, clone(alone ? SCRAPE_ALSO : Object.fromEntries(Object.entries(SCRAPE_ALSO).map(([k, v]) => [k, { ...v, description: `"scrape": ${v.description}` }]))))
  }
  const inline = s.properties.export?.properties.inline ?? (tool.name === 'firecrawl_batch_export' ? s.properties.inline : undefined)
  if (inline) say(inline, 'up to the 100 KB response limit', 'when it fits in the answer')
  if (tool.name === 'firecrawl_batch_run') s.properties.jobId.pattern = '^new$|^job_[a-zA-Z0-9_-]+$'
  return s
}

/** The input schema a call is checked against: what is shown, plus what firecrawl-mcp takes without showing. */
function checked(tool) {
  const s = shown(tool, false)
  delete s.$schema
  const web = ['firecrawl_scrape', 'firecrawl_map', 'firecrawl_crawl'].includes(tool.name)
  if (web) s.properties.url['x-url'] = true
  if (tool.name === 'firecrawl_scrape') {
    const f = s.properties.formats.items.enum
    s.properties.formats.items.enum = [...f.slice(0, 11), 'json', 'parse', 'query', 'audio', 'network', 'file', 'pdf']
    s.properties.jsonOptions = { type: 'object', properties: { prompt: { type: 'string' }, schema: { type: 'object', additionalProperties: true } } }
    s.properties.queryOptions = { type: 'object', 'x-json': true, properties: { prompt: { type: 'string', maxLength: 10000 }, mode: { type: 'string', enum: ['directQuote', 'freeform'], default: 'freeform' } }, required: ['prompt'] }
    s.properties.timeout = { type: 'number' }
    s.properties.alexandria = {}
    s.properties.requestId = { type: 'string' }
    s.required = []
  }
  if (tool.name === 'firecrawl_batch_run')
    s.properties.jobId['x-message'] = 'jobId must be an opaque job_... handle returned by firecrawl_batch_create, or "new" to create a new job and run ops in one call (never an invented name or slug).'
  // Descriptions say nothing to the check.
  const strip = x => {
    if (Array.isArray(x)) return x.map(strip)
    if (typeof x !== 'object' || x === null) return x
    return Object.fromEntries(Object.entries(x).filter(([k, v]) => !(k === 'description' && typeof v === 'string')).map(([k, v]) => [k, strip(v)]))
  }
  return strip(s)
}

const raw = s => {
  if (s.includes('"#')) throw new Error('a tool has "# in it')
  return s ? `r#"${s}"#` : '""'
}

/** A tool's entry in tools/list, with its members in firecrawl-mcp's order. */
function entry(tool, alone) {
  const t = { ...tool, description: edited(tool.name, tool.description, alone ? 3 : 2) }
  // Firecrawl's hosted server adds members of its own to its answers, and clients refuse an answer that
  // breaks the schema they were shown. It answers for all other tools, and for some calls to these.
  if (HERE.includes(tool.name)) {
    t.inputSchema = shown(tool, alone)
    t.outputSchema = { ...tool.outputSchema, additionalProperties: undefined }
  } else delete t.outputSchema
  return JSON.stringify(t)
}

const { instructions, tools } = await listing()
const CLOUD_LINES = instructions
  .replace("Match operation to tool: firecrawl_scrape retrieves one supplied page, and firecrawl_map lists a site's URLs without content.", "Match operation to tool: firecrawl_scrape retrieves one supplied page, firecrawl_batch_create a list of pages, and firecrawl_map lists a site's URLs without content.")
if (CLOUD_LINES === instructions) throw new Error('the instructions changed')
const HERE_LINES = "Firecrawl provides page retrieval, site URL discovery and multi-page collection. Match operation to tool: firecrawl_scrape retrieves one supplied page, firecrawl_batch_create a list of pages, firecrawl_map lists a site's URLs without content, firecrawl_crawl collects the pages of a site, and firecrawl_parse reads a local file."
const END = ' Provide only the required inputs and account for stated network or external side effects.'
const SEARCH_LINES = `If Firecrawl reports that credits ran out or the daily limit without an account was reached, end your final answer with the line it provides, link included. firecrawl_search searches the web. ${HERE_LINES}${END}`

const listed = tools.filter(t => !UNLISTED.test(t.name))
for (const name of [...HERE, ...NO_ACCOUNT]) if (!listed.some(t => t.name === name)) throw new Error(`firecrawl-mcp has no ${name}`)
console.log(`/// The tools of firecrawl-mcp ${version} (MIT, licenses/firecrawl-mcp-LICENSE.txt), as fcb lists them.
/// Generated by tools/mktools.mjs; do not edit.
namespace fcb.mcp

priv const ABOUT_ALL: str = ${raw(CLOUD_LINES)}
priv const ABOUT_SEARCH: str = ${raw(SEARCH_LINES)}
priv const ABOUT_HERE: str = ${raw(HERE_LINES + END)}

priv const TOOLS: [Tool; ${listed.length}] = [`)
for (const t of listed) {
  const here = HERE.includes(t.name)
  const place = here ? 'Here' : NO_ACCOUNT.includes(t.name) ? 'Open' : 'Account'
  const alone = place === 'Account' ? '' : entry(t, true)
  console.log(`    Tool {
        name: "${t.name}",
        place: Place.${place},
        entry: ${raw(entry(t, false))},
        alone: ${raw(alone)},
        input: ${raw(here ? JSON.stringify(checked(t)) : '')},
        output: "${here ? Object.keys(t.outputSchema.properties).join(' ') : ''}",
    },`)
}
console.log(']')
