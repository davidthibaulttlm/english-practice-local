## ADDED Requirements

### Requirement: Microphone capture and streaming
The application SHALL capture the user's microphone input via the Web Audio API and stream audio chunks to the speech-to-text service through a WebSocket connection.

#### Scenario: Microphone access
- **WHEN** the user clicks the "Start Speaking" button and grants microphone permission
- **THEN** the application captures audio at 16kHz mono PCM and streams it to the backend

#### Scenario: Permission denied
- **WHEN** the user denies microphone permission
- **THEN** the application displays an error message instructing the user to enable microphone access

### Requirement: Real-time transcription display
The application SHALL display the user's speech as it is transcribed in real time.

#### Scenario: Live transcription
- **WHEN** the backend sends incremental transcription results
- **THEN** the application updates the transcription display without requiring a page refresh

### Requirement: Pronunciation feedback visualization
The application SHALL display pronunciation feedback with color-coded word results (green for correct, red for mispronounced, gray for missing).

#### Scenario: Feedback display
- **WHEN** pronunciation feedback is received from the backend
- **THEN** each word in the reference text is displayed with its corresponding color-coded status

### Requirement: Reference audio playback
The application SHALL provide a button to play reference audio for the current practice sentence using the TTS service.

#### Scenario: Play reference audio
- **WHEN** the user clicks the "Listen" button
- **THEN** the application fetches and plays the TTS-generated audio for the reference sentence

### Requirement: Sentence library
The application SHALL provide a set of practice sentences organized by difficulty level (beginner, intermediate, advanced) that users can select for practice.

#### Scenario: Browse sentences
- **WHEN** the user opens the practice interface
- **THEN** the user sees a list of sentences categorized by difficulty level and can select one to practice

### Requirement: Bilingual interface (English/French)
The application SHALL provide a language toggle to switch the UI between English and French.

#### Scenario: Language switch
- **WHEN** the user selects French as the UI language
- **THEN** all interface labels, buttons, and instructions are displayed in French
