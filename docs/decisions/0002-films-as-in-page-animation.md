# 2. Make the films in-page animations, not video files

Date: 11 December 2026. Status: accepted.

## Context
Short films help people who prefer to watch. Video files are heavy in a repository, need re-rendering for every wording change, and need separate captions.

## Decision
Each film is a sequence of captioned scenes drawn from data in `index.html`. Films never play on their own, can be stepped through, and include the full text. Rendered video copies, if wanted, are kept outside the repository.

## Consequences
Changing a film is a text edit. The words in a film are checked by the same page checks as the rest of the guide.
