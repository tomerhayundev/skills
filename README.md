<p align="center">
  <img src=".github/readme/banner.svg" alt="Claude Code skills by Tomer Hayun: one master skill branching into single-purpose specialists" width="100%">
</p>

<p align="center">
  <a href="https://github.com/tomerhayundev/skills/actions/workflows/validate.yml"><img alt="checks" src="https://img.shields.io/github/actions/workflow/status/tomerhayundev/skills/validate.yml?branch=main&label=checks&style=flat-square"></a>
  <a href="https://code.claude.com/docs"><img alt="Claude Code plugins" src="https://img.shields.io/badge/Claude%20Code-plugin%20marketplace-d97757?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent%20Skills-compatible-6d4aff?style=flat-square"></a>
  <a href="LICENSE"><img alt="CC BY-ND 4.0 license" src="https://img.shields.io/badge/license-CC_BY--ND_4.0-3b82f6?style=flat-square"></a>
</p>

<p align="center">
  <a href="#quick-start"><b>Quick start</b></a> &nbsp;·&nbsp;
  <a href="#remotion-video"><b>Remotion video</b></a> &nbsp;·&nbsp;
  <a href="#blender-and-3d"><b>Blender and 3D</b></a> &nbsp;·&nbsp;
  <a href="#more-skills"><b>More skills</b></a> &nbsp;·&nbsp;
  <a href="#how-this-repo-is-kept"><b>How it's kept</b></a>
</p>

Skills and plugins for [Claude Code](https://code.claude.com/docs), each one pulled out of a real
project so the next project starts from what worked. Install one, and it triggers on its own when a
task matches.

## Quick start

```bash
# 1. Add the marketplace (once per machine)
claude plugin marketplace add https://github.com/tomerhayundev/skills.git

# 2. Install what you need, for example the master video skill
claude plugin install remotion-video-master@tomerhayundev-skills
```

Restart Claude Code (or run `/reload-plugins`). Inside a session the same steps are
`/plugin marketplace add <url>` and `/plugin install <name>@tomerhayundev-skills`.

<details>
<summary><b>Updates, removing a skill, and other ways to install</b></summary>

<br>

**Get updates.** Run both, then restart Claude Code: the first refreshes the catalog, the second
moves the installed copy to the latest version.

```bash
claude plugin marketplace update tomerhayundev-skills
claude plugin update <name>@tomerhayundev-skills
```

Or turn on auto-update once: `/plugin` > Marketplaces > tomerhayundev-skills > Enable auto-update.
Remove one with `claude plugin uninstall <name>@tomerhayundev-skills`.

**SSH.** The `tomerhayundev/skills` shorthand also works, but it clones over SSH, so it fails on a
machine without a GitHub SSH key unless `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` is set.

**Without the plugin system**, copy a skill into your personal skills folder; it loads in every session:

```bash
git clone https://github.com/tomerhayundev/skills.git
cp -r skills/plugins/<name>/skills/<name> ~/.claude/skills/<name>
```

**Other agents** that support [Agent Skills](https://agentskills.io) (Codex, Cursor, opencode, and more):

```bash
npx skills add https://github.com/tomerhayundev/skills --skill <name>
```

</details>

<!-- catalog -->
## Remotion video

One master skill that makes every kind of Remotion video, and ten specialists broken out of it.

<table>
<tr>
<td>

<img alt="MASTER: every format in one skill" src="https://img.shields.io/badge/%E2%AD%90%20MASTER-every%20format%20in%20one%20skill-6d4aff?style=for-the-badge&labelColor=3b1fb8">

### [remotion-video-master](plugins/remotion-video-master/skills/remotion-video-master/SKILL.md)

**Every kind of Remotion video, in one skill.** Say "make a video for my app" and it brainstorms
with you before it builds anything.

- **A chooser, not a questionnaire.** One local page replaces the question call: what the video is for, its
  kind, where it runs, a length recommended for those platforms, and the look. Every look in the library
  plays as an 8 s sample film on one screen; Claude picks the look unless you tap one (two to mix them). Each
  step fits the screen, in English or Hebrew, and the samples play in the shape of the platform you chose
  (wide, tall, square or portrait).
- **The story is the core.** One message, a timed script and hooks to choose from, approved before
  anything moves.
- **One engine.** The brand's own motif in every transition, beat-locked music, each platform's safe
  zones, one manifest for every aspect and language.
- **Measured, not eyeballed.** Frame-pop and loudness checks, a phone-size contact sheet, and a
  critique loop until every score is 8 or more. The critics also run five positive tests (poster,
  timid, one glance, handshake, rests), so a film with no defects still has to be worth posting.
- **Every format.** Promo, product demo, tutorial, explainer, and six more, each with its own rules.
- **References built in.** With no reference from you, it pulls one from the [sources library](sources/README.md):
  the exact page for the move it needs, how to read it and what to take, never a copy.

```bash
claude plugin install remotion-video-master@tomerhayundev-skills
```

</td>
</tr>
</table>

### The specialists: one kind of video each

Each specialist is the master broken out for a single kind of video, for when you only ever make that
one: the same engine and checks, with the goal already set. They are **generated from the master**, so
every improvement to it reaches all of them. Install the master for everything, or only the specialists
you need; with the master installed you need none of them.

<!-- family:remotion-video-master -->
```mermaid
flowchart TB
  master(["&#11088; THE MASTER<br/>remotion-video-master<br/>every format in one skill"]):::master
  subgraph full["Specialists"]
    direction LR
    s0["Promo"]:::spec ~~~ s1["Product demo"]:::spec
    s2["Tutorial"]:::spec ~~~ s3["Explainer"]:::spec
  end
  subgraph early["Early specialists, built on a full one"]
    direction LR
    s4["Feature announcement"]:::early ~~~ s5["Social clip"]:::early ~~~ s6["Event recap"]:::early
    s7["App store preview"]:::early ~~~ s8["Onboarding"]:::early ~~~ s9["Testimonial"]:::early
  end
  master ==> full
  master ==> early
  classDef master fill:#6d4aff,stroke:#4a2fd1,stroke-width:3px,color:#ffffff,font-weight:bold
  classDef spec fill:#ece7ff,stroke:#6d4aff,stroke-width:1.5px,color:#2b1d70
  classDef early fill:#f7f5ff,stroke:#8f7bff,stroke-width:1.5px,stroke-dasharray:5 4,color:#4a3a9a
  style full fill:transparent,stroke:#6d4aff
  style early fill:transparent,stroke:#8f7bff,stroke-dasharray:5 4
  linkStyle 6,7 stroke:#6d4aff,stroke-width:2.5px
```

| Specialist | What it does | Install |
| --- | --- | --- |
| [remotion-video-promo](plugins/remotion-video-promo/skills/remotion-video-promo/SKILL.md) | Promo videos with Remotion: bumpers, 15 and 30 s ads, teasers, launch films and landing page loops. Beat-locked, the brand's motif carrying the turn and the close, four aspects and RTL locales from one manifest. | `claude plugin install remotion-video-promo@tomerhayundev-skills` |
| [remotion-video-product-demo](plugins/remotion-video-product-demo/skills/remotion-video-product-demo/SKILL.md) | Product demo and product tour videos with Remotion: the real product, feature by feature, driven by a cursor with smooth zooms, voiced or caption-led, with cuts only inside screen recordings. | `claude plugin install remotion-video-product-demo@tomerhayundev-skills` |
| [remotion-video-tutorial](plugins/remotion-video-tutorial/skills/remotion-video-tutorial/SKILL.md) | Tutorial and how-to videos with Remotion: step by step, chaptered by the brand's motif, a voiceover or word-synced subtitles, cursor zooms, checked so a stranger can repeat every step. | `claude plugin install remotion-video-tutorial@tomerhayundev-skills` |
| [remotion-video-explainer](plugins/remotion-video-explainer/skills/remotion-video-explainer/SKILL.md) | Explainer videos with Remotion: one idea made clear with diagrams and the brand's motif, voiced or caption-led, checked for one-sentence recall. | `claude plugin install remotion-video-explainer@tomerhayundev-skills` |
| [remotion-video-feature-announcement](plugins/remotion-video-feature-announcement/skills/remotion-video-feature-announcement/SKILL.md) | Feature announcement videos with Remotion: one new feature or release, before and after on the same screen, in a short film.<br/><sub>Early: built on the promo module until it gets its own.</sub> | `claude plugin install remotion-video-feature-announcement@tomerhayundev-skills` |
| [remotion-video-social-organic](plugins/remotion-video-social-organic/skills/remotion-video-social-organic/SKILL.md) | Organic social clips with Remotion for Reels, TikTok, Shorts and LinkedIn: the hook in the first second, captions inside every platform's safe zone, made to loop and be shared.<br/><sub>Early: built on the promo module until it gets its own.</sub> | `claude plugin install remotion-video-social-organic@tomerhayundev-skills` |
| [remotion-video-event-recap](plugins/remotion-video-event-recap/skills/remotion-video-event-recap/SKILL.md) | Event recap and conference highlight videos with Remotion, cut from real footage and photos on the beat.<br/><sub>Early: built on the promo module until it gets its own.</sub> | `claude plugin install remotion-video-event-recap@tomerhayundev-skills` |
| [remotion-video-app-store-preview](plugins/remotion-video-app-store-preview/skills/remotion-video-app-store-preview/SKILL.md) | App Store previews and Google Play videos with Remotion: in-app footage only, 15 to 30 s, caption-led for muted autoplay, at the store's exact size.<br/><sub>Early: built on the product demo module until it gets its own.</sub> | `claude plugin install remotion-video-app-store-preview@tomerhayundev-skills` |
| [remotion-video-onboarding](plugins/remotion-video-onboarding/skills/remotion-video-onboarding/SKILL.md) | Onboarding and first-run videos with Remotion: a series of short tutorials, one task each, caption-led for in-product playback.<br/><sub>Early: built on the tutorial module until it gets its own.</sub> | `claude plugin install remotion-video-onboarding@tomerhayundev-skills` |
| [remotion-video-testimonial](plugins/remotion-video-testimonial/skills/remotion-video-testimonial/SKILL.md) | Customer testimonial and case study videos with Remotion, built from a real customer's quote, interview or numbers.<br/><sub>Early: built on the explainer module until it gets its own.</sub> | `claude plugin install remotion-video-testimonial@tomerhayundev-skills` |
<!-- /family:remotion-video-master -->

> [!NOTE]
> `remotion-video-promo` was called `remotion-video-pipeline` until 2026-09-28. An installed copy moves
> to the new name when the catalog updates; then install it once (updating the old name reports "not
> found"): `claude plugin install remotion-video-promo@tomerhayundev-skills`

## Blender and 3D

One master skill for finished 3D work in Blender, and eleven specialists broken out of it.

<table>
<tr>
<td>

<img alt="MASTER: every kind of job in one skill" src="https://img.shields.io/badge/%E2%AD%90%20MASTER-every%20kind%20of%20job%20in%20one%20skill-6d4aff?style=for-the-badge&labelColor=3b1fb8">

### [blender-master](plugins/blender-master/skills/blender-master/SKILL.md)

**Blender from a raw ask.** Say "make a 3D video of my product" and it writes the brief, builds, looks
at every render and hands over finished files.

- **Renders meant to pass as photos.** Real sizes, scanned surfaces, light with a direction, a
  photographer's camera, built in layers with a render after each.
- **Experts and a kit.** Short guides for light by surface and place, sets, props and camera moves, with
  ready code behind them and finished example scenes to start from.
- **Looked at, not assumed.** Number checks on every model and picture, and a cold critic comparing
  against real photos.
- **Every kind of job.** Stills, products in a place, reveals, loops, films, rooms, nature, living characters that act,
  web and print
  3D files, passes for image and video models, and rendering a finished file.
- **Yours, on your machine.** The user's own files and free CC0 libraries; no account or key.

```bash
claude plugin install blender-master@tomerhayundev-skills
```

</td>
</tr>
</table>

### The specialists: one kind of job each

Each specialist is the master broken out for a single kind of job, with the same ways of working, kit and
checks. They are **generated from the master**, so every improvement to it reaches all of them. Install
the master for everything, or only the specialists you need; with the master installed you need none of them.

<!-- family:blender-master -->
```mermaid
flowchart TB
  master(["&#11088; THE MASTER<br/>blender-master<br/>every kind of job in one skill"]):::master
  subgraph full["Specialists"]
    direction LR
    s0["Product still"]:::spec ~~~ s1["Product in a place"]:::spec ~~~ s2["Product reveal"]:::spec ~~~ s3["Turntable, loop and showcase"]:::spec
    s4["Cinematic film"]:::spec ~~~ s5["Interior and furniture"]:::spec ~~~ s6["Nature scene"]:::spec ~~~ s7["Web and print 3D files"]:::spec
    s8["A living subject that acts"]:::spec ~~~ s9["Passes for AI models"]:::spec ~~~ s10["Render a finished file"]:::spec
  end
  master ==> full
  classDef master fill:#6d4aff,stroke:#4a2fd1,stroke-width:3px,color:#ffffff,font-weight:bold
  classDef spec fill:#ece7ff,stroke:#6d4aff,stroke-width:1.5px,color:#2b1d70
  classDef early fill:#f7f5ff,stroke:#8f7bff,stroke-width:1.5px,stroke-dasharray:5 4,color:#4a3a9a
  style full fill:transparent,stroke:#6d4aff
  linkStyle 8 stroke:#6d4aff,stroke-width:2.5px
```

| Specialist | What it does | Install |
| --- | --- | --- |
| [blender-product-still](plugins/blender-product-still/skills/blender-product-still/SKILL.md) | Studio product stills in Blender: packshots, catalog and hero renders from the client's own file or a builder, lit by surface and checked against real photos. | `claude plugin install blender-product-still@tomerhayundev-skills` |
| [blender-product-scene](plugins/blender-product-scene/skills/blender-product-scene/SKILL.md) | A product in a place, built in Blender: table, window, door, bathroom or outdoors, with one light that explains itself, real contact and a surround the user picks. | `claude plugin install blender-product-scene@tomerhayundev-skills` |
| [blender-product-reveal](plugins/blender-product-reveal/skills/blender-product-reveal/SKILL.md) | Launch, teaser and reveal clips in Blender: one withheld thing, one idea in one place and light, the move that gives it, then a hold. | `claude plugin install blender-product-reveal@tomerhayundev-skills` |
| [blender-turntable-loop](plugins/blender-turntable-loop/skills/blender-turntable-loop/SKILL.md) | Showcase clips in Blender: turntables and seamless loops with an event beyond the turn, exploded views and cutaways, framed for the whole move. | `claude plugin install blender-turntable-loop@tomerhayundev-skills` |
| [blender-cinematic-film](plugins/blender-cinematic-film/skills/blender-cinematic-film/SKILL.md) | Short 3D films in Blender with a story: one idea, one place, a shot list with a reason for each shot, one light, and a board before the render. | `claude plugin install blender-cinematic-film@tomerhayundev-skills` |
| [blender-interior](plugins/blender-interior/skills/blender-interior/SKILL.md) | Rooms and furniture in Blender: a room corner or a piece of furniture at real size, sun through a window, scanned surfaces, or your own room rebuilt from a photo. | `claude plugin install blender-interior@tomerhayundev-skills` |
| [blender-nature-scene](plugins/blender-nature-scene/skills/blender-nature-scene/SKILL.md) | Nature in Blender at ground level: forest floor, meadow, rocks, sand, water, snow and wind, with low side sun and layered cover. | `claude plugin install blender-nature-scene@tomerhayundev-skills` |
| [blender-web-3d](plugins/blender-web-3d/skills/blender-web-3d/SKILL.md) | 3D files from Blender: GLB and glTF for web and AR, STL for print, FBX for games, and clean-up of rough models, each checked in an empty scene before delivery. | `claude plugin install blender-web-3d@tomerhayundev-skills` |
| [blender-living-subject](plugins/blender-living-subject/skills/blender-living-subject/SKILL.md) | Animals, people, creatures and mascots that act, built, furred, rigged, animated and rendered in Blender, with the action and the props the same from shot to shot. | `claude plugin install blender-living-subject@tomerhayundev-skills` |
| [blender-ai-passes](plugins/blender-ai-passes/skills/blender-ai-passes/SKILL.md) | Blender passes for image and video models: grey-box previs, depth, clay, normal and mask, with the prompt and a measurement of what came back. | `claude plugin install blender-ai-passes@tomerhayundev-skills` |
| [blender-render-file](plugins/blender-render-file/skills/blender-render-file/SKILL.md) | Renders a finished .blend as it is: audit first, a timed test frame and an estimate, then the job, never saving over the file. | `claude plugin install blender-render-file@tomerhayundev-skills` |
<!-- /family:blender-master -->

## More skills

| Skill | What it does | Install |
| --- | --- | --- |
| [publish-skill](plugins/publish-skill/skills/publish-skill/SKILL.md) | Publish a skill or plugin to your Claude Code marketplace repos: routes public vs private, scaffolds the entry and README row, scans for secrets and private content, validates, test-installs in a throwaway config, and keeps a local copy. Includes a history-purge recipe for leaks. | `claude plugin install publish-skill@tomerhayundev-skills` |
| [visual-verification](plugins/visual-verification/skills/visual-verification/SKILL.md) | Makes the agent prove an output works before calling it done: scope the check from the user's words, verify on the real surface and environment (never tests, CI, health checks or localhost alone), screenshot it, use it (click, submit, run, open every page), read the evidence critically, and report each item as ✓/✗/?, in a strict tool order (real Chrome, in-app browser, headless Playwright, computer use), with a tool-traps guide, a rationalization table and red flags. | `claude plugin install visual-verification@tomerhayundev-skills` |
| [seo-geo-master](plugins/seo-geo-master/skills/seo-geo-master/SKILL.md) | One master skill for search visibility: classic SEO and GEO (being found, cited and recommended in Google AI Overviews and AI Mode, ChatGPT, Claude, Perplexity and Copilot). Reads the site first, asks once, never invents numbers, proposes one measured change at a time, and ships tested zero-dependency scripts for crawling, robots.txt and AI crawlers, structured data, Search Console exports and Core Web Vitals. | `claude plugin install seo-geo-master@tomerhayundev-skills` |
| [brand-identity-master](plugins/brand-identity-master/skills/brand-identity-master/SKILL.md) | Turns a logo into a visual identity: it reads the logo's real colours and shape and the brand's own words, picks one of six design directions, and writes a validated brand file (palette, fonts, logo rules, voice) plus a premium brand identity board rendered from HTML. The logo is never redrawn, no fact is invented, and no image model or API key is needed. | `claude plugin install brand-identity-master@tomerhayundev-skills` |
| [site-designer-master](plugins/site-designer-master/skills/site-designer-master/SKILL.md) | Designs and builds a complete local website (structure, copy, states, motion, product pictures kept as one set, Hebrew/RTL) from real designs the owner picks in a local gallery, checked in a real browser. Also declutters the screens of a product: a workspace, an editor, a flow, settings. | `claude plugin install site-designer-master@tomerhayundev-skills` |
| [video-study](plugins/video-study/skills/video-study/SKILL.md) | Studies a video properly: the full transcript and a frame every 4 seconds as contact sheets, compared before any conclusion, then notes that end with candidates for the owner. Needs a browser the agent can drive (browser route); ffmpeg and Python with Pillow are optional (file route). | `claude plugin install video-study@tomerhayundev-skills` |
| [unreal-master](plugins/unreal-master/skills/unreal-master/SKILL.md) | Early version: makes drivable and walkable worlds, small houses, film shots and packaged walks in Unreal Engine, with expert guides and checks, and brings models over from Blender. Tried on one Windows computer with Unreal 5.9.0. Run: install, connection, Blender hand-off, a heavy truck, a forest, a small house one can enter, a film render, a packaged walk. Not run: water, weather, sound, game rules, furnished homes, phones. No fresh helper has yet built something with it hands on. Needs Unreal Engine 5.9; Blender, ffmpeg and Python (numpy and OpenCV for the flicker check) for the parts that use them. | `claude plugin install unreal-master@tomerhayundev-skills` |
| [threejs-master](plugins/threejs-master/skills/threejs-master/SKILL.md) | **BETA.** Real-time 3D in the browser with three.js from a raw ask: worlds to walk or ride through, products that turn or come apart on scroll, characters, clear glass and drinks, effects and small games, with a tested WebGPU and WebGL2 kit, experts by field, and checks that open the real page and measure it. Speed on real phones is not measured yet, and faces in profile are still weak. Needs Node, and Chrome for the checking scripts. | `claude plugin install threejs-master@tomerhayundev-skills` |
<!-- /catalog -->

## The sources library

The skills look up references in [one shared catalog](sources/README.md) instead of browsing: design
and motion sites, each with the exact page for each need ("a transition", "a hero", "an app flow"),
how a machine reads it (a page, its screenshots, a clip's frames, a code registry), who may use what,
and what to take and never take. A skill runs one query and goes straight to the right page:

```bash
node scripts/find-sources.mjs --need=transition --format=promo
```

It reads the live catalog here first, so a new source reaches every installed skill at once. Sources
are added from shared links: each site is opened, mapped and checked before it goes in, and a monthly
job records the ones that died or went behind a paywall.

## How this repo is kept

Nobody maintains this repo by hand. The [skills-maintainer](.claude/agents/skills-maintainer.md) agent
adds, updates, renames and retires skills by the rules in [MAINTAINING.md](MAINTAINING.md), and CI
keeps every change honest.

| When | What happens |
| --- | --- |
| The master changes | `scripts/sync.mjs` regenerates every specialist, its catalog entry and the tables on this page |
| Any plugin changes | its version is bumped, so installed copies (CLI and Cowork) update |
| Every push to `main` | checks, strict plugin validation and tests run; if a change skipped the sync, CI runs it and commits the result |
| Any file, any time | no real company, client or competitor name: the check holds a list of them as salted hashes and fails on any. The sources library is the one place reference sites are named, as tools |
| The sources catalog changes | it is validated, copied into every skill that uses it, and those skills are bumped; monthly, every source is loaded again |

<details>
<summary><b>Layout</b></summary>

<br>

```
.claude-plugin/marketplace.json                 the catalog: one entry per plugin
plugins/<name>/.claude-plugin/plugin.json       name, version, description, author
plugins/<name>/skills/<name>/SKILL.md           a skill (+ references/, scripts/, assets/)
plugins/<name>/commands/, agents/, hooks/       other components, when a plugin has them
plugins/remotion-video-<format>/                specialists, generated from remotion-video-master
archive/<name>/                                 retired plugins, kept as they were, not in the catalog
scripts/sync.mjs                                versions, specialists, catalog entries, README tables
scripts/check-skills.mjs                        repo checks CI runs on every push
scripts/sources.mjs                             the sources library's tool: validate, add, check
sources/catalog.json                            the sources library, copied into the skills that use it
MAINTAINING.md                                  how the repo is kept, and by whom
.claude/agents/skills-maintainer.md             the agent that keeps it
```

Every entry is a full plugin: `"source": "./plugins/<name>"`, with its own `plugin.json`, and no
`strict` or `skills` key. Cowork installs only entries shaped like that; it silently skips skill-only
entries, which the Claude Code CLI would accept.

</details>

<details>
<summary><b>Changing a skill by hand</b></summary>

<br>

- **A specialist is never edited.** Change `remotion-video-master` (its `SKILL.md`, a
  `formats/<format>/FORMAT.md`, or a shared file), then run `node scripts/sync.mjs`. A hand edit to a
  specialist stops the sync and fails CI.
- **Every change bumps the plugin's `version`**, or installed copies never update. The sync bumps the
  patch version of anything you changed; CI does the same on every push to `main`.
- **A new skill** goes through the [publish-skill](plugins/publish-skill/skills/publish-skill/SKILL.md)
  flow: scaffold, scan, checks, test install, push.

```bash
node scripts/sync.mjs
node scripts/check-skills.mjs
claude plugin validate . --strict
```

</details>

## Archived

No longer maintained. Kept as they were, but out of the catalog, so `claude plugin install`
no longer finds them. Copies already installed keep working and get no updates. To use
one anyway, copy its skill folder into `~/.claude/skills/`.

| Name | What it does |
| --- | --- |
| [wix-app-dev](archive/wix-app-dev/skills/wix-app-dev/SKILL.md) | Design, build and ship Wix App Market apps: architecture, instance-token auth, webhooks, Blocks widgets, a Cloudflare Workers + D1 backend, billing, submission. |
| [deploy-production-level](archive/deploy-production-level/skills/deploy-production-level/SKILL.md) | Production deploy pipeline on GitHub Actions and Cloudflare Workers: quality gate, PR previews, staging, human-promoted releases, rollback. |

## License

[CC BY-ND 4.0](LICENSE): you may use these skills, also at work, and share them unchanged with
credit, but not publish changed versions. The exception is the bundled music track in
`plugins/remotion-video-master/skills/remotion-video-master/assets/music/` (and its copy in each
`remotion-video-*` specialist), which is Sascha Ende's work under CC BY 4.0 (see its
[CREDITS.md](plugins/remotion-video-master/skills/remotion-video-master/assets/music/CREDITS.md)).
The code in `plugins/threejs-master/skills/threejs-master/kit/` is under the MIT License; see its
[LICENSE](plugins/threejs-master/skills/threejs-master/kit/LICENSE).

The `remotion-video-master` chooser plays ten sample films, published as the `styles-v1` release of this repo and
all made for a fictional product. The few photos and clips in them are CC0 or public domain, and their fonts are
open-licensed; credits are in
[SOURCES.md](plugins/remotion-video-master/skills/remotion-video-master/assets/styles/SOURCES.md).

The `brand-identity-master` skill bundles open-licensed fonts (SIL Open Font License 1.1, unmodified,
each with its licence file). Its method adapts ideas, with no text copied, from an MIT-licensed design
skill pack and two Apache-2.0 design skills, and its icons were drawn for it (see its
[CREDITS.md](plugins/brand-identity-master/skills/brand-identity-master/CREDITS.md)).
