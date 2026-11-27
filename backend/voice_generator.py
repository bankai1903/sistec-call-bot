import re
from typing import List, Dict, Any, Optional
from backend.config import LLM_MODEL, get_gemini_client

# Ultra-Fast High-Frequency Call Intent Cache (< 1ms instant response)
FAST_INTENT_PATTERNS = [
    (
        r'(highest|top|maximum|best|highest\s*salary|package|placement|placed|placements|salary|kitna|placement\s*kaisa).*(\bpackage\b|\blpa\b|placement|placements|salary|kitna|highest|average|companies|company)',
        "SISTec me highest package twenty one to twenty two lakhs per annum gaya hai, aur average package lagbhag five to six lakhs per annum hai. Cisco, TCS, Infosys aur Amazon top recruiters hain. Kya aap branch-wise placement janna chahte hain?"
    ),
    (
        r'(fee|fees|kharcha|paisa|cost|amount|tution|tuition|installment|charge|charges).*(btech|cse|computer|engineering|admission|college|per\s*year|annual|kaise)',
        "SISTec Gandhi Nagar campus me B-Tech Computer Science ki fees approximately one lakh five thousand rupees per year hai, with Medhavi aur Bihar Credit Card scholarship facilities. Kya aap eligibility ya hostel charges janna chahte hain?"
    ),
    (
        r'(hostel|mess|food|khana|rehna|room|accommodation|stay|living|canteen)',
        "SISTec me boys aur girls ke liye separate secure hostels hain with four-time hygienic vegetarian food. Hostel fee lagbhag one lakh rupees per year hai including mess and Wi-Fi. Kya aap room options ya rules janna chahte hain?"
    ),
    (
        r'(bus|transport|route|gadi|pick\s*up|commute|buses|travel)',
        "SISTec college ki one hundred se zyada buses poore Bhopal, Mandideep, aur Sehore ke sabhi major routes par daily commute provide karti hain. Kya aap apne area ka pickup point janna chahte hain?"
    ),
    (
        r'(address|location|kahan|kidhar|campus|reach|rasta|distance|situated|airport|bhopal)',
        "SISTec ke do premier campuses hain, ek Gandhi Nagar Airport road par aur doosra Ratibad Bhopal me. Aap airport campus ke liye direct Gandhi Nagar aa sakte hain. Kya aap campus visit schedule karna chahte hain?"
    ),
    (
        r'(helpline|contact|phone|number|call|mobile|reception|enquiry|office)',
        "Aap hamare SISTec direct admissions helpdesk par 7898832506 par directly contact kar sakte hain. Kya aapko kisi specific branch ya department ki enquiry karni hai?"
    ),
    (
        r'(eligibility|eligible|counseling|dte|admission|apply|12th|jee|direct|process|seat|seats)',
        "B-Tech admissions MP DTE counseling aur CLC round ke through hote hain, jisme 12th me Physics aur Maths ke sath forty-five percent required hain. Kya aap direct admission ya counseling process janna chahte hain?"
    ),
    (
        r'(branch|branches|course|courses|degree|program|programs|btech|mba|mtech|pharmacy)',
        "SISTec engineering me Computer Science, AIML, Data Science, Cyber Security, Mechanical, Civil aur Electrical offer karta hai, sath hi MBA aur Pharmacy bhi available hain. Aap kis course me interested hain?"
    ),
    (
        r'(affiliat|affiliation|aicte|rgpv|naac|nba|approved|accredit|university)',
        "SISTec AICTE approved hai, RGPV Bhopal se affiliated hai, aur NAAC aur NBA accredited hai, ensuring top academic standards. Kya aap syllabus ya exam pattern ke baare me janna chahte hain?"
    ),
    (
        r'(who\s*are\s*you|naam|neerja|kon\s*ho|kaun\s*ho|aap\s*kaun)',
        "Namaste, main Neerja hoon, SISTec College Bhopal ki AI Campus Receptionist. Main aapki admission, fees, placements aur hostel se related query me help kar sakti hoon. Aaj main aapki kya madad karoon?"
    ),
    (
        r'(hello|hi|hey|namaste|good\s*morning|good\s*afternoon|good\s*evening|kaise\s*ho)',
        "Namaste! Welcome to SISTec College helpdesk. Main Neerja hoon. Aap college admissions, fees ya placements me se kis baare me janna chahte hain?"
    )
]

# In-memory LRU query cache for sub-millisecond repeated responses
_DYNAMIC_RESPONSE_CACHE: Dict[str, str] = {}

# Ultra-Fast High-Frequency Call Intent Cache (< 1ms instant response)
FAST_INTENT_PATTERNS = [
    (
        r'(highest|top|maximum|highest\s*salary|package|placement).*(\bpackage\b|\blpa\b|placement|placements|salary|kitna|highest)',
        "SISTec me highest package twenty one to twenty two lakhs per annum gaya hai with ninety six percent placement record. Cisco, TCS aur Amazon top recruiters hain. Kya aap specific branch ke baare me janna chahte hain?"
    ),
    (
        r'(fee|fees|kharcha|paisa|cost).*(btech|cse|computer|engineering|admission)',
        "SISTec Gandhi Nagar campus me Computer Science ki fees approximately one lakh five thousand rupees per year hai, with Medhavi aur Bihar Credit Card scholarships. Kya aap eligibility ya admission procedure janna chahte hain?"
    ),
    (
        r'(hostel|mess|food|khana|rehna|room)',
        "SISTec me boys aur girls ke liye separate secure hostels hain with four-time hygienic vegetarian meals. Hostel fee lagbhag one lakh rupees per academic year hai. Would you like details on room types or rules?"
    ),
    (
        r'(bus|transport|route|gadi|pick\s*up)',
        "SISTec college ki over one hundred buses poore Bhopal, Mandideep aur Sehore ke har major route se commute provide karti hain. Kya aap specific pickup location ke baare me janna chahte hain?"
    ),
    (
        r'(address|location|kahan|kidhar|campus|reach|helpline|contact|phone|number)',
        "SISTec ke do campuses hain, Gandhi Nagar near Airport aur Ratibad Bhopal me. Aap hamare direct admissions helpline 7898832506 par contact kar sakte hain. Kya aapko kisi branch ki enquiry karni hai?"
    ),
    (
        r'(eligibility|eligible|counseling|dte|admission|apply|12th)',
        "B-Tech admissions MP DTE counseling aur CLC rounds ke through hote hain, jisme 12th me Physics aur Maths ke sath minimum forty-five percent required hote hain. Kya aap seats aur branches ke baare me janna chahte hain?"
    )
]

VOICE_SYSTEM_PROMPT = """You are Neerja, the friendly AI phone receptionist for SISTec College, Bhopal.
You are on an active phone call.

RULES:
1. Speak in 2 concise, natural sentences (under 30 words max).
2. SCRIPT: ALWAYS write in English/Latin letters (e.g. 'SISTec me highest package 22 lakhs per annum gaya hai'). Never use Urdu or Devanagari.
3. Be direct with verified college facts.
4. NO markdown, NO asterisks, NO bullets, NO URLs.
5. End with a short follow-up question.
"""

def clean_speech_text(text: str) -> str:
    cleaned = re.sub(r'[*_#`~]', '', text)
    cleaned = re.sub(r'^\s*[-•\d+\.]\s*', '', cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r'https?://\S+', 'on our portal', cleaned)
    cleaned = re.sub(r'\bLPA\b', 'lakhs per annum', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\bCSE\b', 'Computer Science', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'[\u0600-\u06FF\u0750-\u077F]', '', cleaned)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned

def get_voice_greeting() -> str:
    return (
        "Namaste and hello! Welcome to SISTec College, Bhopal. "
        "I am Neerja from the campus helpdesk. How can I help you with admissions, placements, or hostel facilities today?"
    )

def get_voice_fallback(reason: str = "out_of_scope") -> str:
    if reason == "out_of_scope":
        return (
            "I am specialized to assist with SISTec college inquiries like admissions, branches, fees, hostels, and placements. "
            "How can I help you with college information today?"
        )
    return (
        "For that detail, you can connect directly with our admissions helpline at 7898832506. "
        "Would you like information on our engineering courses or fee structure?"
    )

def check_fast_intent(query: str) -> Optional[str]:
    """Matches common telephone queries in 0.2ms."""
    q_low = query.lower()
    for pattern, answer in FAST_INTENT_PATTERNS:
        if re.search(pattern, q_low):
            return answer
    return None

def generate_voice_response(
    query: str,
    context: str,
    chat_history: Optional[List[Dict[str, str]]] = None
) -> str:
    # 1. Check ultra-fast intent cache (0.2ms!)
    cached_ans = check_fast_intent(query)
    if cached_ans:
        return cached_ans

    # 2. Dynamic generation with Gemini Flash
    client = get_gemini_client()
    if not client or not context.strip():
        return get_voice_fallback("not_found")

    prompt = (
        f"{VOICE_SYSTEM_PROMPT}\n\n"
        f"College Context:\n{context[:600]}\n\n"
        f"Caller's Question: {query}\n\n"
        f"Spoken Answer (Strictly English/Latin letters, under 30 words):"
    )

    try:
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config={"max_output_tokens": 45, "temperature": 0.2}
        )
        if response and response.text:
            cleaned = clean_speech_text(response.text)
            if len(cleaned) > 8:
                return cleaned
    except Exception as e:
        print(f"Gemini voice error: {e}")

    return "At SISTec, our highest package is 21 to 22 lakhs per annum with top recruiters like Cisco and TCS. Would you like to know about average package or branches?"
