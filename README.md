# Aldonia Hangul 26

A phonetic QWERTY-based Korean keyboard designed by **Aldonia** (2026). Direct Hangul composition, not dictionary-based romanization. This repository contains a Keyman source preview (1.1.0) and the original browser prototype.

![Original Hangul and Y layers](assets/ald-hangul26-layout.png)

## Keyboard

| Q | W | E | R | T | Y | U | I | O | P |
|---|---|---|---|---|---|---|---|---|---|
| ㄲ | ㅡ | ㅓ | ㄸ | ㅌ | Y | ㅜ | ㅣ | ㅗ | ㅍ |

| A | S | D | F | G | H | J | K | L |
|---|---|---|---|---|---|---|---|---|
| ㅏ | ㅅ | ㄷ | ㅃ | ㄱ | ㅎ | ㅈ | ㅋ | ㄹ |

| Z | X | C | V | B | N | M |
|---|---|---|---|---|---|---|
| ㅉ | ㅆ | ㅊ | ㅇ | ㅂ | ㄴ | ㅁ |

**19 consonant keys + 6 vowel keys + 1 one-shot Y modifier.**

- Y+A/E/O/U produces ㅑ/ㅕ/ㅛ/ㅠ, then returns to the base layer. Another Y cancels; consonants, I, W and symbols leave Y armed.
- AI/EI/YAI/YEI produce ㅐ/ㅔ/ㅒ/ㅖ. OA/OAI/OI/UE/UEI/UI/WI produce ㅘ/ㅙ/ㅚ/ㅝ/ㅞ/ㅟ/ㅢ.
- All 27 non-empty modern finals, including the 11 clusters, are supported. Subsequent vowels resyllabify the final as in the original prototype.
- Backspace removes one input unit while the Keyman context is retained, including undoing a split final. Existing text without composition markers uses the host application's normal Backspace behavior.
- Physical Caps Lock **on selects English lowercase**; Shift + letter gives uppercase. Caps Lock off selects Hangul. Shift + letter in Korean mode retains Hangul. US digits and all 11 unshifted/shifted punctuation pairs work in both modes.
- Touch ABC / 한글 switches language. Shift exposes the shifted US symbols (and uppercase letters in English mode). Y changes four vowel keycaps on the touch keyboard only.
- Hardware Caps Lock itself is a reserved Keyman virtual key, so pending Y is reset on the next English letter, not on the Caps Lock event alone. Touch language switching resets Y immediately.

## Try the browser prototype

Open `index.html` (enhanced browser prototype) or `web/original.html` (original tested prototype). Neither requires an internet connection. GitHub Pages can serve the enhanced prototype from the repository root. This is independent of Keyman and does not install a system input method.

## Build the actual Keyman package

**Status:** Keyman source preview, not an official release. The official Keyman compiler was unavailable in the creation environment. A `.kmp` is produced only after a successful build. Device-level behavior must still be verified.

Install Node.js 20+ and the official compiler (or install Keyman Developer on Windows):

```sh
npm install -g @keymanapp/kmc@18
```

From this directory on macOS/Linux/WSL:

```sh
bash build.sh
```

On Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

The output is `build/ald_hangul26.kmp`, plus `.kmx` (desktop), `.js` (mobile/web) and `.kvk` (desktop on-screen keyboard). Open the `.kmp` in Keyman; on Android/iOS use Keyman's package installation menu. A static desktop OSK shows the base map and Shift punctuation; its Y labels are not dynamically updated.

### GitHub Actions (no local compiler needed)

1. Create a GitHub repository and upload/push the contents of this directory, including `.github/workflows/build.yml`.
2. Open **Actions → Build Hangul 26 Keyman → Run workflow** (a push also triggers the workflow).
3. If the build succeeds, download the `ald-hangul26-keyman` artifact from the run summary and extract the `.kmp`.
4. If it fails, inspect the compiler log. No installable package should be claimed until the workflow passes.

## Testing

```sh
python3 tools/generate.py
python3 tests/test_rules.py
```

The test runner reads the generated KMN statements and emulates this restricted subset of Keyman rules. It checks all 11,172 modern syllables, targeted examples, 35,000 random key events against the original replay algorithm, English and US symbols, and touch-layer key IDs. It is **not** the official compiler, nor a test of Android/iOS/Windows application integration. See `tests/TEST-RESULTS.txt` and `tests/DEVICE-CHECKLIST.md`.

## Files

- `source/ald_hangul26.kmn`: Keyman rules (generated, UTF-8).
- `source/ald_hangul26.keyman-touch-layout`: phone/tablet layouts (five layers).
- `source/ald_hangul26.kvks`: static desktop on-screen keyboard.
- `source/ald_hangul26.kps`: package metadata, Korean language tag `ko`.
- `tools/generate.py`: deterministic rule/layout generator.
- `tests/test_rules.py`: independent regression interpreter and test suite.
- `index.html`: enhanced offline browser preview.
- `web/original.html`, `assets/`: original prototype and vector/raster diagrams.

## References and authorship

- Design: Aldonia (2026). Original layout and interaction specification retained.
- Keyman implementation: generated from the original design for Aldonia.
- [Keyman language reference](https://help.keyman.com/developer/language/reference/)
- [Keyman compiler documentation](https://help.keyman.com/developer/current-version/reference/kmc/cli/get-started)

No open-source license has been selected in this preview. The author may choose one before public distribution or submission to the official Keyman repository.
