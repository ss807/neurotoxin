import itertools
import random

def generate_names():
    # 1. Personas / Subjects (Who is it for?)
    personas = [
        "clinic", "doc", "med", "health", "care", "pract", "hosp", "patient", 
        "cure", "heal", "life", "body", "mind", "pulse", "vital", "well",
        "physio", "derma", "dent", "pedia", "opti", "gyn", "cardio", "neuro", 
        "psych", "onco", "surgi", "radio", "lab", "pharma"
    ]

    # 2. Tech / System / SaaS Roots (What is it?)
    systems = [
        "os", "stack", "flow", "sync", "link", "hub", "sys", "system", "tech",
        "ware", "soft", "app", "desk", "space", "base", "grid", "node", "nexus",
        "platform", "engine", "cloud", "net", "web", "site", "zone", "portal",
        "bridge", "gateway", "connect", "pilot", "guide", "mate", "pal", "kit"
    ]

    # 3. Qualities / Adjectives (What is it like?)
    qualities = [
        "pro", "smart", "swift", "fast", "easy", "safe", "secure", "tru", "pure",
        "omni", "pan", "zen", "core", "prime", "max", "ultra", "neo", "next",
        "top", "best", "first", "alpha", "apex", "peak", "nova", "flux", "aura"
    ]

    # 4. Suffixes (Modern SaaS endings)
    suffixes = [
        "ly", "ify", "io", "ia", "co", "hq", "box", "pad", "ai", "x", "plus",
        "go", "now", "app", "sys", "inc", "labs", "works"
    ]

    combinations = set()

    # Pattern A: Quality + System (e.g., SmartFlow, ProStack)
    for q in qualities:
        for s in systems:
            combinations.add(f"{q}{s}")

    # Pattern B: Persona + System (e.g., ClinicOS, DocHub)
    for p in personas:
        for s in systems:
            combinations.add(f"{p}{s}")

    # Pattern C: Quality + Persona (e.g., SwiftCare, OmniHealth)
    for q in qualities:
        for p in personas:
            combinations.add(f"{q}{p}")

    # Pattern D: Persona + Suffix (e.g., Clinicly, Medify)
    for p in personas:
        for s in suffixes:
            combinations.add(f"{p}{s}")
            # Double check for vowel overlap (e.g. med + ify -> medify)
            if p.endswith(s[0]): 
                combinations.add(f"{p}{s[1:]}")

    # Pattern E: System + Suffix (e.g., Flowify, Syncio)
    for sys in systems:
        for suf in suffixes:
            combinations.add(f"{sys}{suf}")

    # Pattern F: Short Abstract (Quality + Suffix)
    for q in qualities:
        for s in suffixes:
            combinations.add(f"{q}{s}")

    return sorted(list(combinations))

if __name__ == "__main__":
    names = generate_names()
    
    # Save to file
    output_file = "domain_ideas.csv"
    with open(output_file, "w") as f:
        f.write("Domain Name Idea\n")
        for name in names:
            f.write(f"{name}\n")
            
    print(f"Generated {len(names)} unique domain ideas. Saved to {output_file}")
    # Print a sample
    print("Sample:", ", ".join(names[:20]))
