# nimblebrain-catalog

Builds `catalog.nimblebrain.ai`: NimbleBrain's catalog of the connectors it offers,
served in the official MCP Registry API (`/v0.1/servers`). It is a subregistry: it
mirrors the servers named in `members.yaml` from the official registry
(`registry.modelcontextprotocol.io`), publishes the ones authored in `servers/`, and
serves both through the same API. Each server is also packaged as a plugin (Agent
Plugins 1.0), with the skill for using it, listed in an install index for each kind
of reader and in `.well-known/ai-catalog.json`. ADR-0068 in the runtime repo (`adr/`)
sets what the catalog is for.

## How data flows

```
product repo server.json ──(product CI: mcp-publisher)──► official registry
official registry + servers/*.yaml ──(catalog build)──► /v0.1/servers, the catalog page
servers + plugins.yaml + plugins/*/skills ──(catalog build)──► plugins/<name>[/<sha256>].zip, marketplace.json, nimblebrain/marketplace[/<sha256>].json, nimblebrain/connectors.yaml, .well-known/ai-catalog.json
nimblebrain/marketplace/<sha256>.json ──(runtime pin)──► each plugin's zip by sha256 ──► its servers (ai.nimblebrain/servers/), skills, starters
dist/ ──(catalog publish)──► S3 ──► CloudFront ──► catalog.nimblebrain.ai
```

- **A server's identity, versions, and status belong to the official registry.** Each
  product publishes its own `server.json` there from its own release CI. This repo
  never publishes upstream and holds no upstream credentials. To change what a server
  says, change its `server.json` in the product repo and release.
- **A mirrored server is copied unchanged.** Adding one is one entry in `members.yaml`;
  its records, upstream `_meta` included, are served as upstream serves them.
- **An authored server is a `ServerDetail` in `servers/*.yaml`.** It is for a connector
  whose vendor has not published a server under the name NimbleBrain installs it by, or
  for an upstream server whose NimbleBrain auth a mirrored record cannot carry
  (Bassethound). It keeps the upstream name and is pinned: it changes only when its
  entry here is edited, not when the product releases.
  NimbleBrain's fields sit in the server's own `_meta`, under `ai.nimblebrain/connector`
  (auth, category, search tags, OAuth setup, brokering) and `ai.nimblebrain/host`
  (placements), which is where the runtime reads them. The file shape
  (`{servers: [...]}`) is the one the runtime's catalog directory reads. Only remote
  servers are accepted.
- **Every authored server names one category, as display text.** It sits under
  `ai.nimblebrain/connector.category` (`"Sales & support"`) and names the job the
  connector does in a buyer's words, so a category filter shows each connector once.
  The value is what a reader shows, so no reader depends on this repo: a host shows a
  category when an entry has one and nothing when it does not. `categories.yaml` keeps
  the catalog's own entries to one consistent set, and the build fails on a missing
  category or one it does not list. The build also writes `category` and `tags` into
  each `marketplace.json` entry, the fields Claude Code's marketplace defines for them.
  `tags` are search keywords only, the words a person might type that the title and
  description do not already contain (`crm`, `wiki`, `invoices`); the vocabulary
  forbids the ones that never belong there. A new category is split out when three
  connectors share a narrower job.
- **A name appears once.** The build fails when a name is both mirrored and authored,
  or authored twice.
- **A plugin is one catalog server plus its skill.** `plugins.yaml` names each plugin
  and its server. Its skills are written by hand in `plugins/<name>/skills/<skill>/SKILL.md`
  (an Agent Skill whose `name` is its folder), and a skill bound to the connector says
  so with `metadata.nimblebrain.server: <plugin name>`.
- **A plugin's conversation starters are written by hand in
  `plugins/<name>/conversation-starters.yaml`**: up to four `{title, text}`, where
  `title` is the short action a person reads and `text` is what a host sends when they
  choose it (the shape Microsoft 365 Copilot's agent manifest uses). They are for someone
  who has the plugin and does not know what to ask, so each is something its tools can
  do, and one that would write or send asks first. The build puts them in `plugin.json`
  under `extensions["ai.nimblebrain"].conversationStarters`, which is where the runtime
  reads them. Keys in that extension are camelCase, as in MCP and Agent Plugins. Everything else restates the
  server, so the build generates it into the plugin's zip and the repo never stores it:
  `plugin.json` (with `extensions["ai.nimblebrain"].servers` naming the catalog
  server), `mcp.json`, Claude Code's `.mcp.json`, and the server's catalog entry. A
  Composio plugin has no MCP config, since its remote is a placeholder only NimbleBrain
  can replace.
- **A zip carries each server it names as `ai.nimblebrain/servers/<key>.json`**, where
  `<key>` is the server's key in `extensions["ai.nimblebrain"].servers` (the plugin's
  name). The file is the server's `ServerDetail` exactly as `/v0.1/servers` serves it,
  mirrored or authored, with its `ai.nimblebrain/connector` and `ai.nimblebrain/host`
  `_meta`. Every plugin carries it, Composio and `auth: static` ones included. A
  reverse-domain folder is how Agent Plugins lets a host add its own files, so other
  hosts ignore it. It makes the pinned NimbleBrain index a complete catalog root: one
  digest pins every connector's entry, skills and starters, so a mirrored server's
  upstream release changes its zip's digest and the index's.
- **A plugin's name is short and unique in this catalog** (`notion`, installed as
  `notion@nimblebrain`). Claude Code requires the marketplace entry's name to equal the
  manifest's and prefixes each skill with it. Its global identifier is the AI Catalog's
  `urn:air:nimblebrain.ai:<name>:plugin`.
- **The plain product name goes to the plugin most people should install** (`github`,
  "GitHub"), which is the vendor's own server when it has one. A second plugin for the
  same product adds what differs for the person using it, in the name and the title:
  `github-readonly`, "GitHub (read-only)". Never name how it connects ("direct",
  "Composio", "OAuth"): a buyer cannot act on that.
- **A replacement keeps the plugin's name and changes its server.** An install is
  recorded as `<name>@nimblebrain`, so the people who have it are offered an update that
  swaps the connection, and they sign in again. Under a new name they are left on a
  plugin marked no longer offered, with nothing pointing to its successor.
- **Each install index lists only what its reader can run** (ADR-0068). A listing
  promises the reader that the plugin installs and signs in. `marketplace.json`, for
  any host, lists a plugin when every server it names is reached by URL and signs in
  by DCR, or is mirrored with no NimbleBrain auth stated. `nimblebrain/marketplace.json`,
  for the NimbleBrain runtime, lists every plugin. A Composio connector (only
  NimbleBrain can reach it), an `auth: static` server (it needs an operator's OAuth
  app), or an `auth: provider` server (it resolves a workspace credential such as an
  API key through a NimbleBrain provider) is NimbleBrain-only, and the AI Catalog marks
  it with `extensions["ai.nimblebrain"].nimblebrainOnly`. The build derives this from
  each server's auth, so no one keeps a list.
- **A fresh install starts with the portable servers.** The build writes them as a
  runtime catalog file, `nimblebrain/connectors.yaml` (`{servers: [...]}`), which the
  runtime image takes at build as its in-image catalog. Every entry installs with
  nothing to configure, by the same `portable()` rule as `marketplace.json`.
- **The zip is the install source, and its URL is pinned content.** This repo is
  private, so no host can clone it. Each zip is served at `plugins/<name>/<sha256>.zip`,
  a key that never changes, and the indexes and the AI Catalog name it there with its
  digest, so a host that recorded a digest can fetch those bytes again after the plugin
  changes (ADR-0068: an install records a digest, never a bare URL). `plugins/<name>.zip`
  serves the current zip for the catalog page. Zips are built with fixed timestamps, so a
  plugin's digest changes only when its content does.
- **A runtime pins the catalog by the digest of its NimbleBrain index.** Each build also
  writes `nimblebrain/marketplace.json`'s bytes to `nimblebrain/marketplace/<sha256>.json`.
  The runtime reads the index at the digest it is pinned to, and through it each
  plugin's zip: the server entries it carries, and the skill bound to its server. To move a runtime forward, take
  `sha256sum` of the live `nimblebrain/marketplace.json` and set the runtime's pin to it.
  `publish` never deletes a pinned index or a zip under its digest, since a runtime
  that has not moved its pin still reads them.
- **Instances read the catalog.** Hosted instances read `servers/`, the runtime image
  ships `nimblebrain/connectors.yaml`, and the runtime fetches each connector's skill
  from the pinned NimbleBrain index. A skill reaches a connector only when its plugin's
  server is the connector's registry name and the skill names that server under
  `metadata.nimblebrain.server`, so a skill that names no server is never bound to one.
- **Namespace follows who sells the server.** A product sold on its own publishes under
  its own domain (`ai.bassethound/…`, `com.todosforagents/…`); a server that exists only
  as part of NimbleBrain publishes under `ai.nimblebrain/…`. The catalog lists both.
  Registry names are permanent, so the namespace is chosen once, when a server first
  publishes.

To list a server, or to decide whether one belongs here: `docs/publishing.md`.

## Layout

| Path | What |
|---|---|
| `members.yaml` | Servers mirrored from the official registry |
| `categories.yaml` | The connector categories the catalog's entries may use, the names held for the next splits, and the tags no entry may use |
| `servers/*.yaml` | Servers the catalog authors: `curated.yaml` (DCR, static OAuth, and `auth: provider` workspace credentials), `composio.yaml` (brokered by Composio) |
| `plugins.yaml` | The plugins: each one's name and the catalog server it installs |
| `plugins/<name>/skills/` | Each plugin's hand-written skills |
| `plugins/<name>/conversation-starters.yaml` | Each plugin's hand-written conversation starters |
| `src/nimblebrain_catalog/build.py` | Pure: members + upstream entries + authored servers → objects keyed by API path |
| `src/nimblebrain_catalog/categories.py` | Pure: the vocabulary, and the check that every authored server names one listed category and no forbidden tag |
| `src/nimblebrain_catalog/render.py` | Pure: the server list → the catalog page at `/` and the 404 body. A Composio connector's remote is a placeholder, so the page does not show it |
| `src/nimblebrain_catalog/plugins.py` | Pure: plugins + servers + skills → each plugin's zip, both install indexes, and the AI Catalog |
| `src/nimblebrain_catalog/cli.py` | `catalog build` (fetch upstream, write `dist/`) and `catalog publish` (upload to S3) |
| `.github/workflows/deploy.yml` | Builds and publishes on push to `main`, hourly, and on `repository_dispatch` |
| `.github/workflows/dcr-check.yml` | Runs the runtime's DCR probe on every `auth: dcr` entry in `servers/` with the check's own redirect URI and client metadata document, which the site serves under `nimblebrain/sign-in-check/`, weekly and on changes to `servers/`, since a vendor can start rejecting that redirect at any time |

## Hosting rules

- **Served from S3 behind CloudFront, not a static file host.** `v0.1/servers` and the
  keys under `v0.1/servers/…` are separate objects, which a file tree cannot hold, and
  every API object is served as `application/json`. Locally each one is written as
  `dist/api/<key>.json`; `publish` strips the suffix.
- **The catalog page at `/` is rendered by the same build, from the same list.** It is
  `index.html`, which CloudFront serves for `/`, and needs no script to show the list.
  It is the only catalog UI, so it cannot disagree with the API. Its brand tokens are
  copied from the runtime's `web/src/theme/palette.ts`; change them there first.
- **Unknown paths return 404 with the official registry's problem body.** S3 answers a
  missing key with 403, since CloudFront cannot list the bucket; CloudFront maps that 403
  to 404 and serves `errors/404.json`. The site files live in `dist/site/` under their
  own keys.
- **A server name's `/` is a literal `/` in the object key.** The API encodes it as
  `%2F`; S3 decodes the path, so `ai.bassethound%2Fbassethound` and the raw form reach
  the same object.
- **The list holds each server's latest version only**, since a static object cannot
  honor `?version=latest`. Query parameters are ignored, and the catalog is small
  enough that no client needs `cursor` or `search`.
- **An authored server has one version**, the one its entry states, served as its
  `latest`.
- **A failed build publishes nothing**, so the catalog keeps serving the last good copy
  when upstream is down or a member is missing. `publish` deletes keys under `v0.1/`
  and `plugins/` the build no longer produces, except a zip under its digest.
- **The sign-in check has its own OAuth identity, served here.**
  `nimblebrain/sign-in-check/client.json` is a Client ID Metadata Document whose one redirect URI is
  `nimblebrain/sign-in-check/callback`, a page that reads nothing. A vendor judges a sign-in against
  a real redirect URI and fetches a real document, and a tenant signs in from its own
  host, so the check uses the catalog's and no deployment's. The check stops at the
  vendor's sign-in page, so the callback never receives a code.
- **A site file goes at a key the deploy role may write**: `index.html`, `robots.txt`,
  `marketplace.json`, or under `errors/`, `nimblebrain/` or `.well-known/`. The role
  is put-only on those and refuses any other key, and `publish` uploads the API
  objects first, so a file elsewhere leaves a deploy half done. A new top-level path
  needs the role's policy changed first.
- **Every site file's content type comes from its key**: the page, the 404 body, the
  sign-in check's callback page, and
  the AI Catalog (`application/ai-catalog+json`) by name, `.json` as
  `application/json`, `.yaml` as `application/yaml`, `.zip` (a plugin bundle) as
  `application/agent-plugins+zip`, the type its AI Catalog entry declares. Hosts
  install a zip by URL and sha256, so the media type changes nothing they do.
- **registry.nimblebrain.ai, the catalog's first host, redirects.** Every request
  gets a 301 to the same path on catalog.nimblebrain.ai, so old links and clients keep
  working. The bucket keeps that first host's name, since a bucket cannot be renamed.
- The bucket, distribution, certificate, DNS, and the deploy role are managed outside
  this repo. The deploy role trusts only this repo's `main`.

## The AI Catalog

`.well-known/ai-catalog.json` lists every plugin, and a host can read it as its whole
listing: it fetches a plugin's zip only to install it. So each entry carries, beside
its identifier, name, description, tags, and pinned zip URL and digest, what a host
needs to show and gate the plugin, under `extensions["ai.nimblebrain"]`:

- `iconUrl`, the server's first icon not meant for a dark theme (omitted when it has
  none). A NimbleBrain-hosted logo's dark variant sits beside it at the same path.
- `category`, the server's category display text (omitted when it has none).
- `servers`, `{<key>: {name, auth}}`, the same keys and registry names as the
  manifest's `extensions["ai.nimblebrain"].servers`. `auth` is the server's
  `ai.nimblebrain/connector` `auth` (`dcr`, `static`, `provider`, or a broker such as `composio`),
  or `none` for a mirrored server that states none.
- `nimblebrainOnly: true` on a plugin only NimbleBrain can run, derived from the same
  auth.

It follows the AI Catalog spec version in
`AI_CATALOG_SPEC_VERSION` (`plugins.py`). CI and the deploy check the built file with
[ai-catalog-check](https://github.com/NimbleBrainInc/ai-catalog-check)
and fail on any MUST it breaks; a finding names the spec requirement by ID. To check
the live catalog, including the media type each URL is served as, run
`npx ai-catalog-check --fetch https://catalog.nimblebrain.ai`. To move to a newer spec,
bump the action's tag and `AI_CATALOG_SPEC_VERSION` together.

## Commands

```sh
uv sync
uv run pytest -q
uv run ruff format . && uv run ruff check . && uv run ty check src tests
uv run catalog build          # writes dist/ from members.yaml, servers/, plugins, and the live upstream
```

Publishing runs in CI only (`deploy.yml`), with the role in the
`REGISTRY_DEPLOY_ROLE_ARN` repo variable and the distribution in
`REGISTRY_CF_DISTRIBUTION_ID`.
