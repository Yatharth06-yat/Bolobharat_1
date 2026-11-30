"""
Automated Test Suite for Universal Voice AI Assistant Conversational Flow
Verifies:
1. "मुझे कैब बुक करनी है।" -> "बिल्कुल! आपको कहाँ से कहाँ तक जाना है?"
2. "मुझे दूध चाहिए।" -> "ज़रूर! आपको कौन-सा दूध चाहिए? अमूल या मदर डेयरी?"
3. "आज क्या मौसम है?" / "आज मौसम कैसा है?" -> Weather response
4. "मुझे पिज्जा ऑर्डर करना है।" -> Pizza search/cart confirmation
5. "मेरा ऑर्डर कहाँ है?" -> Order tracking
6. "Hello, how are you?" -> Natural polite conversational reply
7. "Mujhe ek litre Amul milk chahiye." -> Add 1L Amul milk
8. "Ek aur add kar do." -> Quantity increment
"""
import unittest
from db.session import get_db, init_db
from db.seed import seed
from agent.pipeline import handle
from agent.memory import reset_session


class TestConversationalQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        seed()

    def test_section_8_consecutive_messages(self):
        db = next(get_db())
        session_key = "test_section_8_session"
        reset_session(session_key)

        print("\n--- Testing Section 8 Message Sequence ---")

        # 1. "मुझे कैब बुक करनी है।"
        r1 = handle(db, user_id=1, transcript="मुझे कैब बुक करनी है।", session_key=session_key)
        print(f"Turn 1: User: 'मुझे कैब बुक करनी है।' -> AI: '{r1['reply']}'")
        self.assertEqual(r1["agent"], "RideAgent")
        self.assertIn("कहाँ", r1["reply"])
        self.assertEqual(r1["state"], "ask_destination")

        # 2. "मुझे दूध चाहिए।"
        r2 = handle(db, user_id=1, transcript="मुझे दूध चाहिए।", session_key=session_key)
        print(f"Turn 2: User: 'मुझे दूध चाहिए।' -> AI: '{r2['reply']}'")
        self.assertEqual(r2["agent"], "GroceryAgent")
        self.assertIn("अमूल", r2["reply"])
        self.assertIn("मदर डेयरी", r2["reply"])
        self.assertEqual(r2["state"], "clarify_brand")

        # 3. "आज क्या मौसम है?"
        r3 = handle(db, user_id=1, transcript="आज क्या मौसम है?", session_key=session_key)
        print(f"Turn 3: User: 'आज क्या मौसम है?' -> AI: '{r3['reply']}'")
        self.assertEqual(r3["agent"], "GeneralAssistantAgent")
        self.assertTrue("मौसम" in r3["reply"] or "weather" in r3["reply"].lower())

        # 3b. "मुझे भूख लगी है।"
        r3b = handle(db, user_id=1, transcript="मुझे भूख लगी है।", session_key=session_key)
        print(f"Turn 3b: User: 'मुझे भूख लगी है।' -> AI: '{r3b['reply']}'")
        self.assertEqual(r3b["agent"], "GeneralAssistantAgent")
        self.assertTrue("खाने" in r3b["reply"] or "ऑर्डर" in r3b["reply"] or "food" in r3b["reply"].lower())

        # 4. "मुझे पिज्जा ऑर्डर करना है।"
        r4 = handle(db, user_id=1, transcript="मुझे पिज्जा ऑर्डर करना है।", session_key=session_key)
        print(f"Turn 4: User: 'मुझे पिज्जा ऑर्डर करना है।' -> AI: '{r4['reply']}'")
        self.assertEqual(r4["agent"], "FoodAgent")
        self.assertEqual(r4["state"], "confirm_needed")
        self.assertIn("Pizza", r4["reply"])

        # 5. "मेरा ऑर्डर कहाँ है?"
        r5 = handle(db, user_id=1, transcript="मेरा ऑर्डर कहाँ है?", session_key=session_key)
        print(f"Turn 5: User: 'मेरा ऑर्डर कहाँ है?' -> AI: '{r5['reply']}'")
        self.assertEqual(r5["agent"], "OrderTrackingAgent")

        # 6. "Hello, how are you?"
        r6 = handle(db, user_id=1, transcript="Hello, how are you?", session_key=session_key)
        print(f"Turn 6: User: 'Hello, how are you?' -> AI: '{r6['reply']}'")
        self.assertEqual(r6["agent"], "GreetingHandler")
        self.assertTrue("ठीक" in r6["reply"] or "good" in r6["reply"].lower() or "great" in r6["reply"].lower() or "badhiya" in r6["reply"].lower())

        # 6b. "Hello"
        r6b = handle(db, user_id=1, transcript="Hello", session_key=session_key)
        print(f"Turn 6b: User: 'Hello' -> AI: '{r6b['reply']}'")
        self.assertEqual(r6b["agent"], "GreetingHandler")
        self.assertIn("नमस्ते", r6b["reply"])

        # 7. "Mujhe ek litre Amul milk chahiye."
        r7 = handle(db, user_id=1, transcript="Mujhe ek litre Amul milk chahiye.", session_key=session_key)
        print(f"Turn 7: User: 'Mujhe ek litre Amul milk chahiye.' -> AI: '{r7['reply']}'")
        self.assertEqual(r7["agent"], "GroceryAgent")
        self.assertIn("Amul", r7["reply"])

        # 8. "Ek aur add kar do."
        r8 = handle(db, user_id=1, transcript="Ek aur add kar do.", session_key=session_key)
        print(f"Turn 8: User: 'Ek aur add kar do.' -> AI: '{r8['reply']}'")
        self.assertEqual(r8["agent"], "GroceryAgent")
        self.assertIn("Amul", r8["reply"])

        print("--- All Section 8 Checks Passed Successfully ---")


if __name__ == "__main__":
    unittest.main()
