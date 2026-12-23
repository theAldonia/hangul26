# Real Keyman acceptance tests (pending)

- [ ] Compile KMN and KPS using official kmc; inspect warnings.
- [ ] Install the resulting KMP on Android and desktop.
- [ ] Type `vannyevhaseivyo` → 안녕하세요, `hangwl` → 한글.
- [ ] Tap Y, check A/E/O/U change to ㅑ/ㅕ/ㅛ/ㅠ; tap consonant, I or W and verify Y remains armed.
- [ ] Tap A after Y; verify return to normal; YAI → ㅒ and YEI → ㅖ.
- [ ] Type `gaga` → 가가; Backspace → 각; again → 가; again → ㄱ; again → empty.
- [ ] Type `valga` → 알가; Backspace → 앍; again → 알.
- [ ] Check the physical Caps Lock on/off behavior and Shift+letter cases; Caps Lock alone may not clear pending Y until English is typed.
- [ ] Check ABC/한글 mode switches on touch; check keyboard labels and symbol shift returns.
- [ ] Type 1234567890 and !@#$%^&*(); check every US punctuation pair including quotes and backslash.
- [ ] Test space, Return, cursor changes, selection replacement, app switching and Backspace in several applications; host apps may discard Keyman deadkey context.
- [ ] Check phone and tablet layout sizes and language menu.
