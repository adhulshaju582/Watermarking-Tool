"""
Semantic Synonym Replacement using spaCy Word Vectors (Offline)
Uses word embeddings to find semantically similar words

Installation:
pip install spacy --break-system-packages
python -m spacy download en_core_web_md  # 40MB model with word vectors

OR for better quality:
python -m spacy download en_core_web_lg  # 560MB model
"""

import random
import spacy
from typing import List, Tuple

class SpacyParaphraser:
    """Semantic paraphrasing using spaCy word vectors"""
    
    def __init__(self, model='en_core_web_md'):
        """
        Initialize spaCy model
        
        Args:
            model: 'en_core_web_sm' (no vectors, fast)
                   'en_core_web_md' (vectors, 40MB)
                   'en_core_web_lg' (vectors, 560MB, best)
        """
        try:
            self.nlp = spacy.load(model)
            self.has_vectors = self.nlp.vocab.vectors.shape[0] > 0
            print(f"✅ spaCy model '{model}' loaded!")
            if not self.has_vectors:
                print("⚠️ Model has no word vectors, similarity will be limited")
        except OSError:
            print(f"❌ Model '{model}' not found. Downloading...")
            import subprocess
            subprocess.run(['python', '-m', 'spacy', 'download', model])
            self.nlp = spacy.load(model)
            self.has_vectors = self.nlp.vocab.vectors.shape[0] > 0
    
    def get_similar_words(self, word: str, top_n: int = 10, threshold: float = 0.6) -> List[Tuple[str, float]]:
        """
        Get semantically similar words using word vectors
        
        Args:
            word: Input word
            top_n: Number of similar words to return
            threshold: Minimum similarity score (0-1)
        
        Returns:
            List of (word, similarity_score) tuples
        """
        if not self.has_vectors:
            return []
        
        # Get word vector
        token = self.nlp(word)[0]
        
        if not token.has_vector:
            return []
        
        # Find similar words in vocabulary
        similar = []
        
        # Query most similar words
        queries = [w for w in self.nlp.vocab if w.has_vector and w.is_lower and not w.is_stop]
        
        # Sort by similarity
        queries_by_similarity = sorted(
            queries,
            key=lambda w: token.similarity(self.nlp(w.text)[0]),
            reverse=True
        )
        
        # Filter and collect
        for lex in queries_by_similarity[:top_n * 3]:  # Get more than needed for filtering
            similarity = token.similarity(self.nlp(lex.text)[0])
            if similarity >= threshold and lex.text != word.lower():
                similar.append((lex.text, similarity))
                if len(similar) >= top_n:
                    break
        
        return similar
    
    def should_replace(self, token):
        """Decide if a token should be replaced"""
        # Skip punctuation, stop words, proper nouns, very short words
        if token.is_punct or token.is_stop or token.pos_ == 'PROPN':
            return False
        if len(token.text) <= 2:
            return False
        if not token.has_vector:
            return False
        return True
    
    def paraphrase(self, text: str, intensity: float = 0.5, similarity_threshold: float = 0.7):
        """
        Paraphrase text using semantic similarity
        
        Args:
            text: Input text
            intensity: Probability of replacing each word (0.0 to 1.0)
            similarity_threshold: Minimum similarity for replacement (higher = more conservative)
        
        Returns:
            Paraphrased text
        """
        if not self.has_vectors:
            return text
        
        doc = self.nlp(text)
        result = []
        
        for token in doc:
            # Keep punctuation and spaces
            if token.is_space or not self.should_replace(token):
                result.append(token.text_with_ws)
                continue
            
            # Decide whether to replace
            if random.random() > intensity:
                result.append(token.text_with_ws)
                continue
            
            # Get similar words
            similar_words = self.get_similar_words(
                token.text.lower(), 
                top_n=5, 
                threshold=similarity_threshold
            )
            
            if similar_words:
                # Choose random similar word
                synonym, _ = random.choice(similar_words)
                
                # Preserve capitalization
                if token.text[0].isupper():
                    synonym = synonym.capitalize()
                if token.text.isupper():
                    synonym = synonym.upper()
                
                result.append(synonym + token.whitespace_)
            else:
                result.append(token.text_with_ws)
        
        return ''.join(result)


def apply_fallback_attack_spacy(text: str, attack_type: str, intensity: float) -> str:
    """Enhanced fallback using spaCy semantic similarity"""
    
    # Initialize spaCy paraphraser (singleton)
    if not hasattr(apply_fallback_attack_spacy, 'paraphraser'):
        try:
            apply_fallback_attack_spacy.paraphraser = SpacyParaphraser('en_core_web_md')
        except:
            print("⚠️ Falling back to small model")
            apply_fallback_attack_spacy.paraphraser = SpacyParaphraser('en_core_web_sm')
    
    paraphraser = apply_fallback_attack_spacy.paraphraser
    
    # Safety limits
    safe_intensity = intensity
    
    if attack_type == 'paraphrase':
        safe_intensity = min(intensity, 0.8)
        return paraphraser.paraphrase(text, safe_intensity, similarity_threshold=0.65)
    
    elif attack_type == 'deletion':
        safe_intensity = min(intensity * 0.5, 0.5)
        words = text.split()
        min_keep = max(len(words) // 2, 10)
        result = []
        for word in words:
            if random.random() > safe_intensity or len(result) < min_keep:
                result.append(word)
        return ' '.join(result) if result else text
    
    elif attack_type == 'insertion':
        fillers = ['very', 'really', 'quite', 'somewhat', 'actually']
        words = text.split()
        result = []
        for word in words:
            result.append(word)
            if random.random() < intensity:
                result.append(random.choice(fillers))
        return ' '.join(result)
    
    elif attack_type == 'combined':
        text = apply_fallback_attack_spacy(text, 'paraphrase', intensity * 0.7)
        text = apply_fallback_attack_spacy(text, 'deletion', intensity * 0.3)
        text = apply_fallback_attack_spacy(text, 'insertion', intensity * 0.2)
        return text
    
    return text


# Example usage
if __name__ == '__main__':
    paraphraser = SpacyParaphraser()
    
    test_text = "The study shows that the new method is very important for data analysis"
    
    print("Original:")
    print(test_text)
    print("\nParaphrased (30%):")
    print(paraphraser.paraphrase(test_text, 0.3))
    print("\nParaphrased (50%):")
    print(paraphraser.paraphrase(test_text, 0.5))
    print("\nParaphrased (70%):")
    print(paraphraser.paraphrase(test_text, 0.7))
    
    # Show similar words for a sample
    print("\n\nSimilar words to 'study':")
    similar = paraphraser.get_similar_words('study', top_n=10)
    for word, score in similar:
        print(f"  {word}: {score:.3f}")
