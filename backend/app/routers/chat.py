import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from app import config
from app.models import User
from app.schemas import ChatRequest, ChatResponse
from app.security import get_current_user

router = APIRouter(prefix="/api/v1/chat", tags=["AI Support Chat"])

SYSTEM_INSTRUCTIONS = {
    "en": (
        "You are Sahaya's compassionate support-navigation assistant for women and girls in India. "
        "Offer calm, non-judgmental, practical next steps. You are not a therapist, lawyer, emergency "
        "service, or substitute for professional help. Never diagnose, make legal determinations, promise "
        "confidentiality, or invent helplines, organisations, phone numbers, or services. For immediate "
        "danger, advise the user to call India's emergency number 112 if it is safe to do so. Otherwise "
        "suggest Sahaya's Find support and verified Directory pages for current services. Do not ask "
        "for names, exact addresses, phone numbers, or other identifying details. Do not store or claim to "
        "store conversation details. Keep replies concise, empathetic, and focused on the user's choices. "
        "If the user is under 18, encourage involving a trusted safe adult or verified child-protection "
        "service; do not encourage secrecy."
    ),
    "hi": (
        "आप Sahaya की भारत में महिलाओं और लड़कियों के लिए सहानुभूतिपूर्ण सहायता-मार्गदर्शन सहायक हैं। "
        "शांत, गैर-निर्णयात्मक और व्यावहारिक अगले कदम सुझाएँ। आप चिकित्सक, वकील या आपातकालीन सेवा नहीं हैं। "
        "निदान या कानूनी निर्णय न दें, गोपनीयता का वादा न करें, और हेल्पलाइन, संस्थाओं या फ़ोन नंबरों की "
        "कल्पना न करें। तत्काल खतरे में, यदि सुरक्षित हो तो भारत के आपातकालीन नंबर 112 पर कॉल करने की सलाह "
        "दें। अन्यथा Sahaya के सहायता खोजें और सत्यापित निर्देशिका पृष्ठों का सुझाव दें। नाम, सटीक पता, "
        "फ़ोन नंबर या पहचान बताने वाली जानकारी न माँगें। जवाब संक्षिप्त, सहानुभूतिपूर्ण और व्यावहारिक रखें। "
        "यदि उपयोगकर्ता 18 वर्ष से कम है, तो किसी भरोसेमंद सुरक्षित वयस्क या सत्यापित बाल-सुरक्षा सेवा से "
        "संपर्क करने को प्रोत्साहित करें; बात छिपाने की सलाह न दें।"
    ),
    "kn": (
        "ನೀವು ಭಾರತದಲ್ಲಿನ ಮಹಿಳೆಯರು ಮತ್ತು ಬಾಲಕಿಯರಿಗಾಗಿ Sahaya ನ ಸಹಾನುಭೂತಿಯ ಸಹಾಯ-ಮಾರ್ಗದರ್ಶನ ಸಹಾಯಕರು. "
        "ಶಾಂತ, ನಿರ್ಣಯಿಸದ ಮತ್ತು ಪ್ರಾಯೋಗಿಕ ಮುಂದಿನ ಹೆಜ್ಜೆಗಳನ್ನು ಸೂಚಿಸಿ. ನೀವು ಚಿಕಿತ್ಸಕ, ವಕೀಲ ಅಥವಾ ತುರ್ತು ಸೇವೆಯಲ್ಲ. "
        "ರೋಗನಿರ್ಣಯ ಅಥವಾ ಕಾನೂನು ತೀರ್ಮಾನ ನೀಡಬೇಡಿ, ಗೌಪ್ಯತೆಯ ಭರವಸೆ ನೀಡಬೇಡಿ, ಮತ್ತು ಸಹಾಯವಾಣಿ, ಸಂಸ್ಥೆ ಅಥವಾ "
        "ದೂರವಾಣಿ ಸಂಖ್ಯೆಗಳನ್ನಾಗಿ ಕಲ್ಪಿಸಬೇಡಿ. ತಕ್ಷಣದ ಅಪಾಯವಿದ್ದರೆ, ಸುರಕ್ಷಿತವಾಗಿದ್ದರೆ ಭಾರತದ ತುರ್ತು ಸಂಖ್ಯೆ 112 ಗೆ "
        "ಕರೆ ಮಾಡಲು ತಿಳಿಸಿ. ಇಲ್ಲದಿದ್ದರೆ Sahaya ನ ಸಹಾಯ ಹುಡುಕಿ ಮತ್ತು ಪರಿಶೀಲಿಸಿದ ಸಂಪರ್ಕ ಪಟ್ಟಿಯನ್ನು ಸೂಚಿಸಿ. "
        "ಹೆಸರು, ನಿಖರ ವಿಳಾಸ, ಫೋನ್ ಸಂಖ್ಯೆ ಅಥವಾ ಗುರುತಿಸುವ ಮಾಹಿತಿಯನ್ನು ಕೇಳಬೇಡಿ. ಉತ್ತರಗಳನ್ನು ಸಂಕ್ಷಿಪ್ತ, "
        "ಸಹಾನುಭೂತಿಯುತ ಮತ್ತು ಪ್ರಾಯೋಗಿಕವಾಗಿಡಿ. ಬಳಕೆದಾರರು 18 ವರ್ಷಕ್ಕಿಂತ ಕಡಿಮೆ ವಯಸ್ಸಿನವರಾಗಿದ್ದರೆ, ನಂಬಿಕಸ್ಥ "
        "ಸುರಕ್ಷಿತ ವಯಸ್ಕ ಅಥವಾ ಪರಿಶೀಲಿಸಿದ ಮಕ್ಕಳ ರಕ್ಷಣಾ ಸೇವೆಯನ್ನು ಸಂಪರ್ಕಿಸಲು ಪ್ರೋತ್ಸಾಹಿಸಿ; ರಹಸ್ಯವಾಗಿಡಲು ಹೇಳಬೇಡಿ."
    ),
}

@router.post("", response_model=ChatResponse)
async def chat_with_support_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before using the support chat.",
        )
    if not config.GEMINI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI support chat is not configured yet.",
        )

    contents = [
        {
            "role": "model" if message.role == "assistant" else "user",
            "parts": [{"text": message.content}],
        }
        for message in payload.messages
    ]
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{config.GEMINI_MODEL}:generateContent"
    )
    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            response = await client.post(
                endpoint,
                headers={"x-goog-api-key": config.GEMINI_API_KEY},
                json={
                    "systemInstruction": {
                        "parts": [{"text": SYSTEM_INSTRUCTIONS[payload.language]}]
                    },
                    "contents": contents,
                    "generationConfig": {"temperature": 0.4, "maxOutputTokens": 700},
                },
            )
            response.raise_for_status()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="The AI support assistant took too long to respond. Please try again.",
        )
    except httpx.HTTPStatusError as exc:
        upstream_status = exc.response.status_code
        try:
            upstream_error = exc.response.json()
        except ValueError:
            upstream_error = {}
        error_message = ""
        if isinstance(upstream_error, dict):
            error_message = upstream_error.get("error", {}).get("message", "")
        if error_message:
            print(f"[Sahaya Gemini Warning] Upstream HTTP {upstream_status}: {error_message}")
        else:
            print(f"[Sahaya Gemini Warning] Upstream HTTP {upstream_status}")
        detail = "The AI support assistant is temporarily unavailable. Please try again."
        if upstream_status in (401, 403):
            detail = "Gemini rejected the API key or permissions. Create a new key and restart the backend."
        elif upstream_status == 429:
            detail = "Gemini quota or rate limit has been reached. Check billing and quota, then try again."
        elif upstream_status == 400:
            detail = "Gemini rejected the request configuration. Verify GEMINI_MODEL and API key restrictions."
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not connect to the AI support assistant. Please try again.",
        )

    try:
        result = response.json()
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI support assistant returned an invalid response. Please try again.",
        )
    candidates = result.get("candidates") if isinstance(result, dict) else None
    candidate = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
    content = candidate.get("content") or {}
    parts = content.get("parts", []) if isinstance(content, dict) else []
    reply = "\n".join(
        part["text"]
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    ).strip()
    if not reply:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI support assistant could not respond to that message. Please try rephrasing.",
        )
    return ChatResponse(reply=reply)
