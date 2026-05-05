## ADDED Requirements

### Requirement: Real-time speech recognition via WebSocket
The system SHALL provide a WebSocket endpoint that accepts audio chunks from the browser's microphone and returns incremental transcription results.

#### Scenario: Successful streaming transcription
- **WHEN** a client connects to the WebSocket endpoint and sends 16kHz PCM audio chunks
- **THEN** the system returns JSON messages containing the transcribed text with word-level timestamps

#### Scenario: Connection closure
- **WHEN** a client disconnects from the WebSocket
- **THEN** the system releases the associated inference resources

### Requirement: Word-level timestamp extraction
The system SHALL extract word-level timestamps from Whisper transcription output, including start time, end time, word text, and confidence score for each word.

#### Scenario: Transcription with timestamps
- **WHEN** the user speaks "Hello, how are you?"
- **THEN** the system returns an array of word objects, each containing `word`, `start`, `end`, and `probability` fields

### Requirement: Model selection by RAM tier
The system SHALL load the Whisper model variant corresponding to the configured RAM tier at startup.

#### Scenario: 8GB tier loads tiny model
- **WHEN** `RAM_TIER=8gb` is set in the environment
- **THEN** the system loads the `tiny` Whisper model

#### Scenario: 16GB tier loads base model
- **WHEN** `RAM_TIER=16gb` is set in the environment
- **THEN** the system loads the `base` or `small` Whisper model

#### Scenario: 32GB tier loads medium model
- **WHEN** `RAM_TIER=32gb` is set in the environment
- **THEN** the system loads the `medium` Whisper model

### Requirement: Model caching in Docker volume
The system SHALL download Whisper models to a persistent Docker volume so they are not re-downloaded on container restart.

#### Scenario: Model persists across restarts
- **WHEN** the container is restarted after initial model download
- **THEN** the model is loaded from the volume without re-downloading
