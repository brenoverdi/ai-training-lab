"""Classify explicit weekly workload without treating contract labels as hours."""
import re
import unicodedata


def fold(value):
    return "".join(char for char in unicodedata.normalize("NFKD", value.casefold())
                   if not unicodedata.combining(char))


FULL = r"(?:\b(?:full[ -]time (?:role|position|job|employment|only|required)|(?:this (?:role|position) is |work (?:is )?)full[ -]time|tempo integral|jornada integral|dedicacao integral)\b)"
WEEKLY = re.compile(
    r"(?P<prefix>at least|min(?:imum|imo)(?: of| de)?|no minimo|up to|max(?:imum|imo)(?: of| de)?|"
    r"ate|menos de|less than|more than|mais de|cerca de|about|approximately)?\s*"
    r"(?P<lo>\d+(?:[.,]\d+)?)(?:\s*(?:to|a|[-–—])\s*(?P<hi>\d+(?:[.,]\d+)?))?\s*"
    r"(?:hours?|hrs?|horas?|h)\s*(?:/\s*|per\s+|por\s+|a\s+|na\s+|cada\s+|\s+)"
    r"(?:weeks?|semanas?)\b|(?P<weekly>\d+(?:[.,]\d+)?)\s*(?:hours?|hrs?|horas?|h)\s+(?:weekly|semanais)\b"
)


def classify(text, declared=""):
    value = fold(text or "")
    label = fold(declared or "").replace("_", "-")
    if "full-time" in label or "full time" in label or re.search(FULL, value):
        return "full_time", None, ""
    matches = [
        match for match in WEEKLY.finditer(value)
        if not re.search(r"training|assessment|onboarding|treinamento|teste", value[max(0, match.start()-26):match.start()])
    ]
    if matches:
        bounds = []
        for match in matches:
            low_or_high = match["hi"] or match["lo"] or match["weekly"]
            bound = float(low_or_high.replace(",", "."))
            prefix = (match["prefix"] or "").strip()
            if prefix.startswith(("at least","min","no minimo","more than","mais de")):
                return ("above_20" if bound > 20 or bound == 20 and prefix in ("more than", "mais de")
                        else "uncertain"), None, match[0].strip()
            if match["hi"] and float(match["lo"].replace(",", ".")) > bound or not 0 < bound <= 168:
                return "uncertain", None, match[0].strip()
            bounds.append((bound, match[0].strip()))
        high, evidence = max(bounds)
        # An approximation of 20 hours does not establish a maximum.
        if re.match(r"^(cerca de|about|approximately)\b", evidence) and high <= 20:
            return "uncertain", None, evidence
        return ("up_to_20" if high <= 20 else "above_20"), high, evidence
    higher = re.search(r"\b(?:weekly|semanais)\b", value)
    if not higher and re.search(r"por (?:projeto|entrega)|fixed.price|project.based|per task|por tarefa|por entregavel", value):
        return "per_project", None, ""
    return "uncertain", None, ""


def activity(title, keywords=""):
    value = fold(title + " " + keywords)
    if re.search(r"traduc|tradut|translat|localiza|linguist|interpret|proofread|revisao de texto", value):
        return "translation"
    if re.search(r"software|full.stack|back.end|front.end|develop|desenvolv|coding|programa|typescript|python|\bqa\b|automac|automation|sap|salesforce|devops", value):
        return "software"
    return "other"
