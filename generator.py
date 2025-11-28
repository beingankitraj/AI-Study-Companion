import spacy
import random
import re

# Load English tokenizer, tagger, parser and NER
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Fallback if model not found, though we should install it
    print("Spacy model not found. Please run: python -m spacy download en_core_web_sm")
    nlp = None

class ContentGenerator:
    def __init__(self):
        if nlp is None:
            raise RuntimeError("Spacy model 'en_core_web_sm' is not installed.")
        
    def generate_flashcards(self, text):
        """
        Generates flashcards (Term -> Definition/Context) from text.
        For simplicity, we'll extract sentences with key terms.
        """
        doc = nlp(text)
        flashcards = []
        
        # Extract sentences that contain named entities or significant nouns
        for sent in doc.sents:
            # simple heuristic: if sentence has a subject and an object, it might be good
            # Or just pick sentences with definitions (is, are)
            if len(sent) < 5 or len(sent) > 30:
                continue
                
            # Find potential keywords (Entities or Noun Chunks)
            keywords = [ent.text for ent in sent.ents]
            if not keywords:
                keywords = [chunk.text for chunk in sent.noun_chunks if len(chunk.text.split()) <= 3]
            
            if keywords:
                # Pick a random keyword to be the "Term"
                term = random.choice(keywords)
                # The rest of the sentence is the "Context" or "Definition"
                # We can mask the term in the sentence for a "Fill in the blank" style flashcard
                # OR just use the term and the sentence.
                
                # Let's do Term -> Sentence with Term
                flashcards.append({
                    "type": "flashcard",
                    "front": term,
                    "back": sent.text
                })
        
        # Deduplicate based on 'front'
        unique_flashcards = {f['front']: f for f in flashcards}.values()
        return list(unique_flashcards)

    def generate_quiz(self, text, num_questions=5):
        """
        Generates multiple choice or fill-in-the-blank questions.
        """
        doc = nlp(text)
        questions = []
        
        sentences = [sent for sent in doc.sents if len(sent) > 10]
        random.shuffle(sentences)
        
        for sent in sentences[:num_questions]:
            # Identify a keyword to blank out
            nouns = [token.text for token in sent if token.pos_ in ["NOUN", "PROPN"]]
            if not nouns:
                continue
                
            target_word = random.choice(nouns)
            question_text = sent.text.replace(target_word, "______")
            
            # Generate distractors (naive approach: random nouns from other sentences)
            # In a real app, we'd use word vectors to find similar words
            all_nouns = [token.text for token in doc if token.pos_ in ["NOUN", "PROPN"] and token.text != target_word]
            distractors = random.sample(all_nouns, min(3, len(all_nouns))) if len(all_nouns) >= 3 else ["Option A", "Option B", "Option C"]
            
            options = distractors + [target_word]
            random.shuffle(options)
            
            questions.append({
                "question": question_text,
                "options": options,
                "answer": target_word,
                "type": "quiz"
            })
            
        return questions
