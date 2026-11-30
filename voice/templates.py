"""
Conversational templates for the Universal Voice-First Assistant.
Supports Hindi, English, Hinglish, Marathi, and Gujarati.
"""
from typing import Any

TEMPLATES = {
    "hi-IN": {
        "welcome": "नमस्ते! मैं आपका पर्सनल वॉयस असिस्टेंट हूँ। आप स्विगी, जोमैटो से खाना, ब्लिंकिट से राशन, या ओला-उबर से कैब कभी भी बुक कर सकते हैं। बताइए, आज मैं आपकी क्या मदद करूँ?",
        "ask_service": "आप क्या करना चाहेंगे? जैसे खाना ऑर्डर करना, ग्रोसरी मंगाना या कैब बुक करना?",
        "food_found": "{restaurant} से {item} मिल गया है। कीमत ₹{price} है। क्या इसे कार्ट में जोड़ दूँ?",
        "food_added": "{item} आपके {provider} कार्ट में जोड़ दिया गया है। कुल योग ₹{total} है। क्या आप चेकआउट करना चाहते हैं या कुछ और जोड़ना है?",
        "grocery_found": "{brand} {item} मिल गया है। ₹{price} प्रति {unit}। क्या कार्ट में जोड़ूँ?",
        "grocery_added": "{item} कार्ट में जोड़ दिया गया है। कार्ट में अब कुल ₹{total} का सामान है।",
        "ride_options": "{pickup} से {destination} के लिए {provider} पर ₹{fare} (लगभग {eta} मिनट) उपलब्ध है। क्या मैं यह राइड कन्फर्म कर दूँ?",
        "ask_pickup": "आपका पिकअप लोकेशन क्या रहेगा?",
        "ask_dest": "आपको कहाँ जाना है? अपना डेस्टिनेशन बताइये।",
        "confirm_order": "आपका {provider} ऑर्डर: {summary}। कुल राशि ₹{total} है। क्या मैं ऑर्डर प्लेस कर दूँ?",
        "order_placed": "आपका {provider} ऑर्डर सफलतापूर्वक प्लेस हो गया है! ऑर्डर आईडी {order_id}। अनुमानित डिलीवरी समय {eta} मिनट।",
        "ride_confirmed": "आपकी {provider} कैब बुक हो गई है! ड्राइवर: {driver} ({vehicle})। OTP है {otp}। कैब {eta} मिनट में पहुँच रही है।",
        "order_status": "आपका ऑर्डर {order_id} अभी '{status}' स्थिति में है। डिलीवरी पार्टनर रास्ते में है।",
        "ride_status": "आपकी राइड {status} है। ड्राइवर {eta} मिनट में पिकअप पॉइंट पर होंगे।",
        "cart_empty": "आपका कार्ट अभी खाली है। क्या आप कुछ ऑर्डर करना चाहते हैं?",
        "cart_summary": "आपके कार्ट में {count} आइटम हैं, कुल योग ₹{total}। क्या मैं चेकआउट कर दूँ?",
        "order_cancelled": "ऑर्डर {order_id} सफलतापूर्वक कैंसिल कर दिया गया है।",
        "action_cancelled": "ठीक है, मैंने यह क्रिया रोक दी है। आप नया निर्देश दे सकते हैं।",
        "err_generic": "माफ़ कीजिए, मुझे समझने में थोड़ी परेशानी हुई। क्या आप दोबारा कह सकते हैं?",
        "err_not_found": "क्षमा करें, '{query}' के लिए कोई परिणाम नहीं मिला। कृपया दूसरा आइटम खोजें।",
        "demo_notice": "यह डेमो मोड में सफलतापूर्वक सिम्युलेट किया गया है।"
    },
    "en-IN": {
        "welcome": "Hello! I am your universal voice assistant. You can order food from Swiggy or Zomato, groceries from Blinkit or Zepto, and book rides on Ola or Uber. How can I help you today?",
        "ask_service": "What would you like to do? Order food, buy groceries, or book a cab?",
        "food_found": "Found {item} from {restaurant} for ₹{price}. Should I add it to your cart?",
        "food_added": "Added {item} to your {provider} cart. Total is ₹{total}. Would you like to checkout or add more?",
        "grocery_found": "Found {brand} {item} at ₹{price} per {unit}. Shall I add it?",
        "grocery_added": "Added {item} to your cart. Cart subtotal is ₹{total}.",
        "ride_options": "Ride from {pickup} to {destination} on {provider} is ₹{fare} (approx {eta} mins away). Shall I book this ride?",
        "ask_pickup": "What is your pickup location?",
        "ask_dest": "Where would you like to go? Please share your destination.",
        "confirm_order": "Your order from {provider}: {summary}. Total payable amount is ₹{total}. Should I place the order?",
        "order_placed": "Your {provider} order has been placed successfully! Order #{order_id}. Estimated delivery in {eta} minutes.",
        "ride_confirmed": "Your {provider} ride is confirmed! Driver: {driver} ({vehicle}). OTP is {otp}. Arriving in {eta} mins.",
        "order_status": "Your order #{order_id} is currently '{status}'. Delivery partner is on the way.",
        "ride_status": "Your ride is '{status}'. Driver will reach your pickup location in {eta} mins.",
        "cart_empty": "Your cart is currently empty. Would you like to order something?",
        "cart_summary": "You have {count} items in your cart totaling ₹{total}. Would you like to checkout?",
        "order_cancelled": "Order #{order_id} has been cancelled.",
        "action_cancelled": "Alright, I've cancelled that action. What else can I do for you?",
        "err_generic": "I'm sorry, I didn't quite catch that. Could you please repeat?",
        "err_not_found": "Sorry, no options found for '{query}'. Please try another search.",
        "demo_notice": "Simulated in Demo Mode."
    },
    "mr-IN": {
        "welcome": "नमस्कार! मी आपला युनिव्हर्सल व्हॉईस असिस्टंट आहे. आपण जेवण, किराणा किंवा कॅब सहज बुक करू शकता. आज मी आपली काय मदत करू?",
        "ask_service": "आपल्याला काय हवे आहे? जेवण मागवणे, किराणा खरेदी किंवा कॅब बुकिंग?",
        "food_found": "{restaurant} कडून {item} सापडले आहे. किंमत ₹{price}. कार्टमध्ये जोडू का?",
        "food_added": "{item} कार्टमध्ये जोडले गेले. एकूण रक्कम ₹{total} आहे. ऑर्डर कन्फर्म करायची का?",
        "grocery_found": "{brand} {item} ₹{price} ला उपलब्ध आहे. कार्टमध्ये टाकू का?",
        "grocery_added": "{item} कार्टमध्ये टाकले आहे. एकूण ₹{total}.",
        "ride_options": "{pickup} ते {destination} साठी {provider} वर ₹{fare} भाडे आहे. ही राइड बुक करू का?",
        "ask_pickup": "आपले पिकअप लोकेशन काय आहे?",
        "ask_dest": "आपल्याला कुठे जायचे आहे?",
        "confirm_order": "आपली {provider} ऑर्डर: {summary}। एकूण रक्कम ₹{total}. ऑर्डर करू का?",
        "order_placed": "आपली ऑर्डर यशस्वीरित्या नोंदवली गेली आहे! ऑर्डर क्र. {order_id}।",
        "ride_confirmed": "आपली कॅब बुक झाली आहे! ड्रायव्हर: {driver} ({vehicle}). OTP {otp}.",
        "order_status": "आपली ऑर्डर {order_id} सध्या '{status}' स्थितीत आहे.",
        "ride_status": "आपली राइड '{status}' आहे.",
        "cart_empty": "आपली कार्ट रिकामी आहे.",
        "cart_summary": "कार्टमध्ये {count} वस्तू आहेत, एकूण ₹{total}।",
        "order_cancelled": "ऑर्डर {order_id} रद्द केली गेली आहे.",
        "action_cancelled": "ठीक आहे, क्रिया रद्द केली आहे.",
        "err_generic": "क्षमस्व, मला समजले नाही. कृपया पुन्हा सांगा.",
        "err_not_found": "'{query}' साठी काही सापडले नाही.",
        "demo_notice": "डेमो मोडमध्ये प्रक्रिया पूर्ण झाली आहे."
    },
    "gu-IN": {
        "welcome": "નમસ્તે! હું તમારો વોઈસ આસિસ્ટન્ટ છું. તમે સ્વિગી, ઝોમેટો, બ્લિન્કિટ અથવા ઓલા-ઉબર ની સેવાઓ સરળતાથી વાપરી શકો છો. આજે તમારી શું મદદ કરું?",
        "ask_service": "તમે શું કરવા માંગો છો? ફૂડ ઓર્ડર, ગ્રોસરી કે કેબ બુકિંગ?",
        "food_found": "{restaurant} માંથી {item} મળ્યું છે. કિંમત ₹{price} છે. શું કાર્ટમાં ઉમેરું?",
        "food_added": "{item} કાર્ટમાં ઉમેરાઈ ગયું છે. કુલ રકમ ₹{total} છે.",
        "grocery_found": "{brand} {item} ₹{price} માં ઉપલબ્ધ છે. કાર્ટમાં ઉમેરું?",
        "grocery_added": "{item} કાર્ટમાં ઉમેર્યું છે. કુલ ₹{total} થયા.",
        "ride_options": "{pickup} થી {destination} માટે {provider} પર ₹{fare} ભાડું છે. કેબ બુક કરી દઉં?",
        "ask_pickup": "તમારું પિકઅપ લોકેશન શું છે?",
        "ask_dest": "તમારે ક્યાં જવું છે? ડેસ્ટિનેશન જણાવો.",
        "confirm_order": "તમારો {provider} ઓર્ડર: {summary}. કુલ ₹{total} છે. શું ઓર્ડર કન્ફર્મ કરું?",
        "order_placed": "તમારો ઓર્ડર સફળતાપૂર્વક થઈ ગયો છે! ઓર્ડર આઈડી {order_id} છે.",
        "ride_confirmed": "તમારી કેબ બુક થઈ ગઈ છે! ડ્રાઈવર: {driver} ({vehicle}). ઓટીપી {otp} છે.",
        "order_status": "તમારો ઓર્ડર #{order_id} હાલ '{status}' સ્થિતિમાં છે.",
        "ride_status": "તમારી રાઈડ '{status}' છે.",
        "cart_empty": "તમારી કાર્ટ ખાલી છે.",
        "cart_summary": "કાર્ટમાં {count} આઇટમ છે, કુલ ₹{total}.",
        "order_cancelled": "ઓર્ડર #{order_id} કેન્સલ થઈ ગયો છે.",
        "action_cancelled": "બરાબર છે, પ્રક્રિયા રદ કરી દીધી છે.",
        "err_generic": "માફ કરજો, મને સમજાયું નહીં. ફરીથી બોલશો?",
        "err_not_found": "'{query}' માટે કોઈ વિકલ્પ મળ્યો નથી.",
        "demo_notice": "ડેમો મોડમાં સફળતાપૂર્વક પૂર્ણ થયું."
    }
}


def say(lang_code: str, key: str, **kwargs: Any) -> str:
    lang = lang_code.strip() if lang_code else "hi-IN"
    base = lang.split("-")[0]
    
    # Try exact match or base language
    pack = TEMPLATES.get(lang)
    if not pack:
        for k, v in TEMPLATES.items():
            if k.startswith(base):
                pack = v
                break
    if not pack:
        pack = TEMPLATES["hi-IN"]

    template = pack.get(key)
    if not template:
        template = TEMPLATES["en-IN"].get(key, key)

    try:
        return template.format(**kwargs)
    except Exception:
        return template
