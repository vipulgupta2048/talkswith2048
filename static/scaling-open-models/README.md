# Scaling open models for any workload

**The harness picks the model, not the hype.**

A 55-slide talk by [Vipul Gupta](https://x.com/vipulgupta2048) (Command Code) on why open models are now a real choice for everyday coding work, what a harness has to do to make them reliable, and how to read and run the Qwen family. First given at GDG Noida Data & GenAI Nexus 8.0, Paytm Noida, 19 December 2026.

**[Open the slides](https://docs.mixster.dev/scaling-open-models/)** · press `S` for the speaker view, `N` for notes, `?` for every key

![Title slide: Scaling open models for any workload](../../docs/img/scaling-open-models/cover.webp)

## The story in four stops

| | Chapter | What it argues | Slides |
| :-: | :-- | :-- | :-: |
| 01 | **The age of subsidy** | Flat-rate AI plans hid the real price of tokens. For heavy users, the same work at API prices costs 13x to 70x the plan. | 7 |
| 02 | **Open models got cheap** | Open weights went from 31% to 78% of OpenRouter tokens in a year, at a fraction of the per-token price of closed models. | 8 |
| 03 | **The harness makes them work** | Tool calls, tool call repair, context compaction and `/design`: the same model scores differently depending on the harness around it. Ends in a live Command Code demo. | 15 |
| 04 | **Meet Qwen** | From 0.6B to 2.4T, how to read a name like `Qwen4-35B-A3B`, what each size is for, what it costs, and the real catch: RAM. | 15 |

Plus a four-slide intro, a three-slide close with a QR code, and a three-slide appendix (sources, meme kit, demo prompts).

|  |  |
| :-: | :-: |
| ![31% to 78% open-weight share of OpenRouter tokens](../../docs/img/scaling-open-models/stat-78.webp) | ![Rupees per million output tokens across five models](../../docs/img/scaling-open-models/price-bars.webp) |
| ![What a harness is](../../docs/img/scaling-open-models/harness-ring.webp) | ![What a tool call is](../../docs/img/scaling-open-models/tool-call.webp) |
| ![What tool call repair is](../../docs/img/scaling-open-models/tool-repair-how.webp) | ![The /design command: audit, report, treat, check](../../docs/img/scaling-open-models/design-cmd.webp) |
| ![How to read a model name: Qwen 4 35B A3B](../../docs/img/scaling-open-models/q-name.webp) | ![The catch is RAM](../../docs/img/scaling-open-models/ram.webp) |

## Every number has a source

Each data slide carries a small source line with where the number came from and the date it was read. Rupee figures are estimates at list prices, converted at USD/INR 92.37 (18 Dec 2026), unless the slide says measured. The demo cost (about 27 paise for a test fix on DeepSeek V4.1 Flash) comes from three rehearsal runs on 18 Dec 2026 with Command Code 1.98.0.

Before the talk the whole deck was fact-checked in two independent passes against the sources it cites. About 20 corrections went in: leaderboard dates, the survey numbers on the India slide, the OpenRouter comparison weeks, plan prices, Qwen derivative counts and the RAM figures. The full list of sources is the appendix slide `#sources`.

## Present it

It is plain HTML, CSS and JavaScript with no dependencies and nothing to download at the venue. Open `index.html` from any static server:

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

| Key | Does |
| :-- | :-- |
| `→` `Space` `PageDown` `Enter`, or click | next step or slide |
| `←` `PageUp` `Backspace` | back |
| `Home` / `End` | first / last slide |
| `S` | speaker window with notes and the next slide |
| `N` | notes pane on the main screen |
| `M` | motion on or off (follows the OS reduce-motion setting until you press it) |
| `F` | full screen |
| `B` or `.` | blank the screen |
| `?` | help |

Add `#slide-id` to the address to jump to a slide, and `?still` to see a slide at rest with every step shown. Swipe works on phones.

## How it is built

The deck is generated, so the files you edit are small and one slide never breaks another.

- **One slide, two files.** `slides/NNNN-id.py` holds the markup, the speaker notes, the chapter (`ACT`) and whether it is in the appendix. `css/slides/id.css` holds its styles. `python3 tools/build.py --strict` assembles `index.html` and `css/slides.css`, so never edit those two by hand.
- **Add a slide** with `python3 tools/new-slide.py <id> --after <id> --act N`.
- **A kit of slide shapes** in `tools/lib.py` (styles in `css/slides/_kit.css`): `ksect` chapter openers, `kstatement`, `kstat`, `kbars`, `kcards`, `ktable`, `kversus`, `ksteps`, `kterm` terminals, `kdemo` demo cards and `meme_slide2`.
- **Motion with one attribute.** `data-a` takes `rise`, `fade`, `pop`, `left`, `right`, `drop`, `grow`, `draw`, `type`, `blur`, `zoom`, `mask`, `spring`, `flip`, `stamp` or `hl`, and `--i` staggers them. The resting CSS is the final state, so with motion off every slide still reads. Each chapter has its own transition style.
- **Memes without baked-in text.** Templates live in `img/memes/templates/` and captions are HTML, so they stay sharp and editable. Credits are in `img/memes/SOURCES.md`.
- **A layout ruler.** Open `index.html?ruler` (press `R` to toggle the overlay) or run `tools/audit.sh` against a local server. It checks alignment, spacing, overflow, contrast and minimum font size on all 55 slides. Deliberate exceptions are listed in `tools/audit-known.txt`.

The engine started life as the one behind [Lights, Camera, Harness](https://docs.mixster.dev/agentic-video-primitive/), and the deck was built and checked with [Command Code](https://commandcode.ai).

## Credits

- Meme templates from imgflip, listed in `img/memes/SOURCES.md`.
- The Qwen mark is traced from Vipul's own Qwen slides, and the capybara art is cropped from them.
- Fonts: Figtree and Roboto Mono, served locally from `fonts/`.
