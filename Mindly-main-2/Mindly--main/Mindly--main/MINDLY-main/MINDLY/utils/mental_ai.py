from textblob import TextBlob


PHQ9_QUESTIONS = [
    "Little interest or pleasure in doing things",
    "Feeling down, depressed, or hopeless",
    "Trouble falling or staying asleep, or sleeping too much",
    "Feeling tired or having little energy",
    "Poor appetite or overeating",
    "Feeling bad about yourself or that you have let yourself or your family down",
    "Trouble concentrating on things",
    "Moving or speaking slowly, or being restless",
    "Thoughts that you would be better off dead or hurting yourself",
]


GAD7_QUESTIONS = [
    "Feeling nervous, anxious, or on edge",
    "Not being able to stop or control worrying",
    "Worrying too much about different things",
    "Trouble relaxing",
    "Being so restless that it is hard to sit still",
    "Becoming easily annoyed or irritable",
    "Feeling afraid as if something awful might happen",
]


def analyze_sentiment(text):
    score = TextBlob(text).sentiment.polarity
    return score, classify_sentiment(score)


def classify_sentiment(score):
    if score > 0.15:
        return "Positive"
    if score < -0.15:
        return "Negative"
    return "Neutral"


def infer_emotion(text, score):
    lowered = text.lower()
    if any(word in lowered for word in ["anxious", "panic", "worried", "stress"]):
        return "Anxious"
    if any(word in lowered for word in ["sad", "cry", "empty", "low", "alone"]):
        return "Sad"
    if any(word in lowered for word in ["angry", "frustrated", "annoyed"]):
        return "Angry"
    if any(word in lowered for word in ["happy", "grateful", "joy", "excited", "calm"]):
        return "Happy"
    if score < -0.2:
        return "Sad"
    if score > 0.2:
        return "Happy"
    return "Neutral"


def score_assessment(phq9_answers, gad7_answers):
    phq9_score = sum(int(value) for value in phq9_answers)
    gad7_score = sum(int(value) for value in gad7_answers)
    total_score = phq9_score + gad7_score

    depression_risk = "Minimal"
    if phq9_score >= 20:
        depression_risk = "Severe"
    elif phq9_score >= 15:
        depression_risk = "Moderately Severe"
    elif phq9_score >= 10:
        depression_risk = "Moderate"
    elif phq9_score >= 5:
        depression_risk = "Mild"

    anxiety_risk = "Minimal"
    if gad7_score >= 15:
        anxiety_risk = "Severe"
    elif gad7_score >= 10:
        anxiety_risk = "Moderate"
    elif gad7_score >= 5:
        anxiety_risk = "Mild"

    overall_risk = "Low"
    if phq9_score >= 15 or gad7_score >= 15:
        overall_risk = "High"
    elif phq9_score >= 10 or gad7_score >= 10:
        overall_risk = "Moderate"

    note = "Maintain your routine and keep monitoring your mood."
    if overall_risk == "Moderate":
        note = "Try low-pressure routines, journaling, and grounding exercises this week."
    if overall_risk == "High":
        note = "Please consider professional mental health support and stronger day-to-day support."

    return {
        "phq9_score": phq9_score,
        "gad7_score": gad7_score,
        "total_score": total_score,
        "depression_risk": depression_risk,
        "anxiety_risk": anxiety_risk,
        "overall_risk": overall_risk,
        "note": note,
    }

def mood_prediction(journals, habit_summary, assessments, sentiment_percentages):
    score = 55
    if journals:
        recent_sentiments = [journal["sentiment"] or 0 for journal in journals[-5:]]
        score += sum(recent_sentiments) * 10 / max(len(recent_sentiments), 1)
    if assessments:
        latest = assessments[-1]
        score -= latest["score"] * 0.8
    score += habit_summary["completion_rate"] * 0.2
    score -= sentiment_percentages["negative"] * 0.25
    score = max(0, min(100, round(score)))

    risk = "Low"
    if score < 40:
        risk = "High"
    elif score < 65:
        risk = "Moderate"

    insight = "Your current routines suggest a stable mood trend."
    if risk == "Moderate":
        insight = "Tomorrow may feel emotionally mixed. Keeping structure around sleep and habits will help."
    if risk == "High":
        insight = "There are signals of a possible mood dip. Prioritize lighter goals, support, and calming routines."
    return {"score": score, "risk": risk, "insight": insight}


def recommendation_bundle(risk_level, last_sentiment, habit_summary, predicted_mood):
    suggestions = []
    if risk_level == "High":
        suggestions.append({
            "type": "Support",
            "title": "Professional help is worth considering",
            "desc": "Your recent indicators are elevated. A counselor, therapist, or helpline can add real support."
        })
        suggestions.append({
            "type": "Grounding",
            "title": "Try a 4-7-8 breathing cycle",
            "desc": "Use four rounds whenever your mind feels flooded or restless."
        })
    elif risk_level == "Moderate":
        suggestions.append({
            "type": "Routine",
            "title": "Use journaling prompts tonight",
            "desc": "Write what is stressing you, what you can control, and one small step for tomorrow."
        })
        suggestions.append({
            "type": "Recovery",
            "title": "Protect your sleep window",
            "desc": "A predictable sleep routine can reduce next-day anxiety and irritability."
        })
    else:
        suggestions.append({
            "type": "Maintenance",
            "title": "Keep your current routine going",
            "desc": "Your indicators look stable. Consistency is currently your best strategy."
        })

    if last_sentiment == "Negative":
        suggestions.append({
            "type": "Emotion",
            "title": "Take a self-compassion pause",
            "desc": "Name what you are feeling and answer yourself as you would answer a close friend."
        })

    if habit_summary["completion_rate"] < 50:
        suggestions.append({
            "type": "Motivation",
            "title": "Shrink the goal for one week",
            "desc": "Reduce habit difficulty temporarily so momentum comes back before intensity does."
        })

    if predicted_mood["risk"] == "High":
        suggestions.append({
            "type": "Planning",
            "title": "Lower tomorrow's pressure",
            "desc": "Plan one essential task, one health habit, and one safe person to contact."
        })

    return suggestions
