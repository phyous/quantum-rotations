# When does a qubit need a fifth pulse?

[Interactive explanation](https://phyous.github.io/quantum-rotations/) · [Paper (PDF)](https://phyous.github.io/quantum-rotations/paper.pdf) · [Download the research files](https://phyous.github.io/quantum-rotations/verification.zip)

We found short recipes for random qubit rotations that reproduce two key averages and cancel the leading effect of small calibration errors. When both angle and axis errors can vary by command and pulse position, quarter-turns need at most four pulses per sequence. With the other set of rotations we tested, some sequences need five.

The limits apply to weighted random sequences in the two specified gate sets and error models. They describe statistical averages across many runs. They do not guarantee a more accurate individual gate. Hardware testing remains open.

**Research draft · 29 December 2026**  
Philip Youssef and GPT 6.3 Astra (AI collaborator). The derivation and draft are AI-assisted. Independent review of the result and its novelty is pending.

## Check the work

- [Reproduction and review guide](research/README.md)
- [Paper source](research/paper/paper.tex) and [archived PDF](research/paper/paper.pdf)
- [Related research](https://arxiv.org/abs/1303.1411) — Bocharov, Gurevich and Svore on the V basis

The [download](https://phyous.github.io/quantum-rotations/verification.zip) contains the contents of the research directory. Run `shasum -a 256 -c SHA256SUMS` in the extracted folder to check the files before rebuilding.

## Website

[docs](docs) contains the static GitHub Pages site. To preview locally, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [localhost](http://127.0.0.1:8000/). The bundled [Newsreader and DM Sans fonts](docs/fonts) include their licenses.
