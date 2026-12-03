# ⬛ HiveMind Predictor ⬛

<div align="center">

<img src="./static/image/hivemindlogo.png" alt="HiveMind Predictor Logo" width="60%" />

<br/>

*Brought to you by **[Corax CoLAB](https://coraxcolab.com)** · Engineered by **[Pelle](https://github.com/PelleNybe)***

[![GitHub Release](https://img.shields.io/github/v/release/PelleNybe/Hivemind-Predictor?style=for-the-badge&color=black&labelColor=gray)](https://github.com/PelleNybe/Hivemind-Predictor/releases)
[![GitHub Stars](https://img.shields.io/github/stars/PelleNybe/Hivemind-Predictor?style=for-the-badge&color=black&labelColor=gray)](https://github.com/PelleNybe/Hivemind-Predictor/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/PelleNybe/Hivemind-Predictor?style=for-the-badge&color=black&labelColor=gray)](https://github.com/PelleNybe/Hivemind-Predictor/network)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-black?style=for-the-badge&labelColor=gray)](./LICENSE)
[![Creator](https://img.shields.io/badge/Developer-Pelle-black?style=for-the-badge&logo=github&logoColor=white)](https://github.com/PelleNybe)
[![Buy Me a Coffee](https://img.shields.io/badge/Sponsor-Buy_Me_a_Coffee-black?style=for-the-badge&logo=buy-me-a-coffee&logoColor=white)](https://buymeacoffee.com/pellenybe)

<a href="https://coraxcolab.com">
  <img src="https://readme-typing-svg.demolab.com?font=Space+Grotesk&weight=600&size=22&pause=1000&color=000000&center=true&vCenter=true&width=600&lines=A+Universal+Swarm+Intelligence+Engine;Predict+Anything+with+Multi-Agent+AI;Rehearse+the+Future+in+a+Digital+Sandbox" alt="Typing SVG" />
</a>

</div>

---

## ⚲ Overview & Introduction

**HiveMind Predictor** is a multi-agent artificial intelligence engine for simulating and forecasting complex social, market, and policy outcomes. It ingests real-world seed data—such as news, reports, financial trends, or draft legislation—and constructs an interactive parallel digital sandbox.

Inside this environment, autonomous entities with distinct personas, behavioral rules, and persistent graph memories interact across simulated platforms, allowing you to inject variables dynamically and observe emergent outcomes before they happen in reality.

> **"Test out tomorrow in a virtual environment, securing the best strategies through endless repetitions."**

---

## ✦ Primary Capabilities

<details open>
<summary><b>▼ Expand Capabilities (Click to Toggle)</b></summary>
<br>

- **⚑ Immersive Interactions:** Engage directly with any entity in the virtual world, and consult the ReportAgent to gain deep analytical perspectives.
- **⚑ Complex Simulations:** Dynamic temporal adjustments to memory, dual-platform running, and automated evaluation of predictive parameters.
- **⚑ Environment & Graph Configuration:** Building individual and group memories along with smart data extraction leveraging GraphRAG.
- **⚑ Hardware Usage Tracking:** Monitor Network, Memory, and CPU metrics live as you run demanding agent simulations.
- **⚑ Dynamic Event Timeline:** Observe and map out every incident across the virtual space as time progresses.
- **⚑ Sophisticated D3.js Charts:** Display metrics and knowledge graphs via interactive D3.js visualizations in a clean monochromatic aesthetic.
- **⚑ Interchangeable LLMs:** Easily alternate between local engines (Ollama) and cloud providers (OpenAI, Anthropic, Groq, Mistral, Cohere, Together, OpenRouter) directly from the interface.

</details>

---

## ◩ Gallery & Showcases

<div align="center">

<p align="center">
  <img src="./static/image/screenshot_home.png" alt="HiveMind Predictor Home Interface" width="90%" />
</p>
<p align="center">
  <i>Illustration 1. HiveMind Predictor landing interface and scenario initialization</i>
</p>

<p align="center">
  <img src="./static/image/screenshot_simulation.png" alt="HiveMind Predictor Simulation Dashboard" width="90%" />
</p>
<p align="center">
  <i>Illustration 2. Live multi-agent simulation and analytics dashboard</i>
</p>

<p align="center">
  <img src="./static/image/screenshot_report.png" alt="HiveMind Predictor Analytical Report" width="90%" />
</p>
<p align="center">
  <i>Illustration 3. Post-simulation forecasting report and agent insights</i>
</p>

</div>

---

## ⚙ System Blueprint

```mermaid
graph TD;
    A[Raw Seed Data] -->|GraphRAG Integration| B(Knowledge Graph Construction)
    B -->|Data Extraction| C(Initializing Environment)
    C -->|Personas & Agents| D{Dual-Engine Simulation}
    D -->|Real-Time Tracking| E[Dynamic Timeline]
    D -->|Extensive Analytics| F[D3.js Renderings]
    D -->|Actionable Insights| G(Reporting Engine)
    G --> H[Profound Interactions]

    classDef default fill:#fff,stroke:#000,stroke-width:2px,color:#000;
    class A,B,C,D,E,F,G,H default;
```

---

## ❖ How to Run

<details>
<summary><b>▶ Method A: Docker Execution</b></summary>
<br>

```bash
cp .env.example .env
# Edit .env and set your API keys
docker compose up -d
```

*By default, Docker Compose builds the production multi-stage image (Nginx + Gunicorn) and reads `.env` from the repository root, exposing the web interface on port `8080` (reverse-proxying `/api` and `/socket.io`) and the backend directly on port `5001`. For public deployments, set `CORS_ORIGINS` and `APP_ACCESS_TOKEN` in `.env`.*

</details>

<details open>
<summary><b>▶ Method B: Run from Source (Recommended)</b></summary>
<br>

#### Requirements

| Tool | Version Requirement | Purpose |
|---|---|---|
| **Python** | 3.11+ (3.12 recommended) | Runs the Flask/SocketIO backend server |
| **uv** | Latest (0.10+) | Manages Python dependencies |
| **Node.js** | 22 or newer (24 recommended) | Runs the Vue 3 / Vite frontend |

#### Installation & Startup

```bash
# 1. Configure environment variables
cp .env.example .env

# 2. Install frontend and backend dependencies
npm run setup:all

# 3. Launch both frontend and backend in development mode
npm run dev
```

> **Configuration Notes:** The web interface runs at `http://localhost:5173` and the backend API runs at `http://localhost:5001`. Update `.env` with your `ZEP_API_KEY`, `LLM_BASE_URL`, and `LLM_API_KEY` (or configure local Ollama). When the backend development server starts, it uses `allow_unsafe_werkzeug=True` to enable local WebSockets.

</details>

---

## 🛡️ Security & Architecture Highlights

- **CORS Protection:** Restricts Cross-Origin Resource Sharing to explicitly configured allowed origins.
- **Database Resource Management:** Ensures SQLite connections are deterministically closed in `finally` blocks to prevent handle leaks.
- **XSS Mitigation:** Frontend Vue components sanitize rendered HTML dynamically using `DOMPurify.sanitize()`.
- **Path Traversal Prevention:** File uploads and IDs are validated and sanitized with `werkzeug.utils.secure_filename()`.
- **Performance Optimization:** Uses Vue `shallowRef`/`triggerRef`, cached DOM measurements, concurrent backend I/O via `ThreadPoolExecutor`, and localized caching for LLM-intensive analytics.

---

## ☕ Support the Project

If **HiveMind Predictor** helps your research, product, or workflow, consider supporting ongoing open-source development:

<div align="center">

[![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-pellenybe-black?style=for-the-badge&logo=buy-me-a-coffee&logoColor=white)](https://buymeacoffee.com/pellenybe)

</div>

---

## ✆ About the Developer & Company

### ♟️ Pelle (Pelle Nyberg)

Developed by **[Pelle](https://github.com/PelleNybe)**, software engineer focused on large language models, agentic workflows, and complex systemic simulations.

[![GitHub](https://img.shields.io/badge/GitHub-PelleNybe-black?style=for-the-badge&logo=github&logoColor=white)](https://github.com/PelleNybe)
[![Sponsor](https://img.shields.io/badge/Sponsor-Buy_Me_a_Coffee-black?style=for-the-badge&logo=buy-me-a-coffee&logoColor=white)](https://buymeacoffee.com/pellenybe)

### 🏢 Corax CoLAB

**HiveMind Predictor** is brought to you by **[Corax CoLAB](https://coraxcolab.com)** — a research and development laboratory exploring the intersection of AI, multi-agent systems, and data visualization.

<div align="center">

[![Visit Corax CoLAB](https://img.shields.io/badge/Corax_CoLAB-coraxcolab.com-black?style=for-the-badge&logo=web&logoColor=white)](https://coraxcolab.com)

<br>
<p><i>Constructing tomorrow by forecasting the unknown.</i></p>
</div>

---

## ⚖️ License

This project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)** — see the [LICENSE](./LICENSE) file for full details.

## Acknowledgments

This project builds upon the following open-source frameworks:
- [CAMEL-AI](https://github.com/camel-ai/camel) (OASIS engine for multi-agent social simulation)
- [Zep](https://github.com/getzep/zep) (Knowledge Graph and long-term agent memory)
