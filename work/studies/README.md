# Studies

Evidence-backed examinations of the repository, running system, architecture, tooling,
or development approach at a specific point in time.

A study gathers evidence, records findings, and may produce decisions, recommendations,
backlog items, or follow-up work. Studies do not require a fixed structure, but every
conclusion must be traceable to documented evidence.
Keep diagrams in readable plain-text form (Unicode characters are allowed when they improve clarity).

Each study has its own folder under `work/studies/`. The folder `README.md` is the
authoritative record.
`summary.md` file captures the key findings and conclusions of the study in a concise and understandable manner.
`open-questions.md` file captures the questions in simple words that need to be answered.
Questions are listed with provided context, recommendations and why they are important.
`plan.md` file captures the proposed approach to address the open questions and achieve the study's objectives.
In this stage the plan is not defined in detail; it serves as a high-level guide to address the open questions and achieve the study's objectives.

```text
studies/
├── README.md
├── <study-topic>/
│   ├── README.md
│   ├── summary.md
│   ├── open-questions.md
│   ├── plan.md
│   ├── evidence/
│   └── ...
└── ...
```