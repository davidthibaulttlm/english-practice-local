## ADDED Requirements

### Requirement: RAM tier selection via environment variable
The system SHALL read a `RAM_TIER` environment variable with accepted values of `8gb`, `16gb`, or `32gb` and configure all services accordingly.

#### Scenario: Valid tier selection
- **WHEN** `RAM_TIER=16gb` is set in `.env`
- **THEN** all services start with model variants appropriate for 16GB of RAM

#### Scenario: Invalid tier defaults to 8gb
- **WHEN** `RAM_TIER` is set to an unrecognized value or is not set
- **THEN** the system defaults to `8gb` tier configuration

### Requirement: Model variant mapping per tier
The system SHALL map each RAM tier to specific model variants as follows:

| Tier | Whisper Model | Piper Voice |
|------|--------------|-------------|
| 8gb  | tiny         | standard    |
| 16gb | small        | standard    |
| 32gb | medium       | high-quality|

#### Scenario: 8GB tier model mapping
- **WHEN** `RAM_TIER=8gb`
- **THEN** Whisper loads the `tiny` model and Piper loads standard-quality voices

#### Scenario: 16GB tier model mapping
- **WHEN** `RAM_TIER=16gb`
- **THEN** Whisper loads the `small` model and Piper loads standard-quality voices

#### Scenario: 32GB tier model mapping
- **WHEN** `RAM_TIER=32gb`
- **THEN** Whisper loads the `medium` model and Piper loads high-quality voices

### Requirement: Container memory limits per tier
The system SHALL set Docker container memory limits based on the configured RAM tier to prevent out-of-memory crashes.

#### Scenario: Memory limits are applied
- **WHEN** the Docker Compose stack starts with a configured RAM tier
- **THEN** each service container has memory limits appropriate for that tier

### Requirement: Environment template file
The system SHALL provide a `.env.example` file documenting all configurable environment variables with their accepted values and defaults.

#### Scenario: User setup from template
- **WHEN** a user copies `.env.example` to `.env` and sets `RAM_TIER`
- **THEN** the stack starts with the user's selected configuration

### Requirement: Data volume persistence
The system SHALL use Docker named volumes for model storage that persist across container rebuilds and restarts.

#### Scenario: Models survive container rebuild
- **WHEN** the user runs `docker compose down && docker compose up -d`
- **THEN** previously downloaded models are still available from the named volumes
