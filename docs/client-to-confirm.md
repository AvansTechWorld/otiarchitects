# Client to confirm

Nothing below was changed silently. Send this list with the site for approval.

1. **Legal name and "Ltd".** The site uses `Oti Architects` everywhere. `Oti Architects Ltd`
   appears only on legal, privacy and capability pages. Confirm the legal entity name.
2. **Logo lettering.** The wordmark reads `Oti Architects` in the supplied SVG lockups. If the
   capitals in the old artwork are a deliberate logotype, confirm, and we will keep them inside
   the artwork only.
3. **WhatsApp number.** Every WhatsApp link uses `+675 7686 0928`. Confirm this number has
   WhatsApp.
4. **Built values.** `Lae Biscuit Co. Factory, Lae` (PGK 65.0m), `Workers Mutual Centre`
   (PGK 8.0m) and the other values come from the previous site. All values are hidden until
   each client gives written consent (`valueConsent` in `content/projects.json`).
5. **Insurance.** The site says policies are current to February 2027. Supply the certificates
   and exact expiry dates.
6. **Names and spelling.** `Issac Lupari` (Isaac?), `Koroboro International School` (suburb is
   `Korobosea`), `Daru Judge's Residence` (Judge's or Judges'?).
7. **Project values and dates not confirmed by a document.** Carried over from the previous
   site and not re-checked.
8. **Two Lae Biscuit projects.** Renamed to `Lae Biscuit Co. Factory, Lae` (2010) and
   `Lae Biscuit Co. Factory, Gerehu` (1995) so they cannot be read as one project. Confirm.
9. **`Lae Central Complex, 1987`.** It predates the firm. The timeline credits it to Alama Oti as
   design architect, not to the firm. Keep or remove?
10. **Registration numbers.** C17-007 (practice) and 044 (Alama Oti) are printed. Confirm they
    are current and may be public.
11. **Tok Pisin.** The line `Kam toktok wantaim mipela. Come and talk with us.` is kept in the
    footer with `lang="tpi"`. Confirm the wording and spelling with a Tok Pisin speaker before
    any further Tok Pisin copy is added.
12. **Street address.** Only the postal address (`P.O. Box 4536, Boroko, NCD`) is shown. Supply
    a street address if one should be published.
13. **Reply time.** The site says `We reply by phone or email.` Supply a reply-time wording if
    the firm wants one.
14. **Domain and email.** The site is hosted on GitHub Pages under a developer account with a
    Gmail address. Recommend a custom domain, domain email, and the repository under an
    organisation Oti Architects controls.
15. **Fee ranges.** No ranges are published. If indicative ranges are wanted, fill
    `content/fees.json` and set `"published": true`.
16. **Careers page.** It lists no attachment or graduate places. Confirm the wording, the
    application address and whether a place should be listed.
17. **Insight notes.** Six notes are published: the three original notes plus "Building for the wet season in Port Moresby", "Building in Lae's rainforest climate" and "Building on Daru's low coast". Publish and review dates come from `content/insights.json` (15 December 2026). Confirm the wording, or supply notes written by the firm.
18. **Drawings and 3D models.** The home scene uses generic illustrative massing labelled
    "Illustrative model", not any project's design. Supply real drawings or glTF models if the
    client wants its own buildings shown. Compress to under 1.5 MB total with Draco or meshopt
    and lazy-load after first paint.

18. **Sound.** The home film has an optional Sound toggle in the Display menu, off by default. The
    three loops are short synthesised soundscapes (wind and cicadas, rain on roofing, tide and
    birds), not field recordings, one per place, Opus in Ogg, 41 to 52 KB each. Confirm whether
    the client wants sound at all, and whether real recordings are preferred. If not wanted,
    hide the button in `core.py`.
19. **Climate figures.** Figures in `content/climate.json` are indicative and were checked
    against the sources in `docs/climate-sources.md` on 15 December 2026. The brief asks for a
    further re-check against the PNG National Weather Service and FAO records; the firm or its
    engineer should confirm the figures, and Daru tide and flood levels remain site specific.
20. **The film and the illustrative model.** The home film uses one generic building labelled
    "Illustrative model, not a specific project" for Port Moresby, Lae and Daru. Confirm whether
    real drawings or models can replace it, and whether the client is happy with the dry to wet
    monsoon turn in the Port Moresby chapter.
