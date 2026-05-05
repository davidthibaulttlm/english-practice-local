## ADDED Requirements

### Requirement: Word-level pronunciation scoring
The system SHALL compare the user's transcribed speech against a reference text and produce a per-word pronunciation score based on Whisper's confidence values and word alignment.

#### Scenario: Correct pronunciation
- **WHEN** the user speaks a sentence matching the reference text and Whisper returns high confidence scores for all words
- **THEN** the system marks all words as correctly pronounced with a score of at least 0.8

#### Scenario: Mispronounced word detection
- **WHEN** a word is transcribed with low confidence (below the configured threshold)
- **THEN** the system flags that word as potentially mispronounced and includes the transcribed variant

#### Scenario: Missing word detection
- **WHEN** a word from the reference text does not appear in the transcription
- **THEN** the system flags the word as missing from the user's speech

### Requirement: Pronunciation feedback endpoint
The system SHALL provide an HTTP endpoint that accepts reference text and transcribed speech data, and returns structured pronunciation feedback.

#### Scenario: Feedback response structure
- **WHEN** a client sends reference text and transcription data to the feedback endpoint
- **THEN** the system returns a JSON object with an array of word-level results, each containing the word, status (correct/mispronounced/missing), confidence score, and suggested correction

### Requirement: Configurable confidence threshold
The system SHALL allow the confidence threshold for marking words as mispronounced to be configured via environment variable.

#### Scenario: Custom threshold
- **WHEN** `PRONUNCIATION_THRESHOLD` is set to `0.7`
- **THEN** words with Whisper confidence below 0.7 are flagged as mispronounced

#### Scenario: Default threshold
- **WHEN** `PRONUNCIATION_THRESHOLD` is not set
- **THEN** the system uses a default threshold of 0.6

### Requirement: Reference audio generation
The system SHALL generate reference audio for any given text using the TTS service, allowing users to hear the correct pronunciation.

#### Scenario: Reference audio on demand
- **WHEN** a client requests reference audio for a sentence
- **THEN** the system returns TTS-generated audio in the selected accent
