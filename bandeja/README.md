# Bandeja: trabajo para Gemini (web)

The owner has **Gemini 4 Neon and Hydrogen on the web** (gemini.google.com, institutional account, no usable API). Gemini can't run code or touch this PC, so it takes the work that is only **thinking and writing**. That saves Claude tokens and runs in parallel with renders:
- research facts with sources (it has Google Search);
- idea lists and first drafts of guiones that follow a channel's BIBLIA;
- retention critique of a script;
- translations and adaptations (EN/ES) and voice directions;
- titles, descriptions and hashtags;
- visual critique of a contact sheet (upload the image).

## Flow
1. An agent (Claude, or the channel's session) writes a brief in `para_gemini/AAAA-MM-DD_<canal>_<tema>.md`. The brief must be self-contained: the channel rules go inside it, plus the exact output format and the files to attach.
2. Someone pastes it into Gemini: the owner, or Claude by driving the owner's Chrome with permission. Attach the files the brief lists.
3. Gemini's full answer is saved as-is in `de_gemini/` with the same name. Also record the model used (Neon or Hydrogen) and the date.
4. An agent checks it before it enters a channel: sources open and say what is claimed, the format is right, and it follows the BIBLIA. The results go into the channel's files (`IDEAS.md`, `hechos.md`, guion…).
5. Mark the brief as done at the end of the file: `> Hecho: <fecha> · <qué se usó>`.

**Gemini's output is a draft, never final.** Facts are double-checked, especially for Health, where accuracy and safety come first.
