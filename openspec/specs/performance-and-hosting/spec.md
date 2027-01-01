# Performance And Hosting

## Purpose
Run smoothly on ordinary phones, and cost nothing per visitor.

## Requirements

### Requirement: Start screen
A start screen SHALL cover the city until the player goes in, show how much is loaded, and keep everything in its place when loading ends.

#### Scenario: Opening the game
- **WHEN** the surroundings of the player are loading
- **THEN** Ravachol crosses the bridge as they load, and no half-built city is visible

#### Scenario: Ready to play
- **WHEN** the surroundings are loaded
- **THEN** he has crossed the bridge, and the start button takes the place of the loading text

#### Scenario: Loading fails
- **WHEN** the city can't be loaded
- **THEN** the screen says so and offers to load it again

### Requirement: Loading as you go
Only the surroundings of the player SHALL be downloaded.

#### Scenario: Moving across the city
- **WHEN** the player gets near a part of the city that isn't loaded
- **THEN** it is downloaded in the background, and distant parts are freed

#### Scenario: A landmark far away
- **WHEN** the player starts in A Peregrina
- **THEN** the train station isn't downloaded until they get near

### Requirement: Adapting to the device
The game SHALL choose a graphics level for the device, let the player change it, and lower the resolution when frames are slow.

#### Scenario: A slow phone
- **WHEN** frames take too long for two seconds
- **THEN** the resolution goes down one step

### Requirement: Static files only
The published game SHALL be a folder of static files that any web server or CDN can serve, without calls to other services.

#### Scenario: A visitor plays
- **WHEN** the game is open
- **THEN** every request goes to the site itself

### Requirement: Long-lived caching
Data and models SHALL be cached by browsers until a new version is published.

#### Scenario: New city data is published
- **WHEN** the data changes
- **THEN** its addresses change, and returning visitors download it once

#### Scenario: Opening the game while a new version is being published
- **WHEN** a file is not there yet and the game fails to load
- **THEN** the game loads normally a few minutes later, because the failure isn't kept
