"""Build the standalone LaTeX source ZIP for the v0.2 manuscript."""

import argparse
import re
from pathlib import Path
from posixpath import normpath
from urllib.parse import urlsplit
from zipfile import ZipFile, ZipInfo

if __package__:
    from .publication_figures import latex, svg
else:
    from publication_figures import latex, svg

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "research/PROFILE_COHERENCE_REPORT_v0.2.md"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
ESCAPES = str.maketrans({
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "–": "--", "—": "---", "·": r"\textperiodcentered{}", "→": r"\ensuremath{\to}",
})
STYLE = r"""
\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage{microtype}
\usepackage{amsmath}
\usepackage[a4paper,margin=24mm]{geometry}
\usepackage{booktabs,tabularx}
\usepackage[hidelinks]{hyperref}
\urlstyle{same}
\setlength{\emergencystretch}{2em}
"""
REFERENCES = {
    "nichit2026": (
        "Sanket Nichit. When technique graphs lose incident sequence evidence. "
        "Zenodo, v0.1, 2026.", "https://doi.org/10.5281/zenodo.24533052"),
    "imielinski1984": (
        r"Tomasz Imieli\'nski and Witold Lipski Jr. Incomplete information in relational databases. "
        r"\emph{Journal of the ACM}, 31(4):761--791, 1984.",
        "https://doi.org/10.1145/1634.1886"),
    "green2007": (
        r"Todd J. Green, Grigoris Karvounarakis, and Val Tannen. Provenance semirings. "
        r"In \emph{Proceedings of PODS}, pages 31--40, 2007.", "https://doi.org/10.1145/1265530.1265535"),
    "grahne2022": (
        r"G\"osta Grahne, Tianyi Liu, and Nematollaah Shiri. Universal provenance for regular path queries. "
        r"In \emph{Proceedings of TaPP}, article 4, 2022.", "https://doi.org/10.1145/3530800.3534531"),
    "rahman2025": (
        r"Md Rayhanur Rahman, Brandon Wroblewski, Quinn Matthews, Brantley Morgan, "
        r"Timothy Menzies, and Laurie Williams. Mining temporal attack patterns from cyberthreat "
        r"intelligence reports. \emph{Knowledge and Information Systems}, 67:8941--8981, 2025.",
        "https://doi.org/10.1007/s10115-025-02491-6"),
    "attackflow4": (
        "MITRE Center for Threat-Informed Defense. Attack Flow language, v4.0, "
        "Attack Action and Effects.", "https://center-for-threat-informed-defense.github.io/attack-flow/language/"),
    "valletta2026": (
        r"Federico Valletta, Giacomo Longo, Enrico Russo, and Alessio Merlo. TRACE-CTI: "
        r"Auditable post-extraction governance of TTP claims with knowledge graphs. "
        r"arXiv:2607.24563v2, 2026.", "https://arxiv.org/abs/2607.24563v2"),
    "zhang2025": (
        r"Yongheng Zhang et al. AttacKG+: Boosting attack graph construction "
        r"with large language models. \emph{Computers \& Security}, 150:104220, 2025.",
        "https://doi.org/10.1016/j.cose.2024.104220"),
    "kim2026": (
        r"HyoungJu Kim and Junho Choi. Model comparison and sensitivity analysis of changes in "
        r"attack technique relations in temporal knowledge graphs built from CTI reports. "
        r"\emph{Electronics}, 15(22):5254, 2026.", "https://doi.org/10.3390/electronics15225254"),
    "freire2020": (
        r"Cibele Freire, Wolfgang Gatterbauer, Neil Immerman, and Alexandra Meliou. New results for "
        r"the complexity of resilience for binary conjunctive queries with self-joins. "
        r"In \emph{Proceedings of PODS}, pages 271--284, 2020.", "https://doi.org/10.1145/3375395.3387647"),
}
CITATIONS = {
    "https://doi.org/10.5281/zenodo.24533052": r"\cite{nichit2026}",
    "https://www.inf.unibz.it/~nutt/Teaching/FDBs1718/FDBsPapers/imielinskiLipski-JACM-84.pdf":
        r"\cite[Sec.~5]{imielinski1984}",
    "https://www.cs.ucdavis.edu/~green/papers/pods07.pdf": r"\cite[Sec.~3]{green2007}",
    "https://doi.org/10.1145/3530800.3534531": r"\cite{grahne2022}",
    "https://doi.org/10.3390/electronics15225254": r"\cite{kim2026}",
    "https://doi.org/10.1016/j.cose.2024.104220": r"\cite{zhang2025}",
    "https://doi.org/10.1145/3375395.3387647": r"\cite{freire2020}",
}


def markup(line, artifact_links):
    rendered = []
    pos = 0
    for match in LINK.finditer(line):
        label, target = match.groups()
        rendered.append(line[pos:match.start()].translate(ESCAPES))
        if target in CITATIONS:
            rendered.append(CITATIONS[target])
        elif target.startswith("https://"):
            rendered.append(r"\href{" + target.replace("#", r"\#").replace("%", r"\%") +
                            "}{" + label.translate(ESCAPES) + "}")
        else:
            parts = urlsplit(target)
            path = normpath("research/" + parts.path)
            link = (ROOT / path).resolve()
            if not link.is_relative_to(ROOT) or not link.is_file():
                raise ValueError(f"Unknown manuscript evidence target: {target}")
            if parts.fragment:
                headings = re.findall(r"^#+ (.+)$", link.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-") for heading in headings}
                if parts.fragment not in anchors:
                    raise ValueError(f"Unknown manuscript evidence section: {target}")
            identifier = artifact_links.setdefault((path, parts.fragment), len(artifact_links) + 1)
            rendered.append(r"\hyperlink{artifact-" + str(identifier) + "}{[A" + str(identifier) + "]}")
        pos = match.end()
    rendered.append(line[pos:].translate(ESCAPES))
    return "".join(rendered)



def render():
    artifact_links = {}
    lines = SOURCE.read_text(encoding="utf8").splitlines()
    title = lines[0].removeprefix("# ")
    if not lines[2].startswith("Sanket Nichit") or lines[4] != "## Abstract":
        raise ValueError("Unexpected manuscript header")
    tex = [
        STYLE, r"\hypersetup{pdftitle={" + title.translate(ESCAPES) + "},pdfauthor={Sanket Nichit}}",
        r"\title{\parbox{0.8\textwidth}{\centering " + title.translate(ESCAPES) + "}}",
        r"\author{Sanket Nichit\\CTI Evidence Lab}",
        r"\date{v0.2}", r"\begin{document}", r"\maketitle",
        r"\begin{abstract}", markup(lines[6], artifact_links), r"\end{abstract}", "",
    ]
    is_table = is_code = is_math = False
    for line in lines[7:]:
        if line.startswith("<!--"):
            continue
        if line == "$$":
            tex.append(r"\]" if is_math else r"\[")
            is_math = not is_math
        elif is_math:
            tex.append(line)
        elif line.startswith("!["):
            caption, path = LINK.fullmatch(line[1:]).groups()
            figure = Path(path).name
            if (ROOT / "research" / path).read_text(encoding="utf8") != svg(figure):
                raise ValueError(f"Diagram differs from its source: {path}")
            tex.extend([r"\begin{figure}[htbp]", r"\centering", *latex(figure),
                        r"\caption{" + caption.translate(ESCAPES) + "}", r"\end{figure}"])
        elif line.startswith("```"):
            tex.append(r"\end{verbatim}\end{samepage}" if is_code
                       else r"\begin{samepage}\small\begin{verbatim}")
            is_code = not is_code
        elif is_code:
            tex.append(line)
        elif line.startswith("|"):
            row = [cell.strip() for cell in line.strip("|").split("|")]
            if len(row) != 7:
                raise ValueError("Expected the seven-column profile results table")
            if not is_table:
                tex.extend([r"\begin{table}[htbp]", r"\centering\small",
                            r"\caption{Recorded parent-level queries by profile group.}",
                            r"\label{tab:recorded}",
                            r"\begin{tabularx}{\linewidth}{@{}l*{6}{>{\raggedleft\arraybackslash}X}@{}}",
                            r"\toprule"])
                is_table = True
            if all(re.fullmatch(r":?-+:?", cell) for cell in row):
                tex.append(r"\midrule")
            else:
                tex.append(" & ".join(cell.translate(ESCAPES) for cell in row) + r" \\")
        else:
            if is_table:
                tex.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
                is_table = False
            if line.startswith(("## ", "### ")):
                prefix = r"\subsection{" if line.startswith("### ") else r"\section{"
                tex.append(prefix + markup(line.lstrip("# "), artifact_links) + "}")
            else:
                out = markup(line, artifact_links)
                if line.startswith("ChronoCTI predicts"):
                    out = out.replace("ChronoCTI predicts", r"ChronoCTI~\cite{rahman2025} predicts")
                    out = out.replace("Attack Flow preserves", r"Attack Flow~\cite{attackflow4} preserves")
                    out = out.replace("TRACE-CTI records", r"TRACE-CTI~\cite{valletta2026} records")
                if "The table counts parent-level" in out:
                    out = out.replace("The table counts", r"Table~\ref{tab:recorded} counts")
                tex.append(out)
    if is_code or is_table or is_math:
        raise ValueError("The manuscript ends inside a code block, table or equation")
    tex.extend(["", r"\begin{thebibliography}{99}"])
    for key, (entry, url) in REFERENCES.items():
        tex.append(r"\bibitem{" + key + "} " + entry + r" \url{" + url + "}")
    tex.extend([r"\end{thebibliography}", r"\clearpage", r"\appendix", r"\section{Reproduction file index}",
                r"References A1--A" + str(len(artifact_links)) +
                r" point to paths relative to the cti-evidence-lab directory in the companion reproduction archive.",
                r"The software repository is at \url{https://github.com/sanketnichit/cti-evidence-lab}.",
                r"\begin{enumerate}\footnotesize\raggedright",
                r"\renewcommand{\labelenumi}{A\arabic{enumi}.}",
                r"\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}"])
    for (path, fragment), number in artifact_links.items():
        location = path + ("#" + fragment if fragment else "")
        tokens = re.split(r"(?<=[/_#-])", location)
        formatted = r"\allowbreak{}".join(token.translate(ESCAPES) for token in tokens)
        tex.append(r"\item \hypertarget{artifact-" + str(number) + r"}{}\texttt{" + formatted +
                   "} % " + location)
    tex.extend([r"\end{enumerate}", r"\end{document}", ""])
    manuscript = "\n".join(tex)
    used = set(re.findall(r"\\cite(?:\[[^\]]+\])?\{([^}]+)\}", manuscript))
    if used != REFERENCES.keys():
        raise ValueError("The manuscript citations and reference list differ")
    return manuscript

def build(destination):
    source = render()
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Fixed metadata and an uncompressed entry keep the ZIP bytes portable.
    member = ZipInfo("main.tex")
    member.create_system = 3
    member.external_attr = 0o100644 << 16
    with ZipFile(destination, "w") as archive:
        archive.writestr(member, source.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=ROOT / "outputs/submission/CTI_Evidence_Lab_v0.2_TeX.zip")
    args = parser.parse_args()
    build(args.output)
    print(f"TeX source written to {args.output}")


if __name__ == "__main__":
    main()
