# Changelog

All notable changes to **HiveMind Predictor** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- **Backend Dependencies**: Upgraded Python dependencies (`flask 3.1.3`, `flask-cors 6.0.5`, `flask-socketio 5.7.2`, `openai 3.60.0`, `zep-cloud 3.30.0`, `pymupdf 2.2`, `pydantic 2.14.4`, `psutil 7.2.2`, `pytest 9.2.0`, `pytest-asyncio 1.5.0`, `pytest-cov 7.1.0`) and synced `pyproject.toml`, `requirements.txt`, and `uv.lock`.
- **PyMuPDF 2.x Migration**: Updated `backend/app/utils/file_parser.py` from deprecated `import fitz` to `import pymupdf`.
- **Frontend & Root Dependencies**: Upgraded `vue 3.5.46`, `vue-router 5.5.3`, `axios 1.21.1`, `d3 7.9.2`, `dompurify 3.5.0`, `marked 18.3.0`, `vite 8.4.0`, `vitest 5.1.2`, `eslint 10.16.0`, `prettier 3.10.1`, `jsdom 31.0.1`, `@vue/test-utils 2.6.0`, and `concurrently 10.0.7`; removed unused JSX plugins and standardized on `npm` lockfiles.
- **Security**: Added npm `overrides` for `glob` (`^14.0.6`) and `minimatch` (`^11.0.9`) to resolve 5 moderate transitive advisories (0 `npm audit` vulnerabilities).
- **CI & Docker**: Added `.github/dependabot.yml`, updated `Dockerfile` to Python 3.12 / Node 22 / uv 0.10.4, and aligned CI workflows to enforce tests, lint, and production builds.

## [1.0.0] - 2026-11-27

### Added
- **Multi-Agent Swarm Simulation Engine**: Dual-platform (Twitter/Reddit) social dynamics simulation powered by CAMEL-OASIS and Zep Knowledge Graph memory.
- **GraphRAG & Ontology Pipeline**: Automated extraction of entities, relationships, and personas from seed documents (PDF, Markdown, TXT).
- **Interactive Forecasting GUI**: Vue 3 + D3.js monochromatic dashboard featuring real-time simulation monitoring, forensic scrubber, temporal timeline, sentiment analytics, KOL injection, scenario templates, and live system resource monitoring.
- **ReACT Report Agent**: Post-simulation analytical reporting and interactive entity interviews.
- **Multi-Provider LLM Support**: Configurable support for OpenAI, Anthropic, Groq, Mistral, Cohere, Together, OpenRouter, and local Ollama instances.
- **Container & CI/CD Support**: Dockerfile, Docker Compose setup, GitHub Actions CI pipelines, and automated GitHub Release workflow.
- **Open-Source Licensing**: Distributed under the GNU Affero General Public License v3.0 (AGPL-3.0).
