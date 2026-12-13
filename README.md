# REM · Robot Embodiment World

[Open the catalog](https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/) · [Compare models](https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/compare/) · [Reading guide](https://chenxuh-autobot.github.io/REM-Robot_Embodiment_World/about/)

A bilingual reference for robotics researchers and engineers. Browse 74 hardware platforms and 185 configurations across seven categories. Search in English or Chinese, save platforms in the browser, compare up to four configurations and export cited specifications as CSV.

The default language is English. Use **中文** to switch languages. English translations are machine-assisted. Check original publications for test conditions, firmware requirements and exact wording.

## Local preview

Use Python 3.10 or newer. The build has no third-party dependencies.

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m http.server 8000 --directory docs
```

Open [the local site](http://localhost:8000/). GitHub Pages publishes the generated `docs` directory on pushes to main.

[Data conventions](data/README.md) · [December 2026 review](research/verification-2026-12-13.json) · [Report a correction](https://github.com/chenxuh-autobot/REM-Robot_Embodiment_World/issues)

Product images belong to their respective owners. The site includes Geist under the SIL Open Font License and Lucide icons under the terms in [the icon license](docs/assets/lucide-license.txt).
