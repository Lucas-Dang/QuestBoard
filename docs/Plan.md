1.	Gantt (Mermaid)
gantt
    title Questboard V1 – 60 Calendar Day Plan (CLI, Offline, Python + SQLite)
    dateFormat  YYYY-MM-DD
    excludes    weekends

    section Phase 1 — Foundations (CLI-first)
    VSCode setup, venv, repo, Typer skeleton                     :done, p1a, 2025-08-18, 1d
    SQLite schema (tasks, progress_log, wallet)                   :p1b, after p1a, 2d
    Safety guard (block outbound; whitelist localhost)            :p1c, after p1a, 1d
    **Milestone: CLI baseline ready**                             :milestone, m1, after p1c, 0d

    section Phase 2 — Core CLI Commands
    add, list, history                                           :p2a, after m1, 3d
    today (cap=3) + override logging                              :p2b, after p2a, 3d
    do, snooze, fail (state + logging)                            :p2c, after p2b, 4d
    **Milestone: Core flows usable**                              :milestone, m2, after p2c, 0d

    section Phase 3 — Game Rules (MVP)
    XP/coins functions + difficulty levels                        :p3a, after m2, 3d
    Anti-grind (≤10m limits; <5m = 0 XP)                          :p3b, after p3a, 2d
    **Milestone: Reward math in place**                           :milestone, m3, after p3b, 0d

    section Phase 4 — Persistence & Wallet
    progress_log writes + wallet balance                          :p4a, after m3, 2d
    seed/demo data scripts                                        :p4b, after p4a, 2d
    **Milestone: Data flows verified**                            :milestone, m4, after p4b, 0d

    section Phase 5 — Tests & Tooling
    pytest setup; unit tests for CLI & math                       :p5a, after m4, 3d
    socket whitelist test (connect/connect_ex)                    :p5b, after p5a, 2d
    **Milestone: Test suite green**                               :milestone, m5, after p5b, 0d

    section Phase 6 — Packaging & Docs
    README quick-start + examples                                 :p6a, after m5, 1d
    Dockerfile (SQLite/SQLCipher support)                         :p6b, after p6a, 2d
    **Milestone: Packaged CLI**                                   :milestone, m6, after p6b, 0d

    section Phase 7 — Local LLM (optional, toggleable)
    Loopback only integration points (no sockets to net)          :p7a, after m6, 2d
    **Milestone: LLM hook toggleable**                            :milestone, m7, after p7a, 0d

    section Phase 8 — Hardening & Verification
    Acceptance script (offline, cap rules, logs)                  :p8a, after m7, 3d
    Polish + refactor + backlog triage                            :p8b, after p8a, 4d
    Final manual QA & release note                                :p8c, after p8b, 0d
    **Milestone: V1 Accepted**                                    :milestone, m8, after p8c, 0d
2.	High-Level Overview (≤ 300 words)
Persona & Tools
Non-coder in VSCode, Python 3.11+, Typer CLI, SQLite. Everything offline. Localhost-only LLM hooks are optional and toggleable.
Phases
1.	Foundations: Create venv and Typer CLI; add SQLite schema (tasks, progress_log, wallet); implement safety guard to block outbound sockets while allowing localhost (handle both connect and connect_ex).
2.	Core CLI: Implement add, list, history; then today with hard cap=3 and explicit override logging; then do, snooze, fail to update state and write logs (cap rule aligns with MVP and prior spec). 
3.	Game Rules: Add XP/coins formulas with difficulty and simple anti-grind: <5m = 0 XP, limit tiny tasks (≤10m) per day. Base types and multipliers originate from the MVP ruleset. 
4.	Persistence & Wallet: Ensure every action writes progress_log and updates wallet. 
5.	Tests & Tooling: Set up pytest; add unit tests for cap logic, XP/coins math, and the socket whitelist (localhost only). 
6.	Packaging & Docs: Expand README with quick start and examples; add Dockerfile including SQLite/SQLCipher support (still offline).
7.	Local LLM (optional): Provide loopback-only integration points for a local runner; keep features toggleable; fall back to rules-only when off. 
8.	Hardening & Verification: Add an acceptance script to verify offline mode, cap=3 unless override (logged), and data flows.
How to run (VSCode Terminal)
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py --help
pytest -q
Success checks (acceptance)
Offline only; today never >3 unless override logged; XP/coins + anti-grind behave as specified; logs written; wallet updates; socket whitelist test passes; optional LLM hooks work locally/toggleable. 

