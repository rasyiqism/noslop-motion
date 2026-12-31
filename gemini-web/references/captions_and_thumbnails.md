# Dynamic Editorial Captions & Thumbnail / Cover Anatomy

Bad captions bury good motion graphics, and weak cover frames kill watch-through before frame 1 finishes playing. Follow these specs for every social or web export.

---

## 1. Dynamic Editorial Caption System (Zero Raw Karaoke Slop)

Never plaster giant neon word-by-word bouncing karaoke subtitles across the middle of the frame. Captions support comprehension silently without hijacking art direction.

| Format | Max Chars / Line | Max Lines | Recommended Font Size | Safe Anchor Position |
|---|---|---|---|---|
| **`16:9` (`1920x1080`)** | `42 chars` | `2` | `40px - 48px` | Bottom-center or lower-left `L13` anchor, `>= 72px` from bottom |
| **`9:16` (`1080x1920`)** | `24 chars` | `2` | `42px - 52px` | Strictly above bottom `360px` dead zone, left of right `150px` UI rail |
| **`1:1` (`1080x1080`)** | `32 chars` | `2` | `38px - 44px` | `>= 80px` from bottom edge |

### Restraint Rules
- **Display Holds:** Keep each caption cue on screen for **`1.2s - 4.5s`**. Break phrases on natural grammar boundaries (never orphan 1 preposition on line 2).
- **Restrained Emphasis:** Highlight at most **1 keyword per phrase** using the video's active accent hex (`#E03124`, `#F5D547`, or `#C8FF00`) or weight shift; zero jittery emoji pop-ins.
- **High Contrast Backing:** Either high-contrast ink over uncluttered ground (`>= 7:1`), or a crisp solid zero-blur editorial plate (`padding: 8px 14px`, sharp `0px` corners). Never use frosted blur boxes.
- **Digits in Subtitles vs Spelled TTS (`caption_text`):** Keep `spoken_text` spelled out for clean TTS pronunciation (`"one hundred sixty styles at twelve FPS"`), and set optional `"caption_text"` (`"160 styles at 12 fps"`) on each clip in `vo_script.json` so subtitles display crisp numerals and symbols (`scripts/vo_assemble.py` falls back to `spoken_text` if `caption_text` is omitted).
- **Direct SRT / VTT Export (`--emit-srt` & `--emit-vtt`):** Pass `--emit-srt <out.srt>` and/or `--emit-vtt <out.vtt>` to `scripts/vo_assemble.py` (supported in both `--mode locked` and `--mode vo-first`). Cues wrap automatically into at most `2` lines (`--caption-max-chars 42` default for `16:9`, pass `32` for `1:1` or `24` for `9:16`) timed directly from each clip's actual `vo_start` and `vo_end`.
- **Optional Whisper ASR Gate (`--verify-asr`):** Add `--verify-asr` to `scripts/vo_assemble.py` to verify each assembled clip with `faster-whisper` or `whisper` when installed (`>= 0.70` normalized token overlap against `spoken_text`, failing with exit `1` on truncated or garbled TTS reads, or logging `[INFO]` and continuing cleanly when Whisper is absent).

```bash
python3 scripts/vo_assemble.py \
  --script vo_script.json --mode vo-first --out vo_master.wav \
  --emit-timeline vo_timeline.json --emit-srt captions.srt --emit-vtt captions.vtt \
  --caption-max-chars 24 --verify-asr
```

---

## 2. Thumbnail & Opening Cover Frame (`0.00s`) Anatomy

The opening frame (`t = 0.00s`) and uploaded cover image share one job: read cleanly in under half a second on a tiny phone feed.

- **160px Legibility Test:** Shrink the cover mentally (or literally) to **`160px` wide**. If the main headline or focal subject turns into noise, cut elements until it passes.
- **Max 2-3 Hero Words:** Never repeat the entire YouTube title on the thumbnail. Use a sharp visual hook (`ZERO SLOP.`, `100% CODE.`, `BUKAN PRESET.`).
- **One Dominant Anchor:** Pick 1 hero object, chart peak, or character close-up occupying `35% - 60%` of the frame. Leave `>= 30%` clean breathing room.
- **Contrast Floor:** Target **`>= 7:1`** contrast between headline ink and immediate background (`#F3EFE6` / `#141413` / `#E03124` or high-contrast dark/light split).
- **Platform Cover Crops:**
  - **YouTube `16:9`:** `1280x720` JPG/PNG (`< 2 MB`), keep text away from bottom-right timestamp badge (`160x64px`).
  - **Reels / TikTok / Shorts `9:16`:** `1080x1920`, keep all critical cover text inside the **centered `1080x1350` (`4:5`) / `1080x1080` (`1:1`) crop** so profile grid thumbnails never slice off words!
- **Banned Thumbnail Slop:** Shocked open-mouth faces with 4 glowing red arrows, 5+ floating badges/stickers, illegible full-page UI screenshots, or generic purple neon sparkles.

---

## 3. Platform Upload Metadata & Compliance (Full-AI / Hybrid Videos)

- **Altered or Synthetic Content Disclosure:** Enable the platform's synthetic-content label (YouTube / TikTok / Meta) whenever AI-generated visuals or audio could realistically be mistaken for real-world events, locations, or real people.
- **Honest Title & Thumbnail Alignment:** Ensure the title and cover frame reflect verified content inside the video (`FACTS.md`), with zero misleading clickbait claims.
- **Anti-Template Variation Across Episodes:** Vary opening hooks, chapter count, structure, and color-grade identity across uploads so your channel does not read like mass-produced automated templates.
