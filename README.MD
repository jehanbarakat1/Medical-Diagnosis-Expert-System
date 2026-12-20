```markdown
# Smart Health Symptom Checker / Medical Diagnosis Expert System

An educational Python project combining a **Tkinter GUI symptom checker** with an **Experta rule-based CLI expert system**. It compares user-reported symptoms against 14 reference condition profiles using a weighted similarity index and provides structured, explainable informational reports.

> **⚠️ Medical Disclaimer**
> This project is for **educational and portfolio purposes only**. It is **not** a medical device, does **not** provide a diagnosis, and must **not** replace a licensed healthcare professional. The condition profiles are reference patterns and have not been clinically validated. Always seek professional medical advice for health concerns.

---

## Features

### 1. Tkinter GUI (`interface.py`) — Recommended Entry Point
- **Zero external dependencies** (uses only Python standard library: `tkinter`, `dataclasses`, `logging`).
- 13 grouped symptoms with `Not sure / No / Mild / Severe` or `Yes` inputs.
- Live progress bar and answered/positive symptom counters.
- **Weighted similarity index** across answered symptoms only (`Not sure` is excluded, not treated as absence).
- Top-5 ranked reference patterns with coverage, positive matches, supporting symptoms, conflicting symptoms, and missing expected symptoms.
- **Safety-first design:** urgent safety banners for severe chest pain, fainting, very low body temperature, and severe blurred vision.
- **Export & Copy report** as plain text.
- Built-in **About and Safety** tab and dependency-free self-tests (`--self-test`).
- Logs warnings to `symptom_checker.log`.

### 2. Experta CLI Expert System (`main.py` + `greetings.py`)
- Rule-based expert system using [`experta`](https://pypi.org/project/experta/).
- Reads symptom answers from `answers.json`.
- Exact-match rules for 14 conditions, plus a fallback partial-match score when no exact rule matches.
- Loads condition notes from plain-text folders: `Disease symptoms/`, `Disease descriptions/`, and `Disease treatments/`.

---

## Scoring Method (GUI)

- Only answered symptoms (`no`, `low`, `high`, `yes`) are used.
- Expected high-severity profile symptoms receive higher weight than low-severity or absent symptoms.
- The displayed **Similarity Index** is a pattern match percentage, **not** a medical probability.
- Tie-breakers: more positive matches, then fewer conflicting positive symptoms.
- `DISEASE_PROFILES` inside `interface.py` is the sole scoring authority; plain-text files are display notes only.

---

## Project Structure

```text
Medical-Diagnosis-Expert-System/
├── interface.py            # Tkinter GUI symptom checker
├── main.py                 # CLI entry point (Experta)
├── greetings.py            # Experta KnowledgeEngine rules
├── answers.json            # Symptom input profile for the CLI
├── diseases.txt            # List of reference conditions
├── Disease symptoms/       # Per-condition symptom notes
├── Disease descriptions/   # Per-condition descriptions
├── Disease treatments/     # Per-condition treatment reference text
├── requirements.txt        # experta==1.9.4
├── README.md
└── .gitignore
```

---

## Installation

```bash
git clone https://github.com/jehanbarakat1/Medical-Diagnosis-Expert-System.git
cd Medical-Diagnosis-Expert-System
pip install -r requirements.txt
```

> `interface.py` works without installing `requirements.txt`; `experta` is only needed for the CLI (`main.py`).

---

## Usage

### Run the GUI (recommended)
```bash
python interface.py
```

### Run GUI self-tests
```bash
python interface.py --self-test
```

### Run the CLI Expert System
Edit `answers.json` with your symptoms (`no`, `low`, `high`, `yes`), then run:
```bash
python main.py
```

Example `answers.json`:
```json
{
  "headache": "no",
  "cough": "no",
  "sunken_eyes": "no",
  "chest_pain": "no",
  "fainting": "no",
  "fatigue": "no",
  "low_body_temp": "no",
  "back_pain": "no",
  "nausea": "no",
  "blurred_vision": "no",
  "restlessness": "high",
  "sore_throat": "no",
  "fever": "no"
}
```

---

## Reference Conditions

Jaundice, Alzheimers, Arthritis, Tuberculosis, Asthma, Sinusitis, Epilepsy, Heart Disease, Diabetes, Glaucoma, Hyperthyroidism, Heat Stroke, Hypothermia, Coronavirus.

---

## Limitations

- Educational expert-system shell, not a clinical decision-support system.
- Condition profiles are illustrative and not clinically validated.
- Urgent warnings are conservative prompts, not an exhaustive triage system.
- CLI requires manual editing of `answers.json` in the current version.

---

## License

[MIT](https://choosealicense.com/licenses/mit/)

---

## Author

- GitHub: [jehanbarakat1](https://github.com/jehanbarakat1)
```

بعد لصقه في `README.md` ورفعه مع بقية الملفات (مع استبعاد `.venv` و`__pycache__` و`.git` و`symptom_checker.log`)، سيكون المستودع جاهزًا للعرض على الشركات.