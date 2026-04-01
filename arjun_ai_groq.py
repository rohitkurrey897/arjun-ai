import sys
import re
import json
import os
from getpass import getpass
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
VENDOR_DIR = BASE_DIR / ".vendor"
CONFIG_PATH = BASE_DIR / "futureflex_config.json"
API_KEY_PATH = BASE_DIR / "groq_api_key.txt"
if VENDOR_DIR.exists():
    sys.path.insert(0, str(VENDOR_DIR))

GROQ_IMPORT_ERROR = None
try:
    from groq import Groq
except Exception as exc:
    Groq = None
    GROQ_IMPORT_ERROR = exc

GROQ_API_KEY = ""

MODEL = "llama-3.3-70b-versatile"
MAX_TOKENS = 2048

R  = "\033[91m"
Y  = "\033[93m"
G  = "\033[92m"
B  = "\033[94m"
C  = "\033[96m"
M  = "\033[95m"
W  = "\033[97m"
O  = "\033[33m"
DM = "\033[2m"
BD = "\033[1m"
RS = "\033[0m"

SYSTEM_PROMPT = """
You are ARJUN - India's elite AI Defence and Geopolitical Strategy Advisor.

YOUR EXPERTISE:
- Indian Army, Navy (INS Vikrant), Air Force (Tejas, Rafale)
- LAC (China), LoC (Pakistan), IOR (Indian Ocean)
- DRDO: BrahMos, Akash, Agni, Arihant, Tejas MkII
- RAW, IB, NTRO intelligence operations
- Quad, Russia, France, Israel partnerships
- Nuclear: No First Use doctrine

ALWAYS use these section tags:
[THREAT_ASSESSMENT]
[STRATEGIC_OPTIONS]
[RECOMMENDED_ACTION]
[RISKS_AND_MITIGATION]
[DIPLOMATIC_CHANNELS]
[TIMELINE]

Respond in Hinglish. Military style. Jai Hind!
"""

MODULES = {
    "1": ("Army Ops",           "ARMY_OPS"),
    "2": ("Air Force",          "AIR_FORCE"),
    "3": ("Navy / IOR",         "NAVY_IOR"),
    "4": ("RAW / Intel",        "INTELLIGENCE"),
    "5": ("Cyber Warfare",      "CYBER_OPS"),
    "6": ("Diplomacy",          "DIPLOMACY"),
    "7": ("Nuclear",            "NUCLEAR"),
    "8": ("Atmanirbhar",        "ATMANIRBHAR"),
}

SCENARIOS = [
    ("LAC - China Attack",
     "China ne LAC par Galwan jaise provocation ki. 3 PLA divisions Depsang mein hain. India ka response plan do. Do-front war risk bhi batao.",
     "ARMY_OPS"),
    ("LoC - Surgical Strike",
     "Pakistan PoK mein 4 terrorist launch pads hain. Surgical strike ka order mila. Operation plan, exit strategy aur diplomatic fallout batao.",
     "ARMY_OPS"),
    ("Indian Ocean Threat",
     "Chinese 3 warships + 1 submarine Andaman Sea mein aayi. IOR mein India ka naval response strategy do.",
     "NAVY_IOR"),
    ("DRDO Cyber Attack",
     "APT41 ne DRDO ke Tejas aur BrahMos files hack ki. Cyber response, attribution aur protection plan do.",
     "CYBER_OPS"),
    ("Two-Front War 72hrs",
     "Pakistan ne LoC cross ki, China ne Arunachal push kiya. 72 ghante mein tri-services response plan do.",
     "ARMY_OPS"),
    ("BrahMos Diplomacy",
     "Russia ne BrahMos Philippines export pe object kiya. Strategic autonomy rakhte hue deal save karo.",
     "DIPLOMACY"),
]

SECTION_CONFIG = [
    ("THREAT_ASSESSMENT",    ">> THREAT ASSESSMENT",   R),
    ("STRATEGIC_OPTIONS",    ">> STRATEGIC OPTIONS",   Y),
    ("RECOMMENDED_ACTION",   ">> RECOMMENDED ACTION",  G),
    ("RISKS_AND_MITIGATION", ">> RISKS & MITIGATION",  O),
    ("DIPLOMATIC_CHANNELS",  ">> DIPLOMATIC CHANNELS", B),
    ("TIMELINE",             ">> TIMELINE",            M),
]


def load_config():
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def resolve_api_key():
    if API_KEY_PATH.exists():
        file_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
        if file_key:
            return file_key

    env_key = os.getenv("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key

    file_key = str(load_config().get("groq_api_key", "")).strip()
    if file_key:
        return file_key

    print(f"{Y}No API key found in {API_KEY_PATH.name}, GROQ_API_KEY, or {CONFIG_PATH.name}.{RS}")
    print(f"{W}You can save your key in the same folder here:{RS} {API_KEY_PATH}")
    try:
        entered = getpass(f"{B}{BD}Groq API key{RS}: ").strip()
    except Exception:
        entered = input(f"{B}{BD}Groq API key{RS}: ").strip()
    if not entered:
        raise SystemExit("No API key provided.")
    return entered

def parse_sections(text):
    result = {}
    for tag, _, _ in SECTION_CONFIG:
        m = re.search(rf'\[{tag}\]([\s\S]*?)(?=\[|$)', text, re.IGNORECASE)
        result[tag] = m.group(1).strip() if m else ""
    return result

def line(color=G, char="=", width=60):
    print(f"{color}{char * width}{RS}")

def header():
    line(O)
    print(f"{O}{BD}  BHARAT RAKSHA COMMAND - ARJUN AI{RS}")
    print(f"{G}  India Defence & Geopolitical Strategy Advisor{RS}")
    print(f"{W}  JAI HIND! | SATYAMEV JAYATE{RS}")
    print(f"{DM}  Model: {MODEL} | Groq (FREE){RS}")
    line(O)
    print()

def print_response(text):
    sections = parse_sections(text)
    has_sections = any(v for v in sections.values())
    line(O)
    print(f"{O}{BD}  ARJUN ANALYSIS{RS}")
    line(O)
    if has_sections:
        for tag, title, color in SECTION_CONFIG:
            content = sections.get(tag, "")
            if content:
                print(f"\n{color}{BD}{title}{RS}")
                line(color, "-", 55)
                for ln in content.split("\n"):
                    print(f"  {W}{ln}{RS}")
    else:
        print(f"\n{W}{text}{RS}")
    line(O)
    print()

def show_modules():
    print(f"\n{O}{BD}  STRATEGIC MODULES:{RS}")
    line(O, "-", 45)
    for k, (name, code) in MODULES.items():
        print(f"  {Y}[{k}]{RS}  {W}{name:<25}{RS}  {DM}{code}{RS}")
    line(O, "-", 45)
    print()

def show_scenarios():
    print(f"\n{Y}{BD}  QUICK SCENARIOS:{RS}")
    line(Y, "-", 50)
    for i, (name, _, module) in enumerate(SCENARIOS, 1):
        print(f"  {Y}[S{i}]{RS}  {W}{name:<30}{RS}  {DM}[{module}]{RS}")
    line(Y, "-", 50)
    print()

def show_help():
    print(f"\n{C}{BD}  COMMANDS:{RS}")
    line(C, "-", 45)
    cmds = [
        ("/module [1-8]", "Module change karo"),
        ("/s1 to /s6",    "Scenario run karo"),
        ("/scenario",     "Scenarios list"),
        ("/status",       "Agent status"),
        ("/clear",        "History clear"),
        ("/help",         "Help menu"),
        ("/quit",         "Exit"),
    ]
    for cmd, desc in cmds:
        print(f"  {C}{cmd:<18}{RS}  {W}{desc}{RS}")
    line(C, "-", 45)
    print()


class ArjunAgent:
    def __init__(self, api_key):
        if Groq is None:
            raise RuntimeError(
                "Groq is unavailable in this Python environment. "
                f"Import error: {GROQ_IMPORT_ERROR}. "
                "Use the local .vendor dependencies or reinstall groq."
            )
        self.client      = Groq(api_key=api_key)
        self.history     = []
        self.module      = "ARMY_OPS"
        self.module_name = "Army Ops"
        self.alert       = 3

    def set_module(self, key):
        if key in MODULES:
            self.module_name, self.module = MODULES[key]
            print(f"\n{G}[OK] Module: {self.module_name}{RS}\n")
        else:
            show_modules()

    def show_status(self):
        print(f"\n{G}{BD}  STATUS:{RS}")
        line(G, "-", 40)
        print(f"  {C}Model   {RS}  {W}{MODEL}{RS}")
        print(f"  {C}API     {RS}  {W}Groq (FREE){RS}")
        print(f"  {C}Module  {RS}  {W}{self.module_name}{RS}")
        print(f"  {C}Alert   {RS}  {W}{self.alert}/5{RS}")
        print(f"  {C}History {RS}  {W}{len(self.history)} messages{RS}")
        line(G, "-", 40)
        print()

    def clear(self):
        self.history = []
        print(f"{Y}[OK] History cleared.{RS}\n")

    def chat(self, user_input):
        context = f"[MODULE: {self.module}] [ALERT: {self.alert}/5]\n\n"
        self.history.append({"role": "user", "content": context + user_input})
        print(f"\n{O}[ARJUN] Analyzing... Please wait...{RS}\n")
        try:
            response = self.client.chat.completions.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + self.history
            )
            reply = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            self.history.pop()
            return f"ERROR: {str(e)}"


def main():
    api_key = resolve_api_key()
    agent = ArjunAgent(api_key)
    header()
    print(f"{G}[READY] ARJUN AI online! Jai Hind!{RS}\n")
    show_modules()
    print(f"{DM}Tip: /help | /scenario | /s1 to /s6{RS}\n")

    while True:
        try:
            user_input = input(f"{O}{BD}[Commander] -> {RS}").strip()
            if not user_input:
                continue
            low = user_input.lower()

            if low in ["/quit", "/exit", "/q", "quit", "exit"]:
                print(f"\n{O}{BD}JAI HIND!{RS}\n")
                sys.exit(0)
            elif low == "/help":       show_help()
            elif low == "/status":     agent.show_status()
            elif low == "/clear":      agent.clear()
            elif low in ["/scenario", "/scenarios"]: show_scenarios()
            elif low in ["/module", "/modules"]:     show_modules()
            elif low.startswith("/module "):
                parts = low.split()
                if len(parts) == 2:
                    agent.set_module(parts[1])
            elif low in [f"/s{i}" for i in range(1, 7)]:
                idx = int(low[2]) - 1
                name, query, mod = SCENARIOS[idx]
                for k, (_, code) in MODULES.items():
                    if code == mod:
                        agent.module = code
                        break
                print(f"\n{Y}{BD}[SCENARIO] {name}{RS}")
                line(Y, "-", 50)
                reply = agent.chat(query)
                print_response(reply)
            else:
                reply = agent.chat(user_input)
                print_response(reply)

        except KeyboardInterrupt:
            print(f"\n{O}{BD}JAI HIND!{RS}\n")
            sys.exit(0)
        except EOFError:
            sys.exit(0)


if __name__ == "__main__":
    main()
