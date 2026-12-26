import re  # Tool to search for patterns in a text
import unicodedata  # Tool to remove accents

SKILLS = {  # Each skill, and the ways it can be written (small letters, no accents)
    "Linux": ["linux", "ubuntu", "debian"],
    "Windows": ["windows", "windows server"],
    "Réseaux": ["reseau", "reseaux", "tcp/ip", "vlan", "cisco"],
    "Support": ["support", "helpdesk", "help desk", "assistance technique"],
    "Active Directory": ["active directory"],
    "Virtualisation": ["virtualisation", "vmware", "hyper-v"],
    "Cloud": ["cloud", "aws", "azure"],
    "Docker": ["docker", "kubernetes"],
    "Python": ["python"],
    "Java": ["java"],
    "SQL": ["sql", "mysql", "postgresql", "oracle"],
    "Big Data": ["big data", "hadoop", "spark", "hive"],
    "Power BI": ["power bi"],
    "Machine learning": ["machine learning", "apprentissage automatique"],
    "Deep learning": ["deep learning", "apprentissage profond"],
    "TensorFlow": ["tensorflow", "keras"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "LLM": ["llm", "ia generative", "generative ai"],
    "Statistiques": ["statistique", "statistiques", "statistics"],
    "Pandas": ["pandas", "numpy"],
    "Git": ["git", "github", "gitlab"],
    "API REST": ["api rest", "rest api", "fastapi", "flask", "django"],
    "JavaScript": ["javascript", "react", "node.js"],
    "MongoDB": ["mongodb", "nosql"],
    "Excel": ["excel"],
    "Français": ["francais", "french"],
    "Anglais": ["anglais", "english"],
}


DIPLOMAS = {  # The level of each diploma name (small letters, no accents)
    "technicien specialise": 2,  # Bac+2
    "bts": 2,  # Bac+2
    "dut": 2,  # Bac+2
    "licence": 3,  # Bac+3
    "bachelor": 3,  # Bac+3
    "master": 5,  # Bac+5
    "ingenieur d'etat": 5,  # Bac+5
    "diplome d'ingenieur": 5,  # Bac+5
}


def clean(text):  # Prepare a text so two texts can be compared
    text = unicodedata.normalize("NFKD", text.lower())  # Small letters, and separate letters from accents
    text = "".join(c for c in text if not unicodedata.combining(c))  # Remove the accents
    return " ".join(text.replace("’", "'").split())  # Same apostrophe everywhere, single spaces


def find_skills(text):  # Find the skills written in a text
    text = clean(text)  # Clean the text first
    found = set()  # Empty group of skills
    for skill, words in SKILLS.items():  # Take the skills one by one
        for word in words:  # Try each way to write it
            if re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text):  # Search the whole word (java is not javascript)
                found.add(skill)  # Keep this skill
    return found  # Give back all the skills found


def find_diplomas(text):  # Find the diploma levels written in a text
    text = clean(text)  # Clean the text first
    levels = [int(n) for n in re.findall(r"bac\s*\+\s*(\d)", text)]  # Levels written like Bac+2
    for name, level in DIPLOMAS.items():  # Take the diploma names one by one
        for match in re.finditer(r"(?<!\w)(?<!scrum )" + name + r"(?!\w)", text):  # Find each place where the name is written ("scrum master" is not a diploma)
            before = text[max(0, match.start() - 25):match.start()]  # The 25 letters before the name
            after = text[match.end():match.end() + 80]  # The 80 letters after the name
            present = re.match(r"\D*\d{4} ?\W ?present", after)  # The next date looks like "2026 - Présent"
            running = re.match(r"[^.]*en cours", after)  # The same sentence says "en cours"
            not_finished = "actuellement" in before or present or running  # True if the person is still studying
            if not not_finished:  # Count only the finished diplomas
                levels.append(level)  # Keep this level
    return levels  # Give back all the levels, for example [2, 3]


def find_years(text):  # Find the years of experience asked in the offer
    years = r"(\d+)\s*(?:(?:a|-)\s*\d+\s*)?ans?\b"  # Finds "2 ans" and "2 a 3 ans"
    pattern = years + r"[^.]{0,30}experience|experience[^.]{0,40}?" + years  # The number must be near the word "experience"
    match = re.search(pattern, clean(text))  # Search in the clean text
    return int(match.group(1) or match.group(2)) if match else None  # The number, or None if there isn't one


def justify(result, my_years):  # Write the reasons behind the decision
    reasons = []  # Empty list of sentences

    if result["offer_field"] == result["cv_field"]:  # If the field is the same
        reasons.append(f"+ Le poste est dans le même domaine que votre CV : {result['offer_field']}.")  # Good point
    else:  # If the field is different
        reasons.append(f"- Le poste est dans le domaine {result['offer_field']}, mais votre CV correspond à {result['cv_field']}.")  # Weak point

    if result["matching_skills"]:  # If some skills match
        reasons.append("+ Vous avez ces compétences : " + ", ".join(result["matching_skills"]) + ".")  # Good point
    if result["missing_skills"]:  # If some skills are missing
        reasons.append("- Ces compétences ne sont pas dans votre CV : " + ", ".join(result["missing_skills"]) + ".")  # Weak point
    if not result["matching_skills"] and not result["missing_skills"]:  # If no known skill was found in the offer
        reasons.append("? Aucune compétence connue trouvée dans cette offre, vérifiez vous-même.")  # Warning

    if "diploma_needed" in result:  # Only if the offer asks for a diploma
        if result["diploma_ok"]:  # If the CV has the level
            reasons.append(f"+ Votre diplôme est suffisant ({result['diploma_needed']} demandé).")  # Good point
        else:  # If the level is too low or not written in the CV
            reasons.append(f"- L'offre demande {result['diploma_needed']}, niveau non trouvé dans votre CV.")  # Weak point

    if "years_needed" in result:  # Only if the offer asks for experience
        sign = "+" if my_years >= result["years_needed"] else "-"  # Good point or weak point
        reasons.append(f"{sign} Expérience : {result['years_needed']} an(s) demandé(s), vous avez {my_years:g} an(s).")  # Compare the years

    return reasons  # Give back all the sentences


def compare(model, cv_text, my_years, offer_title, offer_text):  # Compare one CV with one offer
    points = 0  # Points won
    maximum = 0  # Points possible
    details = {}  # Explanations for the client

    offer_field = model.predict([" ".join(offer_title.lower().split())])[0]  # The AI finds the field of the offer
    cv_field = model.predict([" ".join(cv_text.lower().split())])[0]  # The AI finds the field of the CV
    maximum += 20  # The field is worth 20 points
    points += 20 if offer_field == cv_field else 0  # All the points if it is the same field
    details["offer_field"] = offer_field  # Show the field of the offer
    details["cv_field"] = cv_field  # Show the field of the CV

    needed = find_skills(offer_title + " " + offer_text)  # Skills asked by the offer
    owned = find_skills(cv_text)  # Skills in the CV
    if needed:  # Only if the offer asks for skills we know
        maximum += 50  # Skills are worth 50 points
        points += 50 * len(needed & owned) / len(needed)  # Example: 3 skills out of 4 = 37.5 points
    details["matching_skills"] = sorted(needed & owned)  # In both the offer and the CV
    details["missing_skills"] = sorted(needed - owned)  # In the offer but not in the CV

    diplomas = find_diplomas(offer_text)  # Diplomas asked by the offer
    if diplomas:  # Only if the offer asks for a diploma
        maximum += 15  # The diploma is worth 15 points
        details["diploma_ok"] = max(find_diplomas(cv_text), default=0) >= min(diplomas)  # True if the CV has at least the lowest level asked
        points += 15 if details["diploma_ok"] else 0  # All the points, or nothing
        details["diploma_needed"] = f"Bac+{min(diplomas)}"  # Show the level asked

    years = find_years(offer_text)  # Experience asked by the offer
    if years:  # Only if the offer asks for experience
        maximum += 15  # Experience is worth 15 points
        points += 15 * min(1, my_years / years)  # Example: 1 year out of 2 = half of the points
        details["years_needed"] = years  # Show the years asked

    score = round(points / maximum * 100)  # Turn the points into a score out of 100
    if score >= 70:  # 70 or more
        decision = "Apply"  # Good match
    elif score >= 40:  # From 40 to 69
        decision = "Maybe"  # Average match
    else:  # Less than 40
        decision = "Skip"  # Weak match
    result = {"score": score, "decision": decision, **details}  # Put everything together
    result["reasons"] = justify(result, my_years)  # Add the justification
    return result  # Send everything back
