# Ultra Trail Alegria 2026 results

**Live page:** https://honeyhanny.github.io/uta-2026-results/

Unofficial summary of finishers and runners with no finish time for Ultra Trail Alegria (8, 15, 30 and 50 km), Sunday 29 November 2026.

Source: https://racetechph.com/uploadedresult/ultra-trail-alegria-2026 (copied 4 Dec 2026, rechecked in part 5 Dec 2026).

## Files
- `data.txt`: results transcribed from the source (`bib,time,name`; time `00:00:00.00` = no recorded finish time)
- `template.html`: page template
- `build.py`: parses `data.txt`, runs consistency checks, fills the template
- `index.html`: generated page (served by GitHub Pages)

## Build
```
python3 build.py
```

## Notes
- Reading `00:00:00.00` as DNF is an inference; some may be DNS.
- 107 bib-only placeholder rows are excluded (inferred unused bibs).
- Positions and gaps are calculated here and are not official ranks.

## License
The code (`build.py`, `template.html`) is MIT licensed, see `LICENSE`.
The results in `data.txt` come from RaceTech PH and the event organizers. They are not covered by this license and remain theirs.
