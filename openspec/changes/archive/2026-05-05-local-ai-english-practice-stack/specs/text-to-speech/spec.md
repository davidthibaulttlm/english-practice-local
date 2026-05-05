## ADDED Requirements

### Requirement: Text-to-speech synthesis endpoint
The system SHALL provide an HTTP endpoint that accepts text input and returns synthesized speech audio in WAV format.

#### Scenario: Successful synthesis
- **WHEN** a client sends a POST request with text content to the TTS endpoint
- **THEN** the system returns a WAV audio file of the synthesized speech

### Requirement: Multiple English accent support
The system SHALL support at least two English accents (US and UK) for text-to-speech synthesis.

#### Scenario: US accent synthesis
- **WHEN** a client requests synthesis with `accent=en-US`
- **THEN** the system uses a US English Piper voice model

#### Scenario: UK accent synthesis
- **WHEN** a client requests synthesis with `accent=en-GB`
- **THEN** the system uses a UK English Piper voice model

### Requirement: Model selection by RAM tier
The system SHALL load Piper voice models appropriate for the configured RAM tier at startup.

#### Scenario: All tiers load standard quality voices
- **WHEN** any RAM tier is configured
- **THEN** the system loads standard-quality Piper voices (since Piper models are lightweight across all tiers)

### Requirement: Model caching in Docker volume
The system SHALL download Piper voice models to a persistent Docker volume so they are not re-downloaded on container restart.

#### Scenario: Voice model persists across restarts
- **WHEN** the container is restarted after initial model download
- **THEN** the voice models are loaded from the volume without re-downloading
