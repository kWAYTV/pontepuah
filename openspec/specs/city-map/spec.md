# City Map

## Purpose
Help players find any street or place in the city and get there.

## Requirements

### Requirement: Search
The map SHALL find streets and places by name, ignoring accents, capital letters and small mistakes, in Galician or in Spanish.

#### Scenario: Searching without accents
- **WHEN** the player types "ferreria" or "peregrina"
- **THEN** matching streets and places are listed

#### Scenario: Searching in Spanish
- **WHEN** the player types "plaza de la herrería"
- **THEN** Praza da Ferraría is listed

### Requirement: Route
Choosing a destination SHALL draw a route from the player to it on the map and the minimap.

#### Scenario: Leaving the route
- **WHEN** the player moves away from the route
- **THEN** a new one is drawn from where they are

### Requirement: Work on the map
The map SHALL show who has work near the player, unless the player is already working.

#### Scenario: Choosing someone on the map
- **WHEN** the player presses the sign of someone with work
- **THEN** the map says what the work is, and can mark the route to them

### Requirement: Sharing a place
The player SHALL be able to share a link that starts the game at a place.

#### Scenario: Sharing from a computer
- **WHEN** the player shares a place on a computer
- **THEN** the link is copied and a notice says so
