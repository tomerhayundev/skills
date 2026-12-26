# Setup

Written for Unreal Engine 5.9 (released 10 December 2026) on Windows. Check for a newer version, and read its release notes
for the names used here.

## First, look at what exists

Look for an installed engine, its version, free disk, the graphics card and its memory, and Blender. Change nothing.

| Need | Enough | State |
|---|---|---|
| System | Windows 11, four cores, 32 GB memory | `[untested: official]` |
| Graphics | 8 GB or more; for live bounce light an RTX 2000 card or newer | `[untested: official]` |
| Disk | A fast drive with about 150 GB free | `[untested: ours]` |
| For films | ffmpeg, to join the pictures. If it is missing, ask before installing | `[untested: ours]` |

## What the person does, never you

Tell them what, from where, how large, what it costs and what they agree to. Then wait for a clear yes.

- **An Epic account and sign-in.** Needed to download the engine. `[untested: official]`
- **The licence.** The install window has a Review license button. Modules and their sizes appear only after the person accepts. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- **The install.** The old launcher is retired and asks for a new one. In the new one: Develop, Tools, Unreal Engine, then the gear
  beside Install. `[run: 2026-12-26, 5.9.0, RTX 3080]`
  - The location starts on the system drive, and goes back there each time the window opens. Set it with Browse, and read it again
    just before Install. The field cannot be typed in.
  - Read the person the true size shown at the bottom. Sizes in December 2026: core, templates and source about 31 GB on disk
    (9.5 GB to download).
  - Modules can be added later, so a missing one is never a reason to start over.
- **Free library items** from Fab: each has its own licence.

What it costs, as published in December 2026, to be read again on [Epic's page](https://www.unrealengine.com/license): free for
films and pictures; for a game, 5% of what it earns above the first 1 million dollars; a yearly seat for companies above
10 million dollars in yearly income that make other things with it. Not legal advice.

### Which modules

Ask where the work will be seen, then take only those. Each module is half of the job: the last column is what is still missing.

| Module | On disk | Take it for | It also needs |
|---|---|---|---|
| Core, templates | 30 GB | Everything | Nothing |
| MetaHuman core data | 5.8 GB | People seen close | Nothing known yet `[untested: ours]` |
| Android | 10.2 GB | Android phones, some headsets | Android Studio, SDK and NDK in the versions of the release notes; the editor's Platforms menu can install them `[untested: official]` |
| Web (shown as platform_Wasm) | 4.6 GB | A page in a browser | Visual Studio with C++, and Emscripten in the one exact version Epic's page names. Experimental: no Nanite, no virtual shadow maps, no hardware ray tracing `[untested: official]` |
| iOS | 7.9 GB | iPhone | A paid Apple developer account; a Mac for C++ projects and for signed builds `[untested: official]` |
| Debugging symbols | 59 GB | Engine programmers | Leave out |

Sizes: `[run: 2026-12-26, 5.9.0, RTX 3080]`. A phone and a browser cannot show the desktop picture. Decide the target before building the world, not at the end.

**Visual Studio** is needed only for C++ (and for the web target). Stay with Blueprints until the job proves otherwise.

## Prepare the project

1. Put the project on a drive with room, in a short path with Latin letters and no spaces. `[untested: ours]`
2. The engine keeps a large disposable cache in the user's application settings folder, so usually on the system drive. If that drive
   is small, move it: Editor Preferences, General, Global, local cache path; or the environment variable `UE-LocalDataCachePath`,
   then restart the editor and the launcher. `[run: 2026-12-26, 5.9.0, RTX 3080]` for the variables `UE-LocalDataCachePath` and
   `UE-ZenDataPath`, set only for the one program we started; the menu setting was not tried.
3. Begin with a template close to the job: first person (rooms), third person, vehicle, or blank for a film. `[untested: official]`
4. In 5.9.0 the Unreal MCP and **All Toolsets** plugins are on by default. The Python plugin is off: switch it on, for the editor
   only. `[run: 2026-12-26, 5.9.0, RTX 3080]`
   Then open the `.uproject` file: the AllToolsets entry needs `"TargetAllowList": [ "Editor" ]`, or packaging may pull it into the
   finished game. The editor can add the entry without that line. `[untested: official]`
   Switch on others only when the job needs them: Chaos Vehicles, Water, Take Recorder, Dynamic Wind.
5. Put the project under version control, or copy the folder, before the first change.

## Connect Claude

**The connection does not start by itself.** The plugin is on, but its server waits. Start it with
`-ModelContextProtocolStartServer` on the editor's command line, or `ModelContextProtocol.StartServer` in its command box, or once
and for all in Editor Preferences. `[run: 2026-12-26, 5.9.0, RTX 3080]` for the command line.

1. In the editor's command box run `ModelContextProtocol.GenerateClientConfig ClaudeCode`. It writes `.mcp.json` beside the
   project file. `[untested: official]`
2. Start Claude Code **in that folder** and accept the project's server when it asks. The person gives that approval.
   `[untested: official]`
3. Ask a question that changes nothing: which level is open, how many objects, which tools can change it. An answer that names
   the level means it works. `[untested: official]`

| It fails | Look at |
|---|---|
| No tools appear | The server was not started; or Claude Code was started in another folder, or the server was not accepted |
| Only four tools | That is right. They list, describe and call the real ones, about 144 sets. If the list itself is short, All Toolsets is off |
| The address is busy | Another editor holds port 8000. It can stay held for some seconds after closing; or start with another port |
| Calls hang, or answer "slow task" | The editor is compiling (a first start with many plants took eight minutes), or a window is waiting for an answer |
| The editor stops at start with a plugin error | Disable that one plugin for the project. Leave Windows' protection on |

`[untested: official and reported]` for the whole table.

## Work without taking the person's screen

Start the editor hidden: `UnrealEditor.exe <project> -ModelContextProtocolStartServer -RenderOffscreen -unattended`. No window opens,
play mode runs, input and pictures work. The first answer came after about two minutes. It still takes graphics memory, 6 to 8 GB
here, so ask what else runs on the card. `[run: 2026-12-26, 5.9.0, RTX 3080]`

A project can be made without the wizard: copy a template's `Content` and `Config`, add the shared packs that template names from
`Templates/TemplateResources`, and write the `.uproject`. `[run: 2026-12-26, 5.9.0, RTX 3080]` for the vehicle template.

## Read the engine's own guides first

The engine ships guides for agents, written for the installed version. They go out of date less than this file does.

- In the running editor: the toolset `ToolsetRegistry.AgentSkillToolset`, calls `ListSkills` and `GetSkills`. 88 guides in 5.9.0, on
  light, Sequencer, film render, plants by rule, effects, sound, making a game smaller. `[run: 2026-12-26, 5.9.0, RTX 3080]`
- On disk: `Engine/Extras/AgentTools`, and `AGENTS.md` at the engine's root. `[run: 2026-12-26, 5.9.0, RTX 3080]`

Read the one for the job before the matching expert here. They are Epic's text: use them, do not copy them into other work.

Epic also offers a small plugin for Claude Code with skills of its own (MIT). Useful, not required; the person decides.

For an engine older than 5.8 there is no built-in connection. Prefer upgrading a copy of the project. A community server is the
second choice: check its licence, its last update, and that it listens on this computer only and asks for a token.
