# KVF RSS-kontrol

Separat kontrolprojekt for 25 KVF RSS-feeds. Berører ikke Leitisstein-appen.

1. Opret et nyt GitHub-repository, fx `kvf-rss-kontrol`.
2. Upload `feeds.csv`, `count_feeds.py`, `README.md` og `.github/workflows/count.yml` med mappestrukturen bevaret.
3. Vælg **Actions → Tæl KVF RSS-feeds → Run workflow**.
4. Åbn kørslen, og download artefakten **kvf-rss-resultater**.
5. CSV-filen viser antal RSS-items, antal med `enclosure`-lydlink og ældste/nyeste dato.

**Bemærk:** Antal er antal elementer i hvert feed, ikke nødvendigvis alle historiske udsendelser. Et `enclosure`-link er ikke bevis for, at afspilning fungerer. Hvis et feed fejler, vises det som FEJL, ikke nul.
