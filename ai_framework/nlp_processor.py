"""
Natural Language Processing component using NLTK
"""
import re
from typing import Dict, List, Tuple, Optional
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
from nltk.corpus import stopwords
from nltk.chunk import ne_chunk
from nltk.stem import WordNetLemmatizer

from .models import ActionType, ParsedCommand


class NLTKProcessor:
    """Advanced Natural Language Processing component using NLTK"""

    def __init__(self):
        # Setup NLTK tools
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))

        # Dictionary: English words → Actions
        self.action_mappings = {
            ActionType.TAP: {
                'verbs': ['tap', 'touch', 'press', 'hit', 'poke'],
                'patterns': [r'\btap\b', r'\btouch\b', r'\bpress\b', r'\bhit\b']
            },
            ActionType.CLICK: {
                'verbs': ['click', 'select', 'choose', 'pick'],
                'patterns': [r'\bclick\b', r'\bselect\b', r'\bchoose\b', r'\bpick\b']
            },
            ActionType.SWIPE: {
                'verbs': ['swipe', 'drag', 'slide', 'flick'],
                'patterns': [r'\bswipe\b', r'\bdrag\b', r'\bslide\b', r'\bflick\b']
            },
            ActionType.SCROLL: {
                'verbs': ['scroll', 'browse', 'move'],
                'patterns': [r'\bscroll\b', r'\bbrowse\b']
            },
            ActionType.TYPE: {
                'verbs': ['type', 'enter', 'input', 'write', 'fill'],
                'patterns': [r'\btype\b', r'\benter\b', r'\binput\b', r'\bwrite\b', r'\bfill\b']
            },
            ActionType.WAIT: {
                'verbs': ['wait', 'pause', 'delay', 'hold'],
                'patterns': [r'\bwait\b', r'\bpause\b', r'\bdelay\b', r'\bhold\b']
            },
            ActionType.VERIFY: {
                'verbs': ['verify', 'check', 'see', 'view', 'confirm', 'validate'],
                'patterns': [r'\bverify\b', r'\bcheck\b', r'\bsee\b', r'\bview\b', r'\bconfirm\b']
            },
            ActionType.NAVIGATE: {
                'verbs': ['go', 'navigate', 'open', 'visit', 'move'],
                'patterns': [r'\bgo\s+to\b', r'\bnavigate\b', r'\bopen\b', r'\bvisit\b']
            }
        }

        # Dictionary: English words → UI Elements
        self.ui_element_categories = {
            'interactive': ['button', 'btn', 'link', 'icon', 'tab', 'menu', 'option'],
            'input': ['field', 'input', 'box', 'textbox', 'textarea', 'form'],
            'display': ['text', 'label', 'title', 'heading', 'message', 'notification'],
            'container': ['panel', 'card', 'section', 'area', 'region', 'container'],
            'navigation': ['menu', 'navbar', 'toolbar', 'breadcrumb', 'pagination']
        }

        # Dictionary: English words → Directions
        self.direction_mappings = {
            'up': ['up', 'upward', 'above', 'top'],
            'down': ['down', 'downward', 'below', 'bottom'],
            'left': ['left', 'leftward', 'previous', 'back'],
            'right': ['right', 'rightward', 'next', 'forward']
        }

    def parse_command(self, command: str) -> ParsedCommand:
        """MAIN METHOD: Parse plain English command using NLTK"""
        original_command = command
        command = command.lower().strip()

        # --- fast intents for app lifecycle & simple verification ---
        cmd = command  # already lowercased & stripped above

        # App lifecycle commands
        if cmd in ("install the app", "install app"):
            return ParsedCommand(
                action=ActionType.INSTALL_APP,
                target="app",
                value=None,
                direction=None,
                verification=None,
                confidence=0.99,
                extracted_entities=["app"],
            )

        if cmd in ("uninstall the app", "uninstall app"):
            return ParsedCommand(
                action=ActionType.UNINSTALL_APP,
                target="app",
                value=None,
                direction=None,
                verification=None,
                confidence=0.99,
                extracted_entities=["app"],
            )

        if cmd in ("reinstall the app", "reinstall app"):
            return ParsedCommand(
                action=ActionType.REINSTALL_APP,
                target="app",
                value=None,
                direction=None,
                verification=None,
                confidence=0.99,
                extracted_entities=["app"],
            )

        # Launch/open app phrases
        if cmd in ("launch the app", "launch app", "open app", "start app"):
            return ParsedCommand(
                action=ActionType.NAVIGATE,  # framework should map this to driver.launch_app()
                target="app",
                value=None,
                direction=None,
                verification=None,
                confidence=0.99,
                extracted_entities=["app"],
            )

        # Expect/verify quoted text e.g. expect to see "Home"
        m = re.match(r'^(expect\s+to\s+see|verify|check)\s+"([^"]+)"$', cmd)
        if m:
            target_text = m.group(2)
            return ParsedCommand(
                action=ActionType.VERIFY,
                target=target_text,
                value=None,
                direction=None,
                verification=target_text,
                confidence=0.99,
                extracted_entities=[target_text],
            )

        # Step 1: Break sentence into words and analyze grammar
        tokens = word_tokenize(command)  # ['tap', 'on', 'login', 'button']
        pos_tags = pos_tag(tokens)  # [('tap', 'VB'), ('on', 'IN'), ('login', 'NN'), ('button', 'NN')]

        # Step 2: Extract important nouns and names
        entities = self._extract_entities(command, pos_tags)

        # Step 3: Figure out what action to perform
        action, action_confidence = self._detect_action_nltk(tokens, pos_tags)

        # Step 4: Figure out what element to target
        target, target_confidence = self._extract_target_nltk(command, tokens, pos_tags, entities)

        # Step 5: Extract additional info
        value = self._extract_value_nltk(command, tokens, pos_tags, action)
        direction = self._extract_direction_nltk(tokens)
        verification = self._extract_verification_nltk(command, tokens, pos_tags)

        # Step 6: Calculate overall confidence
        overall_confidence = (action_confidence + target_confidence) / 2

        # Step 7: Return parsed result
        return ParsedCommand(
            action=action,
            target=target,
            value=value,
            direction=direction,
            verification=verification,
            confidence=overall_confidence,
            extracted_entities=entities
        )

    def _extract_entities(self, command: str, pos_tags: List[Tuple[str, str]]) -> List[str]:
        """Extract important nouns and names from the sentence"""
        entities = []

        # Find proper nouns (Names) and common nouns
        for word, tag in pos_tags:
            if tag in ['NNP', 'NNPS']:  # Proper nouns like "Gmail", "Settings"
                entities.append(word)
            elif tag in ['NN', 'NNS'] and word not in self.stop_words:  # Common nouns like "button", "field"
                entities.append(word)

        # Use NLTK's smart entity recognition
        try:
            tree = ne_chunk(pos_tags)
            for subtree in tree:
                if hasattr(subtree, 'label'):
                    entity = ' '.join([token for token, pos in subtree.leaves()])
                    entities.append(entity)
        except:
            pass  # If it fails, just skip

        return list(set(entities))  # Remove duplicates

    def _detect_action_nltk(self, tokens: List[str], pos_tags: List[Tuple[str, str]]) -> Tuple[ActionType, float]:
        """Figure out what action the user wants (tap, swipe, type, etc.)"""
        action_scores = {action: 0.0 for action in ActionType}

        # Find all verbs in the sentence
        verbs = [word.lower() for word, tag in pos_tags if tag.startswith('VB')]

        # Score each action based on verb matches
        for action_type, config in self.action_mappings.items():
            for verb in verbs:
                # Check if verb matches (including root form)
                try:
                    lemmatized_verb = self.lemmatizer.lemmatize(verb, 'v')
                except Exception:
                    lemmatized_verb = verb
                if lemmatized_verb in config['verbs'] or verb in config['verbs']:
                    action_scores[action_type] += 1.0

            # Also check for pattern matches
            command_text = ' '.join(tokens)
            for pattern in config['patterns']:
                if re.search(pattern, command_text):
                    action_scores[action_type] += 0.8

        # Special case: compound actions like "tap and verify"
        if any(word in tokens for word in ['see', 'view', 'check']) and any(
                word in tokens for word in ['tap', 'click']):
            action_scores[ActionType.TAP] += 0.5
            action_scores[ActionType.VERIFY] += 0.3

        # Find the best action
        best_action = max(action_scores, key=action_scores.get)
        confidence = min(action_scores[best_action], 1.0)

        # Default to TAP if nothing clear
        if confidence == 0.0:
            return ActionType.TAP, 0.3

        return best_action, confidence

    def _extract_target_nltk(self, command: str, tokens: List[str], pos_tags: List[Tuple[str, str]],
                             entities: List[str]) -> Tuple[str, float]:
        """Figure out what element the user wants to interact with"""
        target_candidates = []

        # First: Look for quoted strings (highest confidence)
        quoted_match = re.search(r'["\']([^"\']+)["\']', command)
        if quoted_match:
            return quoted_match.group(1), 1.0

        # Second: Extract noun phrases like "login button", "email field"
        noun_phrases = self._extract_noun_phrases(pos_tags)

        # Score each phrase based on how UI-like it sounds
        for phrase in noun_phrases:
            score = self._score_ui_element(phrase.lower())
            if score > 0:
                target_candidates.append((phrase, score))

        # Third: Add entities as candidates
        for entity in entities:
            if entity.lower() not in self.stop_words:
                score = self._score_ui_element(entity.lower())
                target_candidates.append((entity, score + 0.2))  # Bonus for being an entity

        # Fourth: Look for preposition-based targets like "on the dashboard"
        prep_targets = self._extract_prepositional_targets(tokens, pos_tags)
        for target in prep_targets:
            score = self._score_ui_element(target.lower())
            target_candidates.append((target, score + 0.1))

        # Return the best candidate
        if target_candidates:
            target_candidates.sort(key=lambda x: x[1], reverse=True)
            best_target, confidence = target_candidates[0]
            return best_target, min(confidence, 1.0)

        # Fallback: use first significant noun
        for word, tag in pos_tags:
            if tag.startswith('NN') and word.lower() not in self.stop_words:
                return word, 0.3

        return 'element', 0.1

    def _extract_noun_phrases(self, pos_tags: List[Tuple[str, str]]) -> List[str]:
        """Extract noun phrases like 'login button', 'email field'"""
        noun_phrases = []
        current_phrase = []

        for word, tag in pos_tags:
            # If it's a determiner (the, a), adjective, or noun, add to phrase
            if tag.startswith('DT') or tag.startswith('JJ') or tag.startswith('NN'):
                current_phrase.append(word)
            else:
                # End of phrase, save it if it contains nouns
                if current_phrase and any(
                        tag.startswith('NN') for word, tag in [(w, pos_tag([w])[0][1]) for w in current_phrase]):
                    phrase = ' '.join(current_phrase)
                    if len(phrase.split()) <= 4:  # Not too long
                        noun_phrases.append(phrase)
                current_phrase = []

        # Don't forget the last phrase
        if current_phrase:
            phrase = ' '.join(current_phrase)
            if len(phrase.split()) <= 4:
                noun_phrases.append(phrase)

        return noun_phrases

    def _extract_prepositional_targets(self, tokens: List[str], pos_tags: List[Tuple[str, str]]) -> List[str]:
        """Extract targets after prepositions like 'on the dashboard', 'in settings'"""
        targets = []
        prepositions = ['on', 'in', 'at', 'from', 'to']

        for i, (word, tag) in enumerate(pos_tags):
            if word.lower() in prepositions and i + 1 < len(pos_tags):
                # Look for noun phrase after preposition
                phrase_words = []
                for j in range(i + 1, min(i + 5, len(pos_tags))):  # Look ahead up to 4 words
                    next_word, next_tag = pos_tags[j]
                    if next_tag.startswith('DT') or next_tag.startswith('JJ') or next_tag.startswith('NN'):
                        phrase_words.append(next_word)
                    else:
                        break

                if phrase_words:
                    targets.append(' '.join(phrase_words))

        return targets

    def _score_ui_element(self, phrase: str) -> float:
        """Score how likely a phrase is to be a UI element"""
        score = 0.0

        # Check against known UI element types
        for category, elements in self.ui_element_categories.items():
            for element in elements:
                if element in phrase:
                    score += 0.8
                    break

        # Bonus for common UI patterns
        ui_patterns = [
            r'\b\w+\s+(button|btn|icon|field|menu|tab)\b',
            r'\b(user|profile|account|settings|dashboard|balance)\b',
            r'\b\w+\s+(details|information|info|data)\b'
        ]

        for pattern in ui_patterns:
            if re.search(pattern, phrase):
                score += 0.5
                break

        # Small penalty for very common words
        common_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
        if any(word in phrase for word in common_words):
            score -= 0.1

        return max(score, 0.0)

    def _extract_value_nltk(self, command: str, tokens: List[str], pos_tags: List[Tuple[str, str]],
                            action: ActionType) -> Optional[str]:
        """Extract text to type (only for TYPE actions)"""
        if action != ActionType.TYPE:
            return None

        # Look for quoted strings first
        quoted_match = re.search(r'["\']([^"\']+)["\']', command)
        if quoted_match:
            return quoted_match.group(1)

        # Look for patterns like "type hello" or "enter username"
        type_verbs = ['type', 'enter', 'input', 'write', 'fill']
        for i, (word, tag) in enumerate(pos_tags):
            if word.lower() in type_verbs and i + 1 < len(pos_tags):
                value_words = []
                for j in range(i + 1, len(pos_tags)):
                    next_word, next_tag = pos_tags[j]
                    if next_tag.startswith('IN') or next_tag.startswith('TO'):  # Stop at prepositions
                        break
                    if next_word.lower() not in ['in', 'into', 'on', 'at']:
                        value_words.append(next_word)

                if value_words:
                    return ' '.join(value_words)

        return None

    def _extract_direction_nltk(self, tokens: List[str]) -> Optional[str]:
        """Extract direction for swipe actions"""
        for direction, synonyms in self.direction_mappings.items():
            for synonym in synonyms:
                if synonym in tokens:
                    return direction
        return None

    def _extract_verification_nltk(self, command: str, tokens: List[str], pos_tags: List[Tuple[str, str]]) -> Optional[
        str]:
        """Extract what to verify"""
        verify_verbs = ['see', 'view', 'check', 'verify', 'confirm', 'validate']

        for i, (word, tag) in enumerate(pos_tags):
            if word.lower() in verify_verbs:
                # Extract the noun phrase following the verified verb
                verification_words = []
                for j in range(i + 1, len(pos_tags)):
                    next_word, next_tag = pos_tags[j]
                    if next_tag.startswith('DT') or next_tag.startswith('JJ') or next_tag.startswith('NN'):
                        verification_words.append(next_word)
                    elif next_word.lower() in ['details', 'information', 'info', 'data']:
                        verification_words.append(next_word)
                        break
                    elif len(verification_words) > 0:
                        break

                if verification_words:
                    return ' '.join(verification_words)

        # Look for "and see/view" patterns
        and_see_match = re.search(r'(?:and|to)\s+(?:see|view|check)\s+(?:the\s+)?(.+?)(?:\s+details|\s+information|$)',
                                  command)
        if and_see_match:
            return and_see_match.group(1).strip()

        return None