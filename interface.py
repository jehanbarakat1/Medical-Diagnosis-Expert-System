from __future__ import annotations

import logging
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Any


# ---------------------------------------------------------------------------
# Application configuration
# ---------------------------------------------------------------------------

APP_TITLE = "Smart Health Symptom Checker"
BASE_DIR = Path(__file__).resolve().parent
UNKNOWN = "unknown"

logging.basicConfig(
    filename=BASE_DIR / "symptom_checker.log",
    level=logging.WARNING,
    format="%(asctime)s %(levelname)s %(message)s",
)

SYMPTOM_ORDER = [
    "headache",
    "back_pain",
    "chest_pain",
    "cough",
    "fainting",
    "sore_throat",
    "fatigue",
    "restlessness",
    "low_body_temp",
    "fever",
    "sunken_eyes",
    "nausea",
    "blurred_vision",
]

# The display text, group, and whether the symptom is a yes/no question.
SYMPTOM_META = {
    "headache": ("Do you have a headache?", "General symptoms", False),
    "back_pain": ("Do you have back pain?", "Pain and discomfort", False),
    "chest_pain": ("Do you have chest pain?", "Pain and discomfort", False),
    "cough": ("Do you have a cough?", "Respiratory symptoms", False),
    "fainting": ("Have you fainted or nearly fainted?", "Neurological symptoms", True),
    "sore_throat": ("Do you have a sore throat?", "Respiratory symptoms", False),
    "fatigue": ("Do you have unusual fatigue?", "General symptoms", False),
    "restlessness": ("Do you feel unusually restless?", "General symptoms", False),
    "low_body_temp": ("Do you have an unusually low body temperature?", "Temperature and hydration", False),
    "fever": ("Do you have a fever?", "Temperature and hydration", False),
    "sunken_eyes": ("Do your eyes appear sunken?", "Temperature and hydration", False),
    "nausea": ("Do you feel nauseated?", "Digestive symptoms", False),
    "blurred_vision": ("Do you have blurred vision?", "Neurological symptoms", False),
}

# Severity is represented numerically for comparison. "yes" is used by the
# original profile for fainting and is treated as a high-intensity match.
SEVERITY_VALUE = {"no": 0, "low": 1, "yes": 2, "high": 2}
DISPLAY_TO_VALUE = {
    "Not sure": UNKNOWN,
    "No": "no",
    "Mild": "low",
    "Severe": "high",
    "Yes": "yes",
}
VALUE_TO_DISPLAY = {value: label for label, value in DISPLAY_TO_VALUE.items()}


# Reference profiles retained from the uploaded program. These are not a
# clinically validated dataset and must not be interpreted as diagnostic rules.
DISEASE_PROFILES: dict[str, dict[str, str]] = {
    "Jaundice": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "high", "restlessness": "no",
        "low_body_temp": "no", "fever": "low", "sunken_eyes": "no", "nausea": "high",
        "blurred_vision": "no",
    },
    "Alzheimers": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "high",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Arthritis": {
        "headache": "no", "back_pain": "high", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "low", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Tuberculosis": {
        "headache": "no", "back_pain": "no", "chest_pain": "high", "cough": "low",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "no", "fever": "high", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Asthma": {
        "headache": "no", "back_pain": "no", "chest_pain": "high", "cough": "high",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "low",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Sinusitis": {
        "headache": "low", "back_pain": "no", "chest_pain": "no", "cough": "high",
        "fainting": "no", "sore_throat": "high", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "no", "fever": "low", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Epilepsy": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "low", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Heart Disease": {
        "headache": "no", "back_pain": "no", "chest_pain": "high", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "high",
        "blurred_vision": "no",
    },
    "Diabetes": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "high", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "low",
        "blurred_vision": "low",
    },
    "Glaucoma": {
        "headache": "low", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "high",
        "blurred_vision": "low",
    },
    "Hyperthyroidism": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "high", "restlessness": "no",
        "low_body_temp": "no", "fever": "no", "sunken_eyes": "no", "nausea": "low",
        "blurred_vision": "no",
    },
    "Heat Stroke": {
        "headache": "high", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "no", "sore_throat": "no", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "no", "fever": "high", "sunken_eyes": "no", "nausea": "high",
        "blurred_vision": "no",
    },
    "Hypothermia": {
        "headache": "no", "back_pain": "no", "chest_pain": "no", "cough": "no",
        "fainting": "yes", "sore_throat": "no", "fatigue": "no", "restlessness": "no",
        "low_body_temp": "high", "fever": "no", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
    "Coronavirus": {
        "headache": "high", "back_pain": "no", "chest_pain": "high", "cough": "high",
        "fainting": "no", "sore_throat": "high", "fatigue": "high", "restlessness": "no",
        "low_body_temp": "no", "fever": "high", "sunken_eyes": "no", "nausea": "no",
        "blurred_vision": "no",
    },
}


@dataclass(frozen=True)
class DiseaseInfo:
    symptoms: str = "No symptom details available."
    description: str = "No description available."
    treatment: str = "No treatment details available."


@dataclass(frozen=True)
class DiseaseScore:
    disease: str
    similarity: float
    answered_count: int
    coverage: float
    exact_matches: int
    positive_matches: int
    supporting: tuple[str, ...]
    conflicting: tuple[str, ...]
    missing_expected: tuple[str, ...]


def read_text(relative_path: str | Path) -> str:
    """Read an optional UTF-8 data file without crashing if it is missing."""
    path = BASE_DIR / relative_path
    try:
        return path.read_text(encoding="utf-8", errors="replace").strip()
    except FileNotFoundError:
        return ""
    except OSError as exc:
        logging.warning("Could not read %s: %s", path, exc)
        return ""


def load_disease_library() -> dict[str, DiseaseInfo]:
    """Load display information; DISEASE_PROFILES remains the scoring authority.

    Plain-text symptom lists do not encode standardized severities, so they are
    displayed as reference notes only and are never silently converted into
    scoring data.
    """
    names_from_file = [
        line.strip()
        for line in read_text("diseases.txt").splitlines()
        if line.strip()
    ]
    names = list(dict.fromkeys(names_from_file + list(DISEASE_PROFILES.keys())))
    file_only_names = sorted(set(names_from_file) - set(DISEASE_PROFILES))
    profile_only_names = sorted(set(DISEASE_PROFILES) - set(names_from_file))
    if file_only_names:
        logging.warning(
            "Conditions listed in diseases.txt without scoring profiles (not rankable): %s",
            ", ".join(file_only_names),
        )
    if profile_only_names and names_from_file:
        logging.info(
            "Built-in scoring profiles absent from diseases.txt (still rankable): %s",
            ", ".join(profile_only_names),
        )
    library: dict[str, DiseaseInfo] = {}

    for disease in names:
        # Disease names are data, not paths. Keep file lookup inside the expected
        # folders by using only the filename component.
        safe_name = Path(disease).name
        symptoms = read_text(Path("Disease symptoms") / f"{safe_name}.txt")
        description = read_text(Path("Disease descriptions") / f"{safe_name}.txt")
        treatment = read_text(Path("Disease treatments") / f"{safe_name}.txt")
        library[disease] = DiseaseInfo(
            symptoms=symptoms or "No symptom details available in the data files.",
            description=description or "No description available in the data files.",
            treatment=treatment or "No treatment details available in the data files.",
        )
    return library


def _severity(value: str) -> int:
    if value not in SEVERITY_VALUE:
        raise ValueError(f"Unsupported symptom value: {value!r}")
    return SEVERITY_VALUE[value]


def rank_diseases(user_answers: dict[str, str]) -> list[DiseaseScore]:
    """Rank reference profiles using answered symptoms only.

    The returned percentage is a similarity index, not a medical probability.
    Unknown answers are excluded rather than silently treated as symptom absence.
    """
    observed = {
        symptom: value
        for symptom, value in user_answers.items()
        if symptom in SYMPTOM_ORDER and value != UNKNOWN
    }
    if not observed:
        return []

    ranked: list[DiseaseScore] = []
    for disease, profile in DISEASE_PROFILES.items():
        weighted_total = 0.0
        weighted_match = 0.0
        exact_matches = 0
        positive_matches = 0
        supporting: list[str] = []
        conflicting: list[str] = []
        missing_expected: list[str] = []

        for symptom, actual_value in observed.items():
            expected_value = profile.get(symptom, "no")
            actual_level = _severity(actual_value)
            expected_level = _severity(expected_value)

            # Positive reference symptoms receive more weight. Negative matches
            # still contribute, but cannot dominate positive evidence.
            weight = 1.0 if expected_level == 0 else 1.0 + (0.5 * expected_level)
            closeness = 1.0 - (abs(actual_level - expected_level) / 2.0)
            weighted_total += weight
            weighted_match += weight * closeness

            if actual_level == expected_level:
                exact_matches += 1
            if actual_level > 0 and expected_level > 0:
                positive_matches += 1
                supporting.append(symptom)
            elif actual_level > 0 and expected_level == 0:
                conflicting.append(symptom)
            elif actual_level == 0 and expected_level > 0:
                missing_expected.append(symptom)

        similarity = round((weighted_match / weighted_total) * 100, 1) if weighted_total else 0.0
        coverage = round((len(observed) / len(SYMPTOM_ORDER)) * 100, 1)
        ranked.append(
            DiseaseScore(
                disease=disease,
                similarity=similarity,
                answered_count=len(observed),
                coverage=coverage,
                exact_matches=exact_matches,
                positive_matches=positive_matches,
                supporting=tuple(supporting),
                conflicting=tuple(conflicting),
                missing_expected=tuple(missing_expected),
            )
        )

    ranked.sort(
        key=lambda item: (item.similarity, item.positive_matches, -len(item.conflicting)),
        reverse=True,
    )
    return ranked


def urgent_warnings(answers: dict[str, str]) -> list[str]:
    """Return conservative safety prompts for selected potentially serious signs."""
    warnings: list[str] = []
    if answers.get("chest_pain") == "high":
        warnings.append(
            "Severe chest pain was selected. Seek urgent medical assessment now; "
            "call your local emergency number if it is severe, new, worsening, or "
            "accompanied by breathing difficulty, sweating, or faintness."
        )
    if answers.get("fainting") == "yes":
        warnings.append(
            "Fainting was selected. Arrange prompt medical assessment. Seek emergency "
            "help if fainting is ongoing/recurrent, caused an injury, or occurs with "
            "chest pain or breathing difficulty."
        )
    if answers.get("low_body_temp") == "high":
        warnings.append(
            "A very low body temperature was selected. This can be urgent; seek "
            "immediate medical help, particularly with confusion, drowsiness, or shivering."
        )
    if answers.get("blurred_vision") == "high":
        warnings.append(
            "Severe or sudden blurred vision was selected. Obtain urgent medical care, "
            "especially if the change began suddenly or affects one eye."
        )
    return warnings


def symptom_label(symptom: str) -> str:
    return SYMPTOM_META.get(symptom, (symptom.replace("_", " ").title(), "", False))[0]


class SmartDiagnosisApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        # Keep the main actions visible even on shorter screens / high DPI displays.
        self.root.geometry("1000x740")
        self.root.minsize(760, 560)

        self.answers: dict[str, tk.StringVar] = {}
        self.disease_library = load_disease_library()
        self.last_report = ""
        self.last_rankings: list[DiseaseScore] = []
        self.last_answers: dict[str, str] = {}

        self._configure_style()
        self._build_ui()
        self._update_progress()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground="#555555")
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 7))
        style.configure(
            "Warning.TLabel",
            foreground="#8B1E12",
            background="#FCE8E6",
            padding=9,
            font=("Segoe UI", 9, "bold"),
        )
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build_ui(self) -> None:
        header = ttk.Frame(self.root, padding=(18, 16, 18, 10))
        header.pack(fill=tk.X)
        ttk.Label(header, text="Smart Health Symptom Checker", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            header,
            text=(
                "Review symptom patterns for educational guidance. This tool does not "
                "diagnose conditions or replace a healthcare professional."
            ),
            style="Subtitle.TLabel",
            wraplength=900,
        ).pack(anchor=tk.W, pady=(4, 0))

        # Persistent action bar: it sits ABOVE the notebook so it cannot be pushed
        # below the visible window on short screens or when Windows scaling is high.
        action_bar = ttk.Frame(self.root, padding=(16, 4, 16, 10))
        action_bar.pack(fill=tk.X)
        self.progress_label = ttk.Label(action_bar, text="Answered 0 of 13 symptoms")
        self.progress_label.pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(
            action_bar, length=170, maximum=len(SYMPTOM_ORDER), mode="determinate"
        )
        self.progress.pack(side=tk.LEFT, padx=(10, 18))
        ttk.Button(action_bar, text="Reset answers", command=self.reset_form).pack(side=tk.RIGHT)
        ttk.Button(
            action_bar,
            text="Analyze symptoms  ▶",
            style="Primary.TButton",
            command=self.analyze,
        ).pack(side=tk.RIGHT, padx=(0, 8))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 10))

        self.symptoms_tab = ttk.Frame(self.notebook)
        self.results_tab = ttk.Frame(self.notebook)
        self.about_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.symptoms_tab, text="Symptoms")
        self.notebook.add(self.results_tab, text="Analysis results")
        self.notebook.add(self.about_tab, text="About and safety")

        self._build_symptoms_tab()
        self._build_results_tab()
        self._build_about_tab()

    def _build_symptoms_tab(self) -> None:
        wrapper = ttk.Frame(self.symptoms_tab, padding=10)
        wrapper.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(wrapper, highlightthickness=0, borderwidth=0)
        scrollbar = ttk.Scrollbar(wrapper, orient=tk.VERTICAL, command=canvas.yview)
        self.symptom_frame = ttk.Frame(canvas)
        self.canvas_window = canvas.create_window((0, 0), window=self.symptom_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.symptom_frame.bind(
            "<Configure>",
            lambda _event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(self.canvas_window, width=event.width),
        )

        ttk.Label(
            self.symptom_frame,
            text="Choose the closest answer for each symptom. Leave it as ‘Not sure’ when you do not know.",
            wraplength=850,
        ).pack(anchor=tk.W, padx=5, pady=(2, 12))

        groups: dict[str, list[str]] = {}
        for symptom in SYMPTOM_ORDER:
            question, group, _yes_no = SYMPTOM_META[symptom]
            groups.setdefault(group, []).append(symptom)

        for group, symptoms in groups.items():
            section = ttk.LabelFrame(
                self.symptom_frame,
                text=group,
                style="Section.TLabelframe",
                padding=(12, 8),
            )
            section.pack(fill=tk.X, padx=4, pady=6)
            for symptom in symptoms:
                self._add_symptom_row(section, symptom)

    def _add_symptom_row(self, parent: ttk.Frame, symptom: str) -> None:
        question, _group, yes_no = SYMPTOM_META[symptom]
        row = ttk.Frame(parent, padding=(2, 5))
        row.pack(fill=tk.X)
        ttk.Label(row, text=question, width=52, wraplength=450).pack(side=tk.LEFT, anchor=tk.W)

        variable = tk.StringVar(value=UNKNOWN)
        self.answers[symptom] = variable
        values = ("Not sure", "No", "Yes") if yes_no else ("Not sure", "No", "Mild", "Severe")
        combo = ttk.Combobox(
            row,
            state="readonly",
            width=16,
            values=values,
        )
        combo.set("Not sure")

        def on_select(_event: Any = None, var: tk.StringVar = variable, widget: ttk.Combobox = combo) -> None:
            label = widget.get()
            var.set(DISPLAY_TO_VALUE.get(label, UNKNOWN))
            self._update_progress()

        combo.bind("<<ComboboxSelected>>", on_select)
        combo.pack(side=tk.RIGHT, padx=(8, 2))

    def _build_results_tab(self) -> None:
        wrapper = ttk.Frame(self.results_tab, padding=12)
        wrapper.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            wrapper,
            text="Reference-pattern matches",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor=tk.W)
        ttk.Label(
            wrapper,
            text=(
                "The similarity index compares your answered symptoms with the "
                "reference profiles included in the original program. It is not a probability."
            ),
            style="Subtitle.TLabel",
            wraplength=880,
        ).pack(anchor=tk.W, pady=(3, 10))

        self.results_hint = ttk.Label(
            wrapper,
            text=(
                "No analysis has been run yet. Select your symptoms, then click "
                "‘Analyze symptoms’ in the top toolbar."
            ),
            style="Subtitle.TLabel",
            wraplength=880,
        )
        self.results_hint.pack(anchor=tk.W, fill=tk.X, pady=(0, 8))

        # Inline safety banner avoids a modal warning covering the actual guidance.
        self.safety_banner = ttk.Label(
            wrapper,
            text="",
            style="Warning.TLabel",
            justify=tk.LEFT,
            wraplength=940,
        )

        table_frame = ttk.Frame(wrapper)
        table_frame.pack(fill=tk.X, pady=(0, 10))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        columns = ("disease", "similarity", "coverage", "matches")
        self.results_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=5)
        self.results_tree.heading("disease", text="Reference condition")
        self.results_tree.heading("similarity", text="Similarity index")
        self.results_tree.heading("coverage", text="Answers used")
        self.results_tree.heading("matches", text="Positive matches")
        # Stretch columns with the window, but keep sensible minimum widths.
        self.results_tree.column("disease", width=270, minwidth=180, stretch=True, anchor=tk.W)
        self.results_tree.column("similarity", width=170, minwidth=135, stretch=True, anchor=tk.CENTER)
        self.results_tree.column("coverage", width=190, minwidth=155, stretch=True, anchor=tk.CENTER)
        self.results_tree.column("matches", width=160, minwidth=130, stretch=True, anchor=tk.CENTER)

        table_vscroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        table_hscroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.results_tree.xview)
        self.results_tree.configure(
            yscrollcommand=table_vscroll.set,
            xscrollcommand=table_hscroll.set,
        )
        self.results_tree.grid(row=0, column=0, sticky="nsew")
        table_vscroll.grid(row=0, column=1, sticky="ns")
        table_hscroll.grid(row=1, column=0, sticky="ew")
        self.results_tree.bind("<<TreeviewSelect>>", self._show_selected_details)

        ttk.Label(wrapper, text="Analysis and explanation", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.results_text = scrolledtext.ScrolledText(
            wrapper,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            padx=10,
            pady=10,
            height=17,
        )
        self.results_text.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        self.results_text.insert(
            tk.END,
            "Complete the symptom questions and select ‘Analyze symptoms’ to view the results here.",
        )
        self.results_text.configure(state=tk.DISABLED)

        controls = ttk.Frame(wrapper)
        controls.pack(fill=tk.X)
        ttk.Button(
            controls,
            text="Analyze current answers",
            style="Primary.TButton",
            command=self.analyze,
        ).pack(side=tk.LEFT)
        ttk.Button(controls, text="Export report…", command=self.export_report).pack(side=tk.RIGHT)
        ttk.Button(controls, text="Copy report", command=self.copy_report).pack(side=tk.RIGHT, padx=(0, 8))

    def _build_about_tab(self) -> None:
        frame = ttk.Frame(self.about_tab, padding=18)
        frame.pack(fill=tk.BOTH, expand=True)
        about_text = (
            "IMPORTANT MEDICAL INFORMATION\n\n"
            "• This program is an educational symptom-pattern tool, not a medical device, "
            "diagnosis, or substitute for a licensed healthcare professional.\n\n"
            "• The disease profiles were carried over from the supplied source code. "
            "They have not been clinically validated, and their accuracy or completeness "
            "is not established. A high similarity score does not mean that you have a condition.\n\n"
            "• The similarity index is calculated only from symptoms you answered. "
            "‘Not sure’ answers are excluded. The ‘Answers used’ field indicates how much "
            "of the 13-symptom questionnaire contributed to the comparison.\n\n"
            "• Do not start, stop, or change medication based on this program. Discuss "
            "symptoms and any displayed reference information with a qualified clinician.\n\n"
            "• Seek emergency help for severe or rapidly worsening symptoms, regardless "
            "of what this program displays. The safety prompts are not an exhaustive triage system.\n\n"
            "HOW THE RANKING WORKS\n\n"
            "The main sort key is the weighted similarity index across answered symptoms. "
            "Reference symptoms marked as more severe receive greater weight. If two "
            "conditions have the same similarity index, the program uses more positive "
            "matches, then fewer conflicting positive symptoms, as tie-breakers. Therefore, "
            "the condition with the most positive matches is not necessarily ranked first.\n\n"
            "DATA FILES AND SCORING SOURCE\n\n"
            "DISEASE_PROFILES in this Python file is the sole source used to calculate rankings. "
            "Plain-text files in Disease symptoms are shown as reference notes only; they do "
            "not change the score because they do not define standardized symptom severities. "
            "A condition listed in diseases.txt cannot appear in rankings until a complete "
            "DISEASE_PROFILES entry is added for it. Descriptions and treatment text are loaded "
            "from Disease descriptions/<condition>.txt and Disease treatments/<condition>.txt. "
            "Missing files are handled gracefully."
        )
        area = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Segoe UI", 10), padx=12, pady=12)
        area.pack(fill=tk.BOTH, expand=True)
        area.insert(tk.END, about_text)
        area.configure(state=tk.DISABLED)

    def _update_progress(self) -> None:
        answered = sum(variable.get() != UNKNOWN for variable in self.answers.values())
        active = sum(
            variable.get() not in (UNKNOWN, "no")
            for variable in self.answers.values()
        )
        self.progress_label.configure(
            text=f"Answered {answered} of {len(SYMPTOM_ORDER)}  |  Positive symptoms: {active}"
        )
        self.progress.configure(value=answered)

    def reset_form(self) -> None:
        for variable in self.answers.values():
            variable.set(UNKNOWN)
        # Reset the visible combobox values as well.
        for child in self.symptom_frame.winfo_children():
            self._reset_comboboxes(child)
        self.last_report = ""
        self.last_rankings = []
        self.last_answers = {}
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self._set_results_text("Answers reset. Complete the questionnaire and click ‘Analyze symptoms’ to run a new analysis.")
        self.results_hint.configure(
            text=(
                "No analysis has been run yet. Select your symptoms, then click "
                "‘Analyze symptoms’ in the top toolbar."
            )
        )
        self.safety_banner.pack_forget()
        self.results_hint.pack(anchor=tk.W, fill=tk.X, pady=(0, 8))
        self._update_progress()
        self.notebook.select(self.symptoms_tab)

    def _reset_comboboxes(self, widget: tk.Widget) -> None:
        if isinstance(widget, ttk.Combobox):
            widget.set("Not sure")
        for child in widget.winfo_children():
            self._reset_comboboxes(child)

    def analyze(self) -> None:
        answers = {symptom: variable.get() for symptom, variable in self.answers.items()}
        answered_count = sum(value != UNKNOWN for value in answers.values())
        active_count = sum(value not in (UNKNOWN, "no") for value in answers.values())

        if answered_count == 0:
            messagebox.showinfo(
                "More information needed",
                "Please answer at least one symptom question before analysis.",
            )
            return

        rankings = rank_diseases(answers)
        warnings = urgent_warnings(answers)
        self.last_answers = answers
        self.last_rankings = rankings
        self.last_report = self._build_report(answers, rankings, warnings, active_count)

        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        if warnings:
            self.safety_banner.configure(
                text="IMPORTANT SAFETY NOTICE\n\n" + "\n\n".join(warnings)
            )
            self.safety_banner.pack(anchor=tk.W, fill=tk.X, pady=(0, 9), before=self.results_hint)
        else:
            self.safety_banner.pack_forget()

        if active_count > 0:
            self.results_hint.pack_forget()
            for result in rankings[:5]:
                self.results_tree.insert(
                    "",
                    tk.END,
                    iid=result.disease,
                    values=(
                        result.disease,
                        f"{result.similarity:.1f}%",
                        f"{result.answered_count}/{len(SYMPTOM_ORDER)} ({result.coverage:.1f}%)",
                        f"{result.positive_matches}",
                    ),
                )
            if rankings:
                self._set_results_text(self.last_report)
                self.results_tree.selection_set(rankings[0].disease)
        else:
            self.results_hint.configure(
                text=(
                    "No positive symptoms were selected. The program will show the "
                    "answers and safety notes, but it will not rank reference conditions."
                )
            )
            self.results_hint.pack(anchor=tk.W, fill=tk.X, pady=(0, 8))
            self._set_results_text(self.last_report)

        self.notebook.select(self.results_tab)

    def _build_report(
        self,
        answers: dict[str, str],
        rankings: list[DiseaseScore],
        warnings: list[str],
        active_count: int,
    ) -> str:
        answered_count = sum(value != UNKNOWN for value in answers.values())
        lines = [
            "SMART HEALTH SYMPTOM CHECKER — INFORMATIONAL REPORT",
            f"Created: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z')}",
            "=" * 68,
            "",
            "IMPORTANT: This is not a diagnosis. Similarity scores are not probabilities. "
            "The reference profiles have not been clinically validated.",
            "",
            "RANKING METHOD: The primary sort key is weighted similarity across all answered "
            "symptoms. Expected high-severity symptoms receive more weight than expected "
            "low-severity or absent symptoms. Ties are broken by more positive matches, then "
            "fewer conflicting positive symptoms. Positive-match count alone does not decide rank.",
            "",
            "SCORING SOURCE: Rankings use the built-in DISEASE_PROFILES in the Python file. "
            "Plain-text symptom files are reference notes only and do not alter the score.",
            "",
            f"Questionnaire coverage: {answered_count}/{len(SYMPTOM_ORDER)} symptoms answered "
            f"({answered_count / len(SYMPTOM_ORDER) * 100:.1f}%).",
            f"Positive symptoms selected: {active_count}.",
            "",
            "YOUR ANSWERS",
        ]
        for symptom in SYMPTOM_ORDER:
            value = answers.get(symptom, UNKNOWN)
            display = VALUE_TO_DISPLAY.get(value, "Not sure")
            lines.append(f"- {symptom_label(symptom)}: {display}")

        if warnings:
            lines.extend(["", "SAFETY PROMPTS", "-" * 40])
            lines.extend(f"! {warning}" for warning in warnings)

        if active_count == 0:
            lines.extend(
                [
                    "",
                    "RESULT",
                    "No positive symptoms were selected. A disease ranking is intentionally "
                    "not shown because an all-negative questionnaire is not enough to infer "
                    "or exclude a medical condition.",
                ]
            )
        else:
            lines.extend(["", "TOP REFERENCE-PATTERN MATCHES", "-" * 40])
            if answered_count < 5:
                lines.append(
                    "Caution: only a small number of symptoms were answered. Treat any ranking "
                    "as especially limited and do not use it to make medical decisions."
                )
            for index, result in enumerate(rankings[:5], start=1):
                lines.append(
                    f"{index}. {result.disease} — {result.similarity:.1f}% similarity "
                    f"({result.answered_count}/{len(SYMPTOM_ORDER)} answers used; "
                    f"{result.coverage:.1f}% coverage)"
                )
                if result.supporting:
                    lines.append(
                        "   Supporting selected symptoms: "
                        + ", ".join(symptom_label(s) for s in result.supporting)
                    )
                if result.conflicting:
                    lines.append(
                        "   Selected symptoms not represented in this profile: "
                        + ", ".join(symptom_label(s) for s in result.conflicting)
                    )
                if result.missing_expected:
                    lines.append(
                        "   Profile symptoms not selected: "
                        + ", ".join(symptom_label(s) for s in result.missing_expected)
                    )

            if rankings:
                best = rankings[0]
                info = self.disease_library.get(best.disease, DiseaseInfo())
                lines.extend(
                    [
                        "",
                        f"REFERENCE INFORMATION: {best.disease}",
                        "-" * 40,
                        "Symptom notes from the supplied text file (display only; not used for scoring):",
                        info.symptoms,
                        "",
                        "Description:",
                        info.description,
                        "",
                        "Treatment information from the supplied data files:",
                        info.treatment,
                    ]
                )

        lines.extend(
            [
                "",
                "NEXT STEP",
                "Discuss your symptoms with a qualified healthcare professional. Seek emergency "
                "care for severe or rapidly worsening symptoms, regardless of these results.",
                "",
                "The disease profiles and any accompanying descriptions/treatment text are "
                "provided as-is from the original project and have not been independently verified.",
            ]
        )
        return "\n".join(lines)

    def _show_selected_details(self, _event: Any = None) -> None:
        selected = self.results_tree.selection()
        if not selected:
            return
        disease = selected[0]
        result = next((item for item in self.last_rankings if item.disease == disease), None)
        if result is None:
            return
        info = self.disease_library.get(disease, DiseaseInfo())
        lines = [
            f"{disease}",
            f"Similarity index: {result.similarity:.1f}% (not a probability)",
            f"Answers used: {result.answered_count}/{len(SYMPTOM_ORDER)} ({result.coverage:.1f}% coverage)",
            f"Exact severity matches: {result.exact_matches}",
            f"Positive symptom matches: {result.positive_matches}",
            "",
            "Why this rank? The primary sort key is the weighted similarity across all answered "
            "symptoms. More severe expected profile symptoms carry greater weight. Positive "
            "matches are a secondary tie-breaker, followed by fewer conflicting positive symptoms. "
            "That is why another condition can have more positive matches but a lower rank.",
            "",
            "Supporting symptoms:",
            ", ".join(symptom_label(s) for s in result.supporting) or "None in the answered symptoms.",
            "",
            "Selected symptoms not represented in this profile:",
            ", ".join(symptom_label(s) for s in result.conflicting) or "None.",
            "",
            "Profile symptoms not selected:",
            ", ".join(symptom_label(s) for s in result.missing_expected) or "None.",
            "",
            "Symptom notes from the supplied text file (display only; not used for scoring):",
            info.symptoms,
            "",
            "Description:",
            info.description,
            "",
            "Treatment information from the supplied data files:",
            info.treatment,
            "",
            "Reminder: reference information is not personalized medical advice. Do not self-treat based on this result.",
        ]
        self._set_results_text("\n".join(lines))

    def _set_results_text(self, text: str) -> None:
        self.results_text.configure(state=tk.NORMAL)
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert(tk.END, text)
        self.results_text.configure(state=tk.DISABLED)

    def export_report(self) -> None:
        if not self.last_report:
            messagebox.showinfo("No report", "Run an analysis before exporting a report.")
            return
        try:
            destination = filedialog.asksaveasfilename(
                title="Save symptom report",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile="symptom_analysis_report.txt",
            )
        except tk.TclError as exc:
            messagebox.showerror("Export failed", f"The save dialog could not be opened:\n{exc}")
            return
        if not destination:
            return
        try:
            Path(destination).write_text(self.last_report, encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            logging.exception("Report export failed")
            messagebox.showerror("Export failed", f"Could not save the report:\n{exc}")
            return
        messagebox.showinfo("Report saved", "The report was saved successfully.")

    def copy_report(self) -> None:
        if not self.last_report:
            messagebox.showinfo("No report", "Run an analysis before copying a report.")
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_report)
            # Process the clipboard ownership request before confirming success.
            self.root.update()
        except tk.TclError as exc:
            logging.exception("Clipboard copy failed")
            messagebox.showerror(
                "Copy failed",
                f"The report could not be copied to the clipboard:\n{exc}",
            )
            return
        messagebox.showinfo("Copied", "The report has been copied to the clipboard.")


def validate_reference_profiles() -> list[str]:
    """Return configuration issues; an empty list means profiles are well-formed."""
    issues: list[str] = []
    expected_keys = set(SYMPTOM_ORDER)
    for disease, profile in DISEASE_PROFILES.items():
        missing = expected_keys - set(profile)
        extra = set(profile) - expected_keys
        invalid = {key: value for key, value in profile.items() if value not in SEVERITY_VALUE}
        if missing:
            issues.append(f"{disease}: missing symptoms {sorted(missing)}")
        if extra:
            issues.append(f"{disease}: unknown symptoms {sorted(extra)}")
        if invalid:
            issues.append(f"{disease}: invalid severity values {invalid}")
    return issues


def run_self_tests() -> None:
    """Small dependency-free smoke tests for the scoring engine."""
    issues = validate_reference_profiles()
    assert not issues, "Invalid disease profiles: " + "; ".join(issues)

    all_unknown = {symptom: UNKNOWN for symptom in SYMPTOM_ORDER}
    assert rank_diseases(all_unknown) == []

    one_profile = dict(DISEASE_PROFILES["Asthma"])
    results = rank_diseases(one_profile)
    assert results and results[0].disease == "Asthma"

    mixed_answers = {symptom: UNKNOWN for symptom in SYMPTOM_ORDER}
    mixed_answers["chest_pain"] = "high"
    mixed_answers["cough"] = "high"
    assert rank_diseases(mixed_answers)[0].disease == "Asthma"

    assert urgent_warnings({"fainting": "yes"})

    # All answers matching a built-in reference profile should rank that profile first.
    for disease, profile in DISEASE_PROFILES.items():
        ranked = rank_diseases(dict(profile))
        assert ranked and ranked[0].disease == disease, f"Unexpected top rank for {disease}"

    # A symptom-text note must never be treated as a scoring profile.
    assert set(DISEASE_PROFILES).issubset(set(load_disease_library()))
    print("All self-tests passed.")


def main() -> None:
    import sys

    if "--self-test" in sys.argv:
        run_self_tests()
        return

    profile_issues = validate_reference_profiles()
    if profile_issues:
        logging.error("Reference profile validation issues: %s", profile_issues)
        messagebox.showerror(
            "Configuration error",
            "The built-in disease profiles contain invalid entries. See symptom_checker.log.",
        )
        return

    root = tk.Tk()
    SmartDiagnosisApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
