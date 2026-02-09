#!/usr/bin/env python3
"""
=============================================================================
LLM-BASED ATTACK ENGINE
GPU-based models for text attacks (no API keys required)
=============================================================================
"""

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    AutoModelForSeq2SeqLM,
    pipeline
)
import random
import warnings

warnings.filterwarnings('ignore')


class LLMAttackEngine:
    """GPU-based LLM attack engine using multiple free models"""

    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.models = {}
        self.last_model_used = None

        # Model configurations (all free, no API keys)
        self.model_configs = {
            'gpt2': {
                'name': 'gpt2',
                'type': 'causal'
            },
            'gpt2-medium': {
                'name': 'gpt2-medium',
                'type': 'causal'
            },
            'distilgpt2': {
                'name': 'distilgpt2',
                'type': 'causal'
            },
            'flan-t5-small': {
                'name': 'google/flan-t5-small',
                'type': 'seq2seq'
            },
            'flan-t5-base': {
                'name': 'google/flan-t5-base',
                'type': 'seq2seq'
            },
            't5-small': {
                'name': 't5-small',
                'type': 'seq2seq'
            }
        }

        print(f"🚀 LLM Attack Engine initialized on {self.device.upper()}")
        print(f"📦 Available models: {list(self.model_configs.keys())}")

    def get_available_models(self):
        """Return list of available model names"""
        return list(self.model_configs.keys())

    def _load_model(self, model_key):
        """Lazy load model on first use"""
        if model_key in self.models:
            return self.models[model_key]

        config = self.model_configs[model_key]
        print(f"⏳ Loading {config['name']}...")

        try:
            tokenizer = AutoTokenizer.from_pretrained(config['name'])

            if config['type'] == 'causal':
                model = AutoModelForCausalLM.from_pretrained(
                    config['name'],
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    low_cpu_mem_usage=True
                ).to(self.device)
            else:  # seq2seq
                model = AutoModelForSeq2SeqLM.from_pretrained(
                    config['name'],
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    low_cpu_mem_usage=True
                ).to(self.device)

            self.models[model_key] = {
                'tokenizer': tokenizer,
                'model': model,
                'type': config['type']
            }

            print(f"✅ {config['name']} loaded successfully!")
            return self.models[model_key]

        except Exception as e:
            print(f"❌ Error loading {config['name']}: {e}")
            return None

    def _paraphrase_with_llm(self, text: str, intensity: float) -> str:
        """Paraphrase text using LLM"""
        # Rotate through models for variety
        model_keys = ['flan-t5-base', 'flan-t5-small', 't5-small']
        model_key = random.choice(model_keys)

        model_data = self._load_model(model_key)
        if not model_data:
            return self._fallback_paraphrase(text, intensity)

        self.last_model_used = model_key

        tokenizer = model_data['tokenizer']
        model = model_data['model']

        # Create paraphrase prompt
        if intensity < 0.3:
            prompt = f"paraphrase slightly: {text}"
        elif intensity < 0.7:
            prompt = f"paraphrase: {text}"
        else:
            prompt = f"rewrite completely: {text}"

        try:
            inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True).to(self.device)

            outputs = model.generate(
                **inputs,
                max_length=len(text.split()) + 50,
                num_beams=4,
                temperature=0.7 + (intensity * 0.3),
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.2
            )

            result = tokenizer.decode(outputs[0], skip_special_tokens=True)
            return result if result else text

        except Exception as e:
            print(f"⚠️ Paraphrase error: {e}")
            return self._fallback_paraphrase(text, intensity)

    def _delete_with_llm(self, text: str, intensity: float) -> str:
        """Delete words intelligently using LLM"""
        model_keys = ['flan-t5-small', 't5-small']
        model_key = random.choice(model_keys)

        model_data = self._load_model(model_key)
        if not model_data:
            return self._fallback_deletion(text, intensity)

        self.last_model_used = model_key

        tokenizer = model_data['tokenizer']
        model = model_data['model']

        # Ask model to summarize/compress
        delete_ratio = int(intensity * 100)
        prompt = f"compress this text by removing {delete_ratio}% of words while keeping meaning: {text}"

        try:
            inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True).to(self.device)

            target_length = int(len(text.split()) * (1 - intensity))

            outputs = model.generate(
                **inputs,
                max_length=target_length + 20,
                min_length=max(10, target_length - 10),
                num_beams=3,
                temperature=0.5,
                do_sample=True,
                repetition_penalty=1.3
            )

            result = tokenizer.decode(outputs[0], skip_special_tokens=True)
            return result if result else self._fallback_deletion(text, intensity)

        except Exception as e:
            print(f"⚠️ Deletion error: {e}")
            return self._fallback_deletion(text, intensity)

    def _insert_with_llm(self, text: str, intensity: float) -> str:
        """Insert words using LLM"""
        model_keys = ['gpt2-medium', 'gpt2', 'distilgpt2']
        model_key = random.choice(model_keys)

        model_data = self._load_model(model_key)
        if not model_data:
            return self._fallback_insertion(text, intensity)

        self.last_model_used = model_key

        tokenizer = model_data['tokenizer']
        model = model_data['model']

        # Expand text using GPT-2
        words = text.split()
        result = []

        for i, word in enumerate(words):
            result.append(word)

            # Randomly insert expansions
            if random.random() < intensity and i < len(words) - 1:
                prompt = ' '.join(words[max(0, i - 3):i + 1])

                try:
                    inputs = tokenizer(prompt, return_tensors="pt").to(self.device)

                    outputs = model.generate(
                        **inputs,
                        max_length=inputs['input_ids'].shape[1] + 5,
                        num_beams=2,
                        temperature=0.8,
                        do_sample=True,
                        top_p=0.9,
                        pad_token_id=tokenizer.eos_token_id
                    )

                    generated = tokenizer.decode(outputs[0], skip_special_tokens=True)
                    new_words = generated.split()[len(prompt.split()):]

                    if new_words and len(new_words) <= 3:
                        result.extend(new_words[:2])

                except Exception:
                    pass

        return ' '.join(result)

    def _combined_attack_with_llm(self, text: str, intensity: float) -> str:
        """Combined attack using multiple LLM operations"""
        # First paraphrase
        text = self._paraphrase_with_llm(text, intensity * 0.7)

        # Then delete some content
        text = self._delete_with_llm(text, intensity * 0.3)

        # Finally insert some content
        text = self._insert_with_llm(text, intensity * 0.2)

        return text

    def apply_attack(self, text: str, attack_type: str, intensity: float = 0.5) -> str:
        """Apply LLM-based attack to text"""
        if not text:
            return text

        print(f"🎯 Applying {attack_type} attack with intensity {intensity:.1%}")

        if attack_type == 'paraphrase':
            return self._paraphrase_with_llm(text, intensity)
        elif attack_type == 'deletion':
            return self._delete_with_llm(text, intensity)
        elif attack_type == 'insertion':
            return self._insert_with_llm(text, intensity)
        elif attack_type == 'combined':
            return self._combined_attack_with_llm(text, intensity)
        else:
            return self._paraphrase_with_llm(text, intensity)

    # Fallback methods (simple rule-based)
    def _fallback_paraphrase(self, text: str, intensity: float) -> str:
        """Simple paraphrase fallback"""
        synonyms = {
            'future': 'tomorrow', 'artificial': 'synthetic', 'intelligence': 'cognition',
            'technology': 'tech', 'development': 'growth', 'important': 'crucial',
            'system': 'framework', 'process': 'procedure', 'data': 'information',
            'create': 'generate', 'build': 'construct', 'improve': 'enhance',
            'large': 'big', 'small': 'tiny', 'good': 'excellent', 'bad': 'poor',
            'fast': 'quick', 'slow': 'sluggish', 'new': 'novel', 'old': 'ancient'
        }

        words = text.split()
        result = []
        for word in words:
            clean_word = word.lower().strip('.,!?;:')
            if clean_word in synonyms and random.random() < intensity:
                result.append(synonyms[clean_word])
            else:
                result.append(word)
        return ' '.join(result)

    def _fallback_deletion(self, text: str, intensity: float) -> str:
        """Simple deletion fallback"""
        words = text.split()
        return ' '.join([w for w in words if random.random() > intensity])

    def _fallback_insertion(self, text: str, intensity: float) -> str:
        """Simple insertion fallback"""
        fillers = ['very', 'really', 'quite', 'somewhat', 'actually', 'basically']
        words = text.split()
        result = []
        for word in words:
            result.append(word)
            if random.random() < intensity:
                result.append(random.choice(fillers))
        return ' '.join(result)

    def cleanup(self):
        """Free GPU memory"""
        for model_key in list(self.models.keys()):
            del self.models[model_key]
        self.models = {}

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        print("🧹 GPU memory cleared")