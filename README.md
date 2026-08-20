# 🧠 AdaptiveEdCoach

> **AI-Assisted Diagnostic & Personalized Remediation Engine for K-12 / Competitive Exam Prep**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)
![Gemini API](https://img.shields.io/badge/AI-Gemini%20API-orange?logo=google)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Prototype-yellow)

AdaptiveEdCoach analyzes student assessment data to pinpoint **granular concept gaps** (mapped to Bloom's Taxonomy), then generates **personalized, scaffolded remediation pathways** and **teacher-facing mastery reports** using LLM prompt workflows.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     AdaptiveEdCoach Pipeline                    │
└─────────────────────────────────────────────────────────────────┘

  📥 INPUT                  🔍 ANALYSIS               🤖 GENERATION
  ─────────────             ──────────────            ─────────────
  Student Test       →      Concept Deficit    →      Prompt Engine
  Response Logs             Identification            (Gemini / GPT)
  (JSON / CSV)              (Bloom's Levels)           │
                            + SQLite Storage           ▼
                                              📤 OUTPUT
                                              ──────────
                                              ┌────────────────────┐
                                              │ Remediation        │
                                              │ Worksheet (PDF/MD) │
                                              ├────────────────────┤
                                              │ Teacher Mastery    │
                                              │ Report (JSON/HTML) │
                                              └────────────────────┘
```

### Detailed Flow (Mermaid)

```mermaid
flowchart TD
    A["📥 Learner Test Input\n(JSON assessment log)"] --> B["🔍 Concept Deficit Identifier\nanalyzer.py"]
    B --> C["🗃️ SQLite\nGap Storage & History"]
    C --> D["🤖 Prompt Engine\nprompt_engine.py"]
    D --> E{"LLM Provider"}
    E -->|Gemini API| F["📝 Remediation Worksheet"]
    E -->|OpenAI API| F
    F --> G["📊 Teacher Mastery Report\n(JSON + HTML)"]
    F --> H["🎯 Personalized Practice\nPathway for Student"]
```

---

## ✨ Key Features

| Feature | Description |
|---|---|
| **Bloom's Gap Detection** | Maps each wrong answer to a specific cognitive level (Remember → Create) |
| **LLM-Powered Remediation** | Generates scaffolded explanations, analogies, and practice problems |
| **Teacher Dashboard Export** | Class-level mastery heatmaps in JSON/HTML |
| **Multi-Provider Support** | Works with Google Gemini API and OpenAI API |
| **Offline Mode** | Runs fully on SQLite — no cloud DB required |

---

## 📂 Project Structure

```
AdaptiveEdCoach/
├── src/
│   ├── analyzer.py          # Parses assessment logs → concept gaps
│   ├── prompt_engine.py     # Builds LLM prompts → remediation content
│   ├── report_generator.py  # Formats teacher-facing mastery reports
│   └── main.py              # CLI entry point
├── samples/
│   ├── sample_input.json    # Example student assessment log
│   └── sample_output.json   # Example remediation plan output
├── docs/
│   └── architecture.md      # Extended architecture documentation
├── requirements.txt
└── README.md
```

---

## 📥 Sample Input (`samples/sample_input.json`)

```json
{
  "student_id": "S1042",
  "student_name": "Priya Sharma",
  "subject": "Mathematics",
  "topic": "Quadratic Equations",
  "assessment_date": "2026-08-15",
  "responses": [
    {
      "question_id": "Q01",
      "bloom_level": "Remember",
      "concept": "Standard form of quadratic equation",
      "correct": true,
      "time_spent_sec": 12
    },
    {
      "question_id": "Q02",
      "bloom_level": "Understand",
      "concept": "Identifying coefficients a, b, c",
      "correct": true,
      "time_spent_sec": 18
    },
    {
      "question_id": "Q03",
      "bloom_level": "Apply",
      "concept": "Using quadratic formula",
      "correct": false,
      "time_spent_sec": 95,
      "student_answer": "x = (-b ± √b²-4ac) / a",
      "correct_answer": "x = (-b ± √(b²-4ac)) / 2a"
    },
    {
      "question_id": "Q04",
      "bloom_level": "Analyze",
      "concept": "Discriminant interpretation (D < 0)",
      "correct": false,
      "time_spent_sec": 120,
      "student_answer": "two real roots",
      "correct_answer": "no real roots (complex conjugate pair)"
    },
    {
      "question_id": "Q05",
      "bloom_level": "Evaluate",
      "concept": "Choosing optimal solution method",
      "correct": false,
      "time_spent_sec": 145
    }
  ]
}
```

---

## 📤 Sample Output (`samples/sample_output.json`)

```json
{
  "student_id": "S1042",
  "generated_at": "2026-08-15T14:32:00Z",
  "overall_mastery": "Emerging (40%)",
  "concept_gaps": [
    {
      "bloom_level": "Apply",
      "concept": "Using quadratic formula",
      "severity": "High",
      "root_cause": "Missing division by 2a — denominator error pattern",
      "remediation_type": "Worked Example + Analogical Scaffolding"
    },
    {
      "bloom_level": "Analyze",
      "concept": "Discriminant interpretation",
      "severity": "High",
      "root_cause": "Confusion between D>0, D=0, D<0 case outcomes",
      "remediation_type": "Concept Map + Diagnostic Question Set"
    }
  ],
  "remediation_plan": {
    "step_1": {
      "activity": "Worked example: Derive the quadratic formula from ax²+bx+c=0 step-by-step",
      "resource_type": "Scaffolded worksheet",
      "estimated_time": "20 min"
    },
    "step_2": {
      "activity": "Discriminant decision tree: Given D, classify root type",
      "resource_type": "Visual concept map + 5 practice questions",
      "estimated_time": "15 min"
    },
    "step_3": {
      "activity": "Re-assessment on Q03 & Q04 variants",
      "resource_type": "Diagnostic quiz (3 questions)",
      "estimated_time": "10 min"
    }
  },
  "teacher_report": {
    "flag_for_review": true,
    "recommended_intervention": "One-on-one session on discriminant concept before next class test"
  }
}
```

---

## 🚀 Getting Started

```bash
git clone https://github.com/ManishBhatta7/AdaptiveEdCoach.git
cd AdaptiveEdCoach
pip install -r requirements.txt
export GEMINI_API_KEY="your_key_here"
python src/main.py --input samples/sample_input.json --output output/
```

---

## 📊 Roadmap

- [x] Core architecture design & data schema
- [x] Sample input/output data
- [ ] `analyzer.py` — concept gap detection logic
- [ ] `prompt_engine.py` — Gemini API integration
- [ ] Teacher dashboard HTML export
- [ ] Batch processing for full class
- [ ] Streamlit web UI

---

## 👨‍💻 Author

**Manish Bhatta** — Technical Learning Designer & CS Curriculum Architect  
📧 manishbhatta2013@gmail.com | 💼 [LinkedIn](https://www.linkedin.com/in/manishbhatta)

---

## 📄 License

MIT License
