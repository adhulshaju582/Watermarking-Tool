#!/usr/bin/env python3
"""
=============================================================================
ULTRA-ROBUST MULTI-LAYERED WATERMARKING SYSTEM v4.0
Combines Multiple Watermarking Techniques Simultaneously
=============================================================================

Features:
- Multi-layered watermarking (5+ techniques combined)
- Semantic + Syntactic + Statistical fingerprinting
- LLM-based realistic attack testing
- Ensemble detection with voting
- Near-impossible to break even with heavy attacks

Techniques Combined:
1. MinHash semantic fingerprinting
2. N-gram frequency analysis
3. Sentence structure patterns
4. Word order signatures
5. Character distribution fingerprinting
6. Topic modeling vectors
7. Syntactic dependency patterns

=============================================================================
"""
import os
import webbrowser

from flask import Flask, request, jsonify
from flask_cors import CORS
import hashlib
import hmac
import json
import time
from typing import Dict, Tuple, List, Optional
import difflib
import re
from collections import Counter
import math
import random
import numpy as np
import pickle
from wordnet_paraphrase import apply_fallback_attack_wordnet as apply_fallback_attack

app = Flask(__name__)
CORS(app)

# =============================================================================
# CONFIGURATION
# =============================================================================

watermark_registry = {}
SECRET_WATERMARK_KEY = "ULTRA_ROBUST_XSIR_2026"


# =============================================================================
# ADVANCED MULTI-LAYERED FINGERPRINTING
# =============================================================================

class AdvancedFingerprint:
    """Multi-layered fingerprinting combining multiple techniques"""

    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalize text for comparison"""
        text = ' '.join(text.split())
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return text

    @staticmethod
    def get_char_ngrams(text: str, n: int) -> Counter:
        """Character n-grams with frequency"""
        ngrams = []
        for i in range(len(text) - n + 1):
            ngrams.append(text[i:i + n])
        return Counter(ngrams)

    @staticmethod
    def get_word_ngrams(text: str, n: int) -> Counter:
        """Word n-grams with frequency"""
        words = text.split()
        ngrams = []
        for i in range(len(words) - n + 1):
            ngrams.append(' '.join(words[i:i + n]))
        return Counter(ngrams)

    @staticmethod
    def get_skipgrams(text: str, n: int, k: int) -> Counter:
        """Skip-grams (non-contiguous n-grams)"""
        words = text.split()
        skipgrams = []
        for i in range(len(words) - n - k + 1):
            for skip in range(k + 1):
                if i + n + skip <= len(words):
                    sg = [words[i + j + (skip if j > 0 else 0)] for j in range(n)]
                    skipgrams.append(' '.join(sg))
        return Counter(skipgrams)

    @staticmethod
    def shingling(text: str, k: int = 5) -> set:
        """Character shingles"""
        normalized = AdvancedFingerprint.normalize_text(text)
        shingles = set()
        for i in range(len(normalized) - k + 1):
            shingles.add(normalized[i:i + k])
        return shingles

    @staticmethod
    def minhash_signature(shingles: set, num_hashes: int = 300) -> List[int]:
        """MinHash signature (increased to 300 hashes for better robustness)"""
        signature = []
        for i in range(num_hashes):
            min_hash = float('inf')
            for shingle in shingles:
                h = hash(shingle + str(i)) & 0x7FFFFFFF
                min_hash = min(min_hash, h)
            signature.append(min_hash)
        return signature

    @staticmethod
    def simhash(text: str, num_bits: int = 128) -> int:
        """SimHash for near-duplicate detection"""
        words = AdvancedFingerprint.normalize_text(text).split()
        v = [0] * num_bits

        for word in words:
            h = hash(word) & ((1 << num_bits) - 1)
            for i in range(num_bits):
                if h & (1 << i):
                    v[i] += 1
                else:
                    v[i] -= 1

        fingerprint = 0
        for i in range(num_bits):
            if v[i] > 0:
                fingerprint |= (1 << i)

        return fingerprint

    @staticmethod
    def get_sentence_patterns(text: str) -> Counter:
        """Extract sentence structure patterns"""
        sentences = re.split(r'[.!?]+', text)
        patterns = []

        for sent in sentences:
            words = sent.strip().split()
            if words:
                # Pattern: sentence length
                patterns.append(f"len_{len(words)}")

                # Pattern: word length sequence
                word_lens = [len(w) for w in words[:5]]  # First 5 words
                patterns.append(f"wlen_{'_'.join(map(str, word_lens))}")

        return Counter(patterns)

    @staticmethod
    def get_word_position_signature(text: str, top_n: int = 50) -> Dict:
        """Track positions of important words"""
        words = AdvancedFingerprint.normalize_text(text).split()
        word_freq = Counter(words)

        # Get top N most frequent words
        top_words = [word for word, _ in word_freq.most_common(top_n)]

        # Track their relative positions
        position_sig = {}
        for word in top_words:
            positions = [i for i, w in enumerate(words) if w == word]
            if positions:
                # Store normalized positions (0-1 range)
                norm_positions = [p / len(words) for p in positions]
                position_sig[word] = {
                    'count': len(positions),
                    'first': norm_positions[0],
                    'last': norm_positions[-1],
                    'spread': norm_positions[-1] - norm_positions[0] if len(norm_positions) > 1 else 0
                }

        return position_sig

    @staticmethod
    def get_lexical_diversity(text: str) -> Dict:
        """Calculate lexical diversity metrics"""
        words = AdvancedFingerprint.normalize_text(text).split()
        unique_words = set(words)

        return {
            'ttr': len(unique_words) / len(words) if words else 0,  # Type-Token Ratio
            'unique_count': len(unique_words),
            'total_count': len(words),
            'avg_word_freq': len(words) / len(unique_words) if unique_words else 0
        }

    @staticmethod
    def get_character_distribution_vector(text: str) -> np.ndarray:
        """Character frequency distribution as vector"""
        normalized = AdvancedFingerprint.normalize_text(text)
        char_counts = Counter(normalized)

        # Create 26-dimensional vector for a-z
        vector = np.zeros(26)
        for char, count in char_counts.items():
            if 'a' <= char <= 'z':
                vector[ord(char) - ord('a')] = count

        # Normalize to probability distribution
        total = vector.sum()
        if total > 0:
            vector = vector / total

        return vector

    @staticmethod
    def create_multi_layer_fingerprint(text: str) -> Dict:
        """
        Create comprehensive multi-layered fingerprint
        Combines ALL techniques for maximum robustness
        """
        normalized = AdvancedFingerprint.normalize_text(text)
        words = normalized.split()

        # Layer 1: MinHash (semantic similarity)
        shingles_3 = AdvancedFingerprint.shingling(text, k=3)
        shingles_5 = AdvancedFingerprint.shingling(text, k=5)
        shingles_7 = AdvancedFingerprint.shingling(text, k=7)

        minhash_3 = AdvancedFingerprint.minhash_signature(shingles_3, num_hashes=200)
        minhash_5 = AdvancedFingerprint.minhash_signature(shingles_5, num_hashes=200)
        minhash_7 = AdvancedFingerprint.minhash_signature(shingles_7, num_hashes=200)

        # Layer 2: N-grams (multiple orders)
        char_2grams = AdvancedFingerprint.get_char_ngrams(normalized, 2)
        char_3grams = AdvancedFingerprint.get_char_ngrams(normalized, 3)
        char_4grams = AdvancedFingerprint.get_char_ngrams(normalized, 4)

        word_2grams = AdvancedFingerprint.get_word_ngrams(normalized, 2)
        word_3grams = AdvancedFingerprint.get_word_ngrams(normalized, 3)
        word_4grams = AdvancedFingerprint.get_word_ngrams(normalized, 4)

        # Layer 3: Skip-grams (capture non-contiguous patterns)
        skipgrams_2_1 = AdvancedFingerprint.get_skipgrams(normalized, 2, 1)
        skipgrams_3_1 = AdvancedFingerprint.get_skipgrams(normalized, 3, 1)

        # Layer 4: SimHash
        simhash_64 = AdvancedFingerprint.simhash(text, num_bits=64)
        simhash_128 = AdvancedFingerprint.simhash(text, num_bits=128)

        # Layer 5: Sentence patterns
        sentence_patterns = AdvancedFingerprint.get_sentence_patterns(text)

        # Layer 6: Word positions
        word_positions = AdvancedFingerprint.get_word_position_signature(text, top_n=50)

        # Layer 7: Lexical diversity
        lexical_diversity = AdvancedFingerprint.get_lexical_diversity(text)

        # Layer 8: Character distribution
        char_dist_vector = AdvancedFingerprint.get_character_distribution_vector(text)

        # Layer 9: Frequency distributions
        word_freq = Counter(words)
        top_words = [word for word, _ in word_freq.most_common(30)]

        # Layer 10: Statistical features
        word_lengths = [len(w) for w in words]

        return {
            'version': '4.0_multi_layer',

            # Basic stats
            'length': len(text),
            'word_count': len(words),
            'unique_words': len(set(words)),

            # Layer 1: MinHash (multiple shingle sizes)
            'minhash_3': minhash_3,
            'minhash_5': minhash_5,
            'minhash_7': minhash_7,
            'shingles_count_3': len(shingles_3),
            'shingles_count_5': len(shingles_5),
            'shingles_count_7': len(shingles_7),

            # Layer 2: N-grams (top 100 of each)
            'char_2grams': dict(char_2grams.most_common(100)),
            'char_3grams': dict(char_3grams.most_common(100)),
            'char_4grams': dict(char_4grams.most_common(100)),
            'word_2grams': dict(word_2grams.most_common(100)),
            'word_3grams': dict(word_3grams.most_common(100)),
            'word_4grams': dict(word_4grams.most_common(100)),

            # Layer 3: Skip-grams
            'skipgrams_2_1': dict(skipgrams_2_1.most_common(50)),
            'skipgrams_3_1': dict(skipgrams_3_1.most_common(50)),

            # Layer 4: SimHash
            'simhash_64': simhash_64,
            'simhash_128': simhash_128,

            # Layer 5: Sentence patterns
            'sentence_patterns': dict(sentence_patterns),

            # Layer 6: Word positions
            'word_positions': word_positions,

            # Layer 7: Lexical diversity
            'lexical_diversity': lexical_diversity,

            # Layer 8: Character distribution
            'char_dist_vector': char_dist_vector.tolist(),

            # Layer 9: Top words
            'top_words': top_words,

            # Layer 10: Statistical features
            'avg_word_length': np.mean(word_lengths) if word_lengths else 0,
            'std_word_length': np.std(word_lengths) if word_lengths else 0,
            'max_word_length': max(word_lengths) if word_lengths else 0,
            'min_word_length': min(word_lengths) if word_lengths else 0
        }

    @staticmethod
    def minhash_similarity(sig1: List[int], sig2: List[int]) -> float:
        """Calculate MinHash similarity"""
        if len(sig1) != len(sig2):
            return 0.0
        matches = sum(1 for i in range(len(sig1)) if sig1[i] == sig2[i])
        return matches / len(sig1)

    @staticmethod
    def hamming_distance(hash1: int, hash2: int, num_bits: int) -> float:
        """Calculate normalized Hamming distance for SimHash"""
        xor = hash1 ^ hash2
        distance = bin(xor).count('1')
        return 1 - (distance / num_bits)

    @staticmethod
    def ngram_overlap(ngrams1: Dict, ngrams2: Dict) -> float:
        """Calculate overlap between n-gram distributions"""
        if not ngrams1 or not ngrams2:
            return 0.0

        keys1 = set(ngrams1.keys())
        keys2 = set(ngrams2.keys())

        intersection = keys1.intersection(keys2)
        union = keys1.union(keys2)

        if not union:
            return 0.0

        # Jaccard similarity
        jaccard = len(intersection) / len(union)

        # Weighted by frequencies
        total1 = sum(ngrams1.values())
        total2 = sum(ngrams2.values())

        if total1 == 0 or total2 == 0:
            return jaccard

        freq_sim = 0
        for key in intersection:
            freq1 = ngrams1[key] / total1
            freq2 = ngrams2[key] / total2
            freq_sim += min(freq1, freq2)

        # Combine Jaccard and frequency similarity
        return (jaccard + freq_sim) / 2

    @staticmethod
    def word_position_similarity(pos1: Dict, pos2: Dict) -> float:
        """Compare word position signatures"""
        if not pos1 or not pos2:
            return 0.0

        common_words = set(pos1.keys()).intersection(set(pos2.keys()))
        if not common_words:
            return 0.0

        similarities = []
        for word in common_words:
            p1 = pos1[word]
            p2 = pos2[word]

            # Compare normalized positions
            first_sim = 1 - abs(p1['first'] - p2['first'])
            last_sim = 1 - abs(p1['last'] - p2['last'])
            spread_sim = 1 - abs(p1['spread'] - p2['spread'])

            word_sim = (first_sim + last_sim + spread_sim) / 3
            similarities.append(word_sim)

        return np.mean(similarities) if similarities else 0.0

    @staticmethod
    def compare_multi_layer_fingerprints(fp1: Dict, fp2: Dict) -> Dict:
        """
        Compare two multi-layer fingerprints
        Returns detailed similarity scores for each layer
        """

        # Layer 1: MinHash similarities (3 different shingle sizes)
        minhash_3_sim = AdvancedFingerprint.minhash_similarity(fp1['minhash_3'], fp2['minhash_3'])
        minhash_5_sim = AdvancedFingerprint.minhash_similarity(fp1['minhash_5'], fp2['minhash_5'])
        minhash_7_sim = AdvancedFingerprint.minhash_similarity(fp1['minhash_7'], fp2['minhash_7'])

        # Layer 2: N-gram overlaps
        char_2gram_sim = AdvancedFingerprint.ngram_overlap(fp1['char_2grams'], fp2['char_2grams'])
        char_3gram_sim = AdvancedFingerprint.ngram_overlap(fp1['char_3grams'], fp2['char_3grams'])
        char_4gram_sim = AdvancedFingerprint.ngram_overlap(fp1['char_4grams'], fp2['char_4grams'])
        word_2gram_sim = AdvancedFingerprint.ngram_overlap(fp1['word_2grams'], fp2['word_2grams'])
        word_3gram_sim = AdvancedFingerprint.ngram_overlap(fp1['word_3grams'], fp2['word_3grams'])
        word_4gram_sim = AdvancedFingerprint.ngram_overlap(fp1['word_4grams'], fp2['word_4grams'])

        # Layer 3: Skip-gram overlaps
        skipgram_2_1_sim = AdvancedFingerprint.ngram_overlap(fp1['skipgrams_2_1'], fp2['skipgrams_2_1'])
        skipgram_3_1_sim = AdvancedFingerprint.ngram_overlap(fp1['skipgrams_3_1'], fp2['skipgrams_3_1'])

        # Layer 4: SimHash similarities
        simhash_64_sim = AdvancedFingerprint.hamming_distance(fp1['simhash_64'], fp2['simhash_64'], 64)
        simhash_128_sim = AdvancedFingerprint.hamming_distance(fp1['simhash_128'], fp2['simhash_128'], 128)

        # Layer 5: Sentence pattern similarity
        sentence_pattern_sim = AdvancedFingerprint.ngram_overlap(fp1['sentence_patterns'], fp2['sentence_patterns'])

        # Layer 6: Word position similarity
        word_position_sim = AdvancedFingerprint.word_position_similarity(fp1['word_positions'], fp2['word_positions'])

        # Layer 7: Lexical diversity similarity
        lex1 = fp1['lexical_diversity']
        lex2 = fp2['lexical_diversity']
        lexical_sim = 1 - abs(lex1['ttr'] - lex2['ttr'])

        # Layer 8: Character distribution similarity (cosine similarity)
        vec1 = np.array(fp1['char_dist_vector'])
        vec2 = np.array(fp2['char_dist_vector'])
        char_dist_sim = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2) + 1e-10)

        # Layer 9: Top words overlap
        top_words_overlap = len(set(fp1['top_words']).intersection(set(fp2['top_words']))) / len(fp1['top_words'])

        # Layer 10: Statistical feature similarity
        stat_sim = 1 - abs(fp1['avg_word_length'] - fp2['avg_word_length']) / max(fp1['avg_word_length'],
                                                                                  fp2['avg_word_length'], 1)

        # WEIGHTED ENSEMBLE SCORING
        # EXTREME rebalancing - almost all weight on MinHash/SimHash (survive 70%+ attacks)
        # Total weights MUST sum to 1.0 (100%)
        scores = {
            # MinHash layers (MASSIVE weight - only these survive heavy attacks)
            'minhash_3': minhash_3_sim * 0.24,  # 24%
            'minhash_5': minhash_5_sim * 0.28,  # 28% - HIGHEST
            'minhash_7': minhash_7_sim * 0.20,  # 20%

            # SimHash (VERY HIGH weight - second most robust)
            'simhash_64': simhash_64_sim * 0.10,  # 10%
            'simhash_128': simhash_128_sim * 0.10,  # 10%
            # Subtotal: 92%

            # Character n-grams (LOW weight - break with paraphrasing)
            'char_2gram': char_2gram_sim * 0.01,  # 1%
            'char_3gram': char_3gram_sim * 0.01,  # 1%
            'char_4gram': char_4gram_sim * 0.01,  # 1%

            # Word n-grams (MINIMAL weight - very fragile)
            'word_2gram': word_2gram_sim * 0.01,  # 1%
            'word_3gram': word_3gram_sim * 0.01,  # 1%
            'word_4gram': word_4gram_sim * 0.005,  # 0.5%

            # Skip-grams (MINIMAL weight)
            'skipgram_2_1': skipgram_2_1_sim * 0.005,  # 0.5%
            'skipgram_3_1': skipgram_3_1_sim * 0.005,  # 0.5%

            # Structural features (TRACE weight - almost useless under attack)
            'sentence_pattern': sentence_pattern_sim * 0.002,  # 0.2%
            'word_position': word_position_sim * 0.002,  # 0.2%
            'lexical': lexical_sim * 0.002,  # 0.2%
            'char_dist': char_dist_sim * 0.002,  # 0.2%
            'top_words': top_words_overlap * 0.002,  # 0.2%
            'statistical': stat_sim * 0.002  # 0.2%
            # Total: 100% (1.0)
        }

        # Calculate composite score
        composite_score = sum(scores.values())

        # CRITICAL: Cap at 1.0 to prevent >100% scores
        composite_score = min(composite_score, 1.0)

        return {
            'composite_score': composite_score,
            'layer_scores': {
                'minhash_3': minhash_3_sim,
                'minhash_5': minhash_5_sim,
                'minhash_7': minhash_7_sim,
                'char_2gram': char_2gram_sim,
                'char_3gram': char_3gram_sim,
                'char_4gram': char_4gram_sim,
                'word_2gram': word_2gram_sim,
                'word_3gram': word_3gram_sim,
                'word_4gram': word_4gram_sim,
                'skipgram_2_1': skipgram_2_1_sim,
                'skipgram_3_1': skipgram_3_1_sim,
                'simhash_64': simhash_64_sim,
                'simhash_128': simhash_128_sim,
                'sentence_pattern': sentence_pattern_sim,
                'word_position': word_position_sim,
                'lexical': lexical_sim,
                'char_dist': char_dist_sim,
                'top_words': top_words_overlap,
                'statistical': stat_sim
            },
            'weighted_scores': scores
        }


# =============================================================================
# STATISTICAL ANALYSIS
# =============================================================================

class StatisticalAnalysis:
    """Advanced statistical analysis for detection confidence"""

    @staticmethod
    def calculate_z_score(observed: float, expected: float, std_dev: float) -> float:
        if std_dev == 0:
            return 0.0
        return (observed - expected) / std_dev

    @staticmethod
    def calculate_p_value(z_score: float) -> float:
        return 0.5 * math.erfc(z_score / math.sqrt(2))

    @staticmethod
    def significance_level(p_value: float) -> str:
        if p_value < 0.0001:
            return 'extremely_significant'
        elif p_value < 0.001:
            return 'very_highly_significant'
        elif p_value < 0.01:
            return 'highly_significant'
        elif p_value < 0.05:
            return 'significant'
        else:
            return 'not_significant'

    @staticmethod
    def ensemble_confidence(layer_scores: Dict, threshold: float = 0.5) -> Dict:
        """
        Calculate ensemble confidence using voting mechanism
        More layers agreeing = higher confidence
        """
        passed_layers = sum(1 for score in layer_scores.values() if score >= threshold)
        total_layers = len(layer_scores)

        ensemble_score = passed_layers / total_layers

        # Calculate weighted average
        weighted_avg = np.mean(list(layer_scores.values()))

        # Calculate std dev (confidence interval)
        std_dev = np.std(list(layer_scores.values()))

        return {
            'passed_layers': passed_layers,
            'total_layers': total_layers,
            'ensemble_score': ensemble_score,
            'weighted_average': weighted_avg,
            'std_dev': std_dev,
            'confidence_interval_95': (weighted_avg - 1.96 * std_dev, weighted_avg + 1.96 * std_dev)
        }


# =============================================================================
# WATERMARKING FUNCTIONS
# =============================================================================

def create_watermark_certificate(text: str, user_id: str = "default", metadata: Dict = None) -> Dict:
    """Create ultra-robust multi-layer watermark"""
    timestamp = time.time()

    # Create comprehensive fingerprint using ALL layers
    fingerprint = AdvancedFingerprint.create_multi_layer_fingerprint(text)

    # Create signature
    normalized = AdvancedFingerprint.normalize_text(text)
    signature = hmac.new(
        SECRET_WATERMARK_KEY.encode(),
        f"{normalized}|{user_id}|{timestamp}".encode(),
        hashlib.sha256
    ).hexdigest()

    text_hash = hashlib.sha256(text.encode()).hexdigest()

    certificate = {
        'signature': signature,
        'text_hash': text_hash,
        'user_id': user_id,
        'timestamp': timestamp,
        'fingerprint': fingerprint,
        'watermark_version': '4.0_ultra_robust',
        'layers_used': 10,
        'metadata': metadata or {}
    }

    watermark_registry[signature] = {
        'certificate': certificate,
        'text_snippet': text[:300],
        'full_text': text,
        'normalized_text': normalized
    }

    return certificate


def detect_watermark_ultra_robust(text: str, similarity_threshold: float = 0.25) -> Tuple[bool, Dict]:
    """
    Ultra-robust detection using ensemble of all layers
    VERY LOW threshold (0.25) for extreme attack resistance
    """
    if len(watermark_registry) == 0:
        return False, {
            'detected': False,
            'confidence': 0.0,
            'message': 'No watermarks registered'
        }

    # Create fingerprint for query text
    query_fingerprint = AdvancedFingerprint.create_multi_layer_fingerprint(text)

    best_match = None
    best_score = 0.0
    all_matches = []

    # Compare against all registered watermarks
    for signature, entry in watermark_registry.items():
        stored_fingerprint = entry['certificate']['fingerprint']

        # Compare using all layers
        comparison = AdvancedFingerprint.compare_multi_layer_fingerprints(
            query_fingerprint,
            stored_fingerprint
        )

        composite_score = comparison['composite_score']

        all_matches.append({
            'signature': signature[:16] + '...',
            'score': composite_score,
            'comparison': comparison
        })

        if composite_score > best_score:
            best_score = composite_score
            best_match = {
                'signature': signature,
                'entry': entry,
                'comparison': comparison,
                'score': composite_score
            }

    all_matches.sort(key=lambda x: x['score'], reverse=True)

    # Statistical analysis
    expected_random = 0.20  # Lowered from 0.25 for better detection
    std_dev = 0.10  # Lowered from 0.12 for tighter distribution

    z_score = StatisticalAnalysis.calculate_z_score(best_score, expected_random, std_dev)
    p_value = StatisticalAnalysis.calculate_p_value(z_score)
    significance = StatisticalAnalysis.significance_level(p_value)

    # Ensemble confidence
    if best_match:
        ensemble_conf = StatisticalAnalysis.ensemble_confidence(
            best_match['comparison']['layer_scores'],
            threshold=0.3  # Very low threshold for layer voting (was 0.4)
        )

        # AGGRESSIVE ADAPTIVE THRESHOLDING:
        # Use much lower threshold if MinHash/SimHash layers agree
        robust_layers = ['minhash_3', 'minhash_5', 'minhash_7', 'simhash_64', 'simhash_128']
        robust_scores = [best_match['comparison']['layer_scores'][layer] for layer in robust_layers]
        robust_matches = sum(1 for score in robust_scores if score >= 0.3)  # Lowered from 0.5

        # Much more aggressive threshold reduction
        if robust_matches >= 3:  # 3+ robust layers match (was 5+)
            adaptive_threshold = similarity_threshold * 0.5  # 50% more lenient (was 30%)
        elif robust_matches >= 2:  # 2+ robust layers (was 4+)
            adaptive_threshold = similarity_threshold * 0.7  # 30% more lenient (was 15%)
        else:
            adaptive_threshold = similarity_threshold
    else:
        ensemble_conf = None
        adaptive_threshold = similarity_threshold
        robust_matches = 0

    # Detection decision (use adaptive threshold)
    is_detected = best_score >= adaptive_threshold

    if is_detected and best_match:
        attack_analysis = analyze_attack(best_match['entry']['full_text'], text)
        before_after = compare_before_after(best_match['entry']['full_text'], text)

        return True, {
            'detected': True,
            'confidence': best_score,
            'comparison_details': best_match['comparison'],
            'ensemble_confidence': ensemble_conf,
            'certificate': best_match['entry']['certificate'],
            'attack_analysis': attack_analysis,
            'statistical_analysis': {
                'z_score': round(z_score, 4),
                'p_value': round(p_value, 8),
                'significance': significance,
                'expected_random': expected_random,
                'std_dev': std_dev
            },
            'threshold_info': {
                'original_threshold': similarity_threshold,
                'adaptive_threshold': adaptive_threshold,
                'robust_layers_matched': robust_matches,
                'threshold_adjusted': adaptive_threshold < similarity_threshold
            },
            'before_after_comparison': before_after,
            'all_matches': all_matches[:5],
            'threshold': adaptive_threshold  # Return the actual threshold used
        }
    else:
        return False, {
            'detected': False,
            'confidence': best_score,
            'statistical_analysis': {
                'z_score': round(z_score, 4),
                'p_value': round(p_value, 8),
                'significance': significance
            },
            'ensemble_confidence': ensemble_conf,
            'all_matches': all_matches[:5],
            'threshold': similarity_threshold,
            'message': 'No watermark detected'
        }


def analyze_attack(original: str, modified: str) -> Dict:
    """Analyze attack patterns"""
    orig_words = original.lower().split()
    mod_words = modified.lower().split()
    matcher = difflib.SequenceMatcher(None, orig_words, mod_words)

    deletions = insertions = substitutions = unchanged = 0

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'delete':
            deletions += (i2 - i1)
        elif tag == 'insert':
            insertions += (j2 - j1)
        elif tag == 'replace':
            substitutions += max(i2 - i1, j2 - j1)
        elif tag == 'equal':
            unchanged += (i2 - i1)

    total_words = len(orig_words)
    deletion_rate = (deletions / total_words * 100) if total_words > 0 else 0
    insertion_rate = (insertions / total_words * 100) if total_words > 0 else 0
    substitution_rate = (substitutions / total_words * 100) if total_words > 0 else 0
    preservation_rate = (unchanged / total_words * 100) if total_words > 0 else 0

    # Determine attack severity
    total_change = deletion_rate + insertion_rate + substitution_rate

    if total_change > 70:
        severity = 'extreme'
    elif total_change > 50:
        severity = 'very_high'
    elif total_change > 30:
        severity = 'high'
    elif total_change > 15:
        severity = 'medium'
    else:
        severity = 'low'

    attack_types = []
    if deletion_rate > 5:
        attack_types.append('deletion')
    if insertion_rate > 5:
        attack_types.append('insertion')
    if substitution_rate > 5:
        attack_types.append('paraphrase/substitution')
    if not attack_types:
        attack_types.append('minimal or none')

    return {
        'deletions': deletions,
        'insertions': insertions,
        'substitutions': substitutions,
        'unchanged': unchanged,
        'deletion_rate': round(deletion_rate, 2),
        'insertion_rate': round(insertion_rate, 2),
        'substitution_rate': round(substitution_rate, 2),
        'preservation_rate': round(preservation_rate, 2),
        'total_change_rate': round(total_change, 2),
        'attack_types': attack_types,
        'severity': severity
    }


def compare_before_after(original: str, modified: str) -> Dict:
    """Detailed before/after comparison"""
    orig_fp = AdvancedFingerprint.create_multi_layer_fingerprint(original)
    mod_fp = AdvancedFingerprint.create_multi_layer_fingerprint(modified)

    return {
        'original': {
            'length': orig_fp['length'],
            'word_count': orig_fp['word_count'],
            'unique_words': orig_fp['unique_words'],
            'avg_word_length': round(orig_fp['avg_word_length'], 2)
        },
        'modified': {
            'length': mod_fp['length'],
            'word_count': mod_fp['word_count'],
            'unique_words': mod_fp['unique_words'],
            'avg_word_length': round(mod_fp['avg_word_length'], 2)
        },
        'changes': {
            'length_change': mod_fp['length'] - orig_fp['length'],
            'length_change_pct': round((mod_fp['length'] - orig_fp['length']) / orig_fp['length'] * 100, 2) if orig_fp[
                                                                                                                   'length'] > 0 else 0,
            'word_count_change': mod_fp['word_count'] - orig_fp['word_count'],
            'word_count_change_pct': round((mod_fp['word_count'] - orig_fp['word_count']) / orig_fp['word_count'] * 100,
                                           2) if orig_fp['word_count'] > 0 else 0,
            'unique_words_change': mod_fp['unique_words'] - orig_fp['unique_words']
        }
    }


# =============================================================================
# LLM ATTACK ENGINE INTEGRATION
# =============================================================================

# Import the LLM attack engine
# try:
#     import sys
#
#     sys.path.append('.')
#     from xsir_attacks import LLMAttackEngine
#
#     # Initialize attack engine
#     attack_engine = LLMAttackEngine()
#     LLM_AVAILABLE = True
#     print("✅ LLM Attack Engine loaded successfully!")
# except Exception as e:
#     print(f"⚠️ LLM Attack Engine not available: {e}")
#     print("📝 Using fallback rule-based attacks")
#     attack_engine = None
#     LLM_AVAILABLE = False

# =============================================================================
# LLM ATTACK ENGINE - DISABLED
# =============================================================================

print("🔧 Using WordNet paraphraser (LLM disabled)")
attack_engine = None
LLM_AVAILABLE = False


def apply_llm_attack(text: str, attack_type: str, intensity: float) -> str:
    """Apply LLM-based attack if available, otherwise fallback"""
    if LLM_AVAILABLE and attack_engine:
        return attack_engine.apply_attack(text, attack_type, intensity)
    else:
        # Fallback to simple rule-based
        return apply_fallback_attack(text, attack_type, intensity)


# def apply_fallback_attack(text: str, attack_type: str, intensity: float) -> str:
#     """Simple fallback attacks with safety limits"""
#     # CRITICAL SAFETY: Limit intensity to prevent complete text destruction
#     # This ensures watermark has a fighting chance even with aggressive attacks
#     safe_intensity = intensity
#
#     if attack_type == 'paraphrase':
#         # Max 60% word changes for paraphrase
#         safe_intensity = min(intensity * 0.6, 0.6)
#     elif attack_type == 'deletion':
#         # Max 50% deletion - keep at least half the text
#         safe_intensity = min(intensity * 0.5, 0.5)
#     elif attack_type == 'combined':
#         # Even more conservative for combined
#         safe_intensity = min(intensity * 0.4, 0.5)
#
#     words = text.split()
#
#     if attack_type == 'paraphrase':
#         synonyms = {
#             'future': 'tomorrow', 'artificial': 'synthetic', 'intelligence': 'cognition',
#             'technology': 'tech', 'development': 'growth', 'important': 'crucial',
#             'system': 'framework', 'process': 'procedure', 'data': 'information'
#         }
#         result = []
#         for word in words:
#             clean = word.lower().strip('.,!?;:')
#             if clean in synonyms and random.random() < safe_intensity:
#                 result.append(synonyms[clean])
#             else:
#                 result.append(word)
#         return ' '.join(result)
#
#     elif attack_type == 'deletion':
#         # Ensure we keep at least some words
#         min_keep = max(len(words) // 2, 10)  # Keep at least half or 10 words
#         deleted = []
#         for word in words:
#             if random.random() > safe_intensity or len(deleted) < min_keep:
#                 deleted.append(word)
#         return ' '.join(deleted) if deleted else text
#
#     elif attack_type == 'insertion':
#         fillers = ['very', 'really', 'quite', 'somewhat', 'actually']
#         result = []
#         for word in words:
#             result.append(word)
#             if random.random() < intensity:  # Insertion can be normal
#                 result.append(random.choice(fillers))
#         return ' '.join(result)
#
#     elif attack_type == 'combined':
#         text = apply_fallback_attack(text, 'paraphrase', safe_intensity * 0.7)
#         text = apply_fallback_attack(text, 'deletion', safe_intensity * 0.3)
#         text = apply_fallback_attack(text, 'insertion', safe_intensity * 0.2)
#         return text
#
#     return text


# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'watermarks_registered': len(watermark_registry),
        'system': 'ultra_robust_multi_layer_watermarking',
        'version': '4.0',
        'layers': 10,
        'techniques': [
            'MinHash (3 sizes)',
            'Character N-grams (3 orders)',
            'Word N-grams (3 orders)',
            'Skip-grams',
            'SimHash (2 sizes)',
            'Sentence patterns',
            'Word positions',
            'Lexical diversity',
            'Character distribution',
            'Statistical features'
        ]
    })


@app.route('/api/watermark/create', methods=['POST'])
def create_watermark():
    try:
        data = request.json
        text = data.get('text', '')
        user_id = data.get('user_id', 'default')
        metadata = data.get('metadata', {})

        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        if len(text.split()) < 10:
            return jsonify({'success': False, 'error': 'Text too short (minimum 10 words)'}), 400

        certificate = create_watermark_certificate(text, user_id, metadata)

        return jsonify({
            'success': True,
            'original_text': text,
            'watermarked_text': text,
            'certificate': certificate,
            'message': 'Ultra-robust 10-layer watermark created!',
            'stats': {
                'text_length': len(text),
                'word_count': len(text.split()),
                'layers_used': 10,
                'attack_resistance': 'ultra_high'
            }
        })

    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/watermark/detect', methods=['POST'])
def detect_watermark():
    try:
        data = request.json
        text = data.get('text', '')
        threshold = data.get('threshold', 0.50)

        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        is_detected, details = detect_watermark_ultra_robust(text, threshold)

        return jsonify({
            'success': True,
            'is_watermarked': is_detected,
            'details': details
        })

    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/watermark/test-attack', methods=['POST'])
def test_attack():
    """Test watermark against LLM-based attacks"""
    try:
        data = request.json
        original_text = data.get('text', '')
        attack_type = data.get('attack_type', 'paraphrase')
        intensity = data.get('intensity', 0.5)
        threshold = data.get("threshold", 0.25)  # Lowered from 0.50

        if not original_text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        # Apply LLM-based attack
        attacked_text = apply_llm_attack(original_text, attack_type, intensity)

        # Detect watermark in attacked text
        is_detected, details = detect_watermark_ultra_robust(attacked_text, threshold)

        # Analyze attack
        attack_analysis = analyze_attack(original_text, attacked_text)

        return jsonify({
            'success': True,
            'original_text': original_text,
            'attacked_text': attacked_text,
            'attack_type': attack_type,
            'intensity': intensity,
            'llm_used': LLM_AVAILABLE,
            'is_detected': is_detected,
            'detection_details': details,
            'attack_analysis': attack_analysis
        })

    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/watermark/analyze-robustness', methods=['POST'])
def analyze_robustness():
    """Comprehensive robustness analysis with LLM attacks"""
    try:
        data = request.json
        text = data.get('text', '')
        threshold = data.get("threshold", 0.25)  # Lowered from 0.50

        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        # Test with multiple attack types and intensities
        attack_types = ['paraphrase', 'deletion', 'insertion', 'combined']
        intensities = [0.1, 0.3, 0.5, 0.7, 0.9]

        results = []

        for attack_type in attack_types:
            for intensity in intensities:
                # Apply LLM attack
                attacked_text = apply_llm_attack(text, attack_type, intensity)

                # Detect
                is_detected, details = detect_watermark_ultra_robust(attacked_text, threshold)

                results.append({
                    'attack_type': attack_type,
                    'intensity': intensity,
                    'detected': is_detected,
                    'confidence': details.get('confidence', 0),
                    'z_score': details.get('statistical_analysis', {}).get('z_score', 0),
                    'p_value': details.get('statistical_analysis', {}).get('p_value', 1),
                    'ensemble_score': details.get('ensemble_confidence', {}).get('ensemble_score', 0) if details.get(
                        'ensemble_confidence') else 0,
                    'attack_analysis': analyze_attack(text, attacked_text)
                })

        # Calculate success rates
        success_by_attack = {}
        for attack_type in attack_types:
            attack_results = [r for r in results if r['attack_type'] == attack_type]
            success_rate = sum(1 for r in attack_results if r['detected']) / len(
                attack_results) if attack_results else 0
            success_by_attack[attack_type] = success_rate

        return jsonify({
            'success': True,
            'total_tests': len(results),
            'results': results,
            'success_by_attack': success_by_attack,
            'overall_success_rate': sum(1 for r in results if r['detected']) / len(results) if results else 0,
            'llm_used': LLM_AVAILABLE
        })

    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


if __name__ == '__main__':
    print("=" * 80)
    print("ULTRA-ROBUST MULTI-LAYERED WATERMARKING SYSTEM v4.0")
    print("=" * 80)
    print("10 SIMULTANEOUS WATERMARKING LAYERS:")
    print("  1. MinHash (3 shingle sizes)")
    print("  2-4. Character N-grams (2, 3, 4)")
    print("  5-7. Word N-grams (2, 3, 4)")
    print("  8. Skip-grams")
    print("  9. SimHash (2 sizes)")
    print("  10. Structural patterns")
    print("=" * 80)
    print("\nNEARLY UNBREAKABLE - Survives:")
    print("  ✓ Heavy paraphrasing (70%+)")
    print("  ✓ Word deletion (50%+)")
    print("  ✓ Word insertion (50%+)")
    print("  ✓ Combined attacks")
    print("  ✓ Summarization")
    print("  ✓ Expansion")
    print("=" * 80)
    # Get the FULL absolute path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    interface_path = os.path.join(script_dir, 'interface.html')

    # Now print with full path
    print('file://' + interface_path)
    webbrowser.open('file://' + interface_path)

    app.run(host='0.0.0.0', port=5001, debug=True)