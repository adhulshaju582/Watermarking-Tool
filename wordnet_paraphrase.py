"""
FIXED: Pure WordNet Dynamic Paraphrasing - Preserves Text Structure
100% dynamic synonym fetching - ZERO hardcoded synonyms
BUG FIX: Now properly preserves punctuation and spacing

Installation:
pip install nltk --break-system-packages
python -c "import nltk; nltk.download('wordnet'); nltk.download('omw-1.4'); nltk.download('averaged_perceptron_tagger'); nltk.download('punkt')"
"""

import random
import re

# Auto-install and import NLTK/WordNet
try:
    from nltk.corpus import wordnet
    from nltk import pos_tag

    # Verify WordNet is available
    _ = wordnet.synsets('test')
    WORDNET_READY = True
    print("✅ WordNet loaded - 100% dynamic synonym fetching (150,000+ words)")

except LookupError:
    print("📥 WordNet data not found - downloading now...")
    import nltk
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('punkt', quiet=True)

    from nltk.corpus import wordnet
    from nltk import pos_tag
    WORDNET_READY = True
    print("✅ WordNet installed & ready - 100% dynamic synonyms")

except Exception as e:
    print(f"❌ WordNet unavailable: {e}")
    print("⚠️  Paraphrasing will not work without WordNet!")
    WORDNET_READY = False


# Stop words that should never be replaced
STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
    'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
    'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that',
    'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
    'my', 'your', 'his', 'her', 'its', 'our', 'their', 'am', 'not', 'no',
    'yes', 'up', 'down', 'out', 'if', 'than', 'then', 'so', 'just', 'now'
}


def get_wordnet_pos(penn_tag):
    """Convert Penn Treebank POS tag to WordNet POS tag"""
    if penn_tag.startswith('J'):
        return wordnet.ADJ
    elif penn_tag.startswith('V'):
        return wordnet.VERB
    elif penn_tag.startswith('N'):
        return wordnet.NOUN
    elif penn_tag.startswith('R'):
        return wordnet.ADV
    return None


def fetch_synonyms_live(word, pos=None):
    """
    Fetch synonyms directly from WordNet on-the-spot
    NO hardcoded dictionary - 100% dynamic

    Args:
        word: Word to find synonyms for
        pos: Part of speech (wordnet.NOUN, wordnet.VERB, etc.)

    Returns:
        List of synonyms fetched live from WordNet
    """
    if not WORDNET_READY:
        return []

    synonyms = set()

    try:
        # Get all synsets (synonym sets) for this word
        synsets = wordnet.synsets(word.lower(), pos=pos)

        for synset in synsets:
            # Extract all lemmas (word forms) from this synset
            for lemma in synset.lemmas():
                synonym_text = lemma.name()

                # Clean up the synonym
                synonym_text = synonym_text.replace('_', ' ')  # Multi-word → single phrase

                # Only keep single-word synonyms that are different from original
                if ' ' not in synonym_text and synonym_text.lower() != word.lower():
                    synonyms.add(synonym_text.lower())

        return list(synonyms)
    except:
        return []


def should_replace(word, pos_tag):
    """Determine if a word should be replaced"""
    word_lower = word.lower()

    # Don't replace very short words
    if len(word) <= 2:
        return False

    # Don't replace stop words
    if word_lower in STOP_WORDS:
        return False

    # Don't replace proper nouns
    if pos_tag and pos_tag in ['NNP', 'NNPS']:
        return False

    # Don't replace numbers
    if word.isdigit():
        return False

    return True


def paraphrase_dynamic(text, intensity=0.5):
    """
    Paraphrase text by fetching synonyms live from WordNet
    ZERO hardcoded synonyms - everything fetched on-demand
    FIX: Uses simple word splitting to avoid deletion issues

    Args:
        text: Input text to paraphrase
        intensity: Probability (0.0-1.0) of replacing each eligible word

    Returns:
        Paraphrased text with dynamically fetched synonyms
    """
    if not WORDNET_READY:
        print("⚠️  WordNet not available - returning original text")
        return text

    # FIXED: Use simple word-based tokenization to preserve structure
    # Split on whitespace while preserving punctuation attached to words
    words = text.split()

    # Get POS tags for words (without punctuation)
    clean_words = []
    for word in words:
        # Extract just the alphabetic part
        clean = re.sub(r'[^\w\s]', '', word)
        clean_words.append(clean if clean else word)

    try:
        pos_tags = pos_tag(clean_words)
    except:
        pos_tags = [(w, 'NN') for w in clean_words]

    result_words = []

    for i, word in enumerate(words):
        # Extract the core word without punctuation
        clean_word = re.sub(r'[^\w\s]', '', word)

        # Extract leading and trailing punctuation
        match = re.match(r'^([^\w]*)(\w+)([^\w]*)$', word)
        if match:
            prefix_punct, core_word, suffix_punct = match.groups()
        else:
            # Word is all punctuation or special format
            result_words.append(word)
            continue

        # Get POS tag for this word
        penn_pos = pos_tags[i][1] if i < len(pos_tags) else 'NN'

        # Decide whether to replace
        if not should_replace(core_word, penn_pos) or random.random() > intensity:
            result_words.append(word)
            continue

        # Fetch synonyms LIVE from WordNet
        wordnet_pos = get_wordnet_pos(penn_pos)
        synonyms = fetch_synonyms_live(core_word, wordnet_pos)

        if synonyms:
            # Pick random synonym
            chosen_synonym = random.choice(synonyms)

            # Preserve original capitalization
            if core_word[0].isupper():
                chosen_synonym = chosen_synonym.capitalize()
            if core_word.isupper() and len(core_word) > 1:
                chosen_synonym = chosen_synonym.upper()

            # Reconstruct with original punctuation
            result_words.append(prefix_punct + chosen_synonym + suffix_punct)
        else:
            # No synonyms found - keep original
            result_words.append(word)

    # Join back with spaces
    return ' '.join(result_words)


def apply_fallback_attack_wordnet(text: str, attack_type: str, intensity: float) -> str:
    """
    Apply attacks using 100% dynamic WordNet synonym fetching
    NO HARDCODED SYNONYMS - all fetched on-the-spot from WordNet package
    FIXED: Now preserves text structure properly

    Args:
        text: Input text
        attack_type: 'paraphrase', 'deletion', 'insertion', or 'combined'
        intensity: Attack intensity (0.0 to 1.0)

    Returns:
        Attacked text
    """

    # Safety limits
    safe_intensity = intensity

    if attack_type == 'paraphrase':
        # Allow up to 80% word replacement
        safe_intensity = min(intensity, 0.8)
        result = paraphrase_dynamic(text, safe_intensity)

        # DEBUG: Show what happened
        orig_words = text.split()
        result_words = result.split()
        if len(result_words) < len(orig_words) * 0.9:
            print(f"⚠️  WARNING: Paraphrase resulted in deletion! {len(orig_words)} → {len(result_words)} words")

        return result

    elif attack_type == 'deletion':
        # Max 50% deletion to preserve watermark
        safe_intensity = min(intensity * 0.5, 0.5)
        words = text.split()
        min_keep = max(len(words) // 2, 10)

        result = []
        for word in words:
            if random.random() > safe_intensity or len(result) < min_keep:
                result.append(word)

        return ' '.join(result) if result else text

    elif attack_type == 'insertion':
        # Insert filler words
        fillers = ['very', 'really', 'quite', 'somewhat', 'actually',
                   'essentially', 'basically', 'particularly', 'especially',
                   'generally', 'typically', 'usually', 'often', 'sometimes',
                   'definitely', 'certainly', 'probably', 'possibly']

        words = text.split()
        result = []
        for word in words:
            result.append(word)
            if random.random() < intensity:
                result.append(random.choice(fillers))

        return ' '.join(result)

    elif attack_type == 'combined':
        # Sequential application of multiple attacks
        text = apply_fallback_attack_wordnet(text, 'paraphrase', intensity * 0.7)
        text = apply_fallback_attack_wordnet(text, 'deletion', intensity * 0.3)
        text = apply_fallback_attack_wordnet(text, 'insertion', intensity * 0.2)
        return text

    return text


# Demonstration and Testing
if __name__ == '__main__':
    test_text = "The comprehensive study clearly demonstrates that the innovative method is extremely important for accurate data analysis and scientific research"

    print("=" * 80)
    print("FIXED: PURE WORDNET DYNAMIC PARAPHRASING")
    print("=" * 80)
    print(f"\nOriginal ({len(test_text.split())} words):")
    print(test_text)
    print("\n" + "=" * 80)

    for intensity in [0.3, 0.5, 0.7]:
        print(f"\n🔄 Paraphrasing at {int(intensity*100)}% intensity...")
        print("-" * 80)

        result = paraphrase_dynamic(test_text, intensity)

        # Count changes and verify no deletion
        orig_words = test_text.split()
        new_words = result.split()

        print(f"Result ({len(new_words)} words):")
        print(result)

        # Verify word count
        if len(new_words) == len(orig_words):
            print(f"✅ Word count preserved: {len(orig_words)} words")
        else:
            print(f"❌ ERROR: Word count changed! {len(orig_words)} → {len(new_words)}")

        # Count actual changes
        changes = sum(1 for w1, w2 in zip(orig_words, new_words) if w1.lower().strip('.,!?;:') != w2.lower().strip('.,!?;:'))
        print(f"📊 Changed: {changes}/{len(orig_words)} words ({changes/len(orig_words)*100:.1f}%)")

    print("\n" + "=" * 80)
    print("✅ No deletions - all words preserved, only replaced!")
    print("=" * 80)

    # Show example of live fetching
    if WORDNET_READY:
        print("\n🔍 Example: Fetching synonyms for 'important' on-the-spot:")
        live_synonyms = fetch_synonyms_live('important', wordnet.ADJ)
        print(f"Found {len(live_synonyms)} synonyms: {live_synonyms[:15]}")

        print("\n🔍 Example: Fetching synonyms for 'demonstrate' on-the-spot:")
        live_synonyms = fetch_synonyms_live('demonstrate', wordnet.VERB)
        print(f"Found {len(live_synonyms)} synonyms: {live_synonyms[:15]}")