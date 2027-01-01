# Jobs

## Purpose
Give players reasons to cross the city: work that pays, a race, and hidden parrots.

## Requirements

### Requirement: People with work
People in the streets near the player SHALL offer work, with a sign over their head that is also on the map and the minimap.

#### Scenario: Taking a job
- **WHEN** the player is beside someone with work and accepts
- **THEN** the job starts at once, and the offer has already said the destination, the pay and the time

#### Scenario: Looking for work
- **WHEN** the player chooses an offer in the menu
- **THEN** the menu closes and the way to that person is marked

#### Scenario: Hitting someone with work
- **WHEN** a vehicle hits someone with work
- **THEN** they fall like anyone else, and offer the work again once they get up

#### Scenario: Moving to another part of the city
- **WHEN** the player leaves the people with work behind
- **THEN** others near the player offer work instead

### Requirement: Taxi and delivery
The player SHALL be able to take passengers or orders to a real place in the city before the time ends, for money.

#### Scenario: A passenger without a car
- **WHEN** the player is beside a passenger on foot or on a scooter
- **THEN** the offer says that a car is needed

#### Scenario: Arriving in time
- **WHEN** the player stops at the destination before the time ends
- **THEN** they are paid what was offered, plus a tip of up to half of it for the time left, and the passenger gets out

#### Scenario: Running out of time
- **WHEN** the time ends first
- **THEN** the job ends without pay, and the passenger gets out

### Requirement: Bridge race
The race SHALL pass through four bridges and return to its start, and remember the best time.

#### Scenario: Beating the best time
- **WHEN** the player finishes faster than ever before
- **THEN** a notice shows the new record

### Requirement: Ravachol's parrots
Twenty parrots SHALL be hidden near real monuments, and stay found between visits.

#### Scenario: Finding a parrot
- **WHEN** the player reaches a parrot
- **THEN** it disappears, pays a reward and is counted

### Requirement: Buying vehicles
Money SHALL buy vehicles, which can then be brought to the player at any time.

#### Scenario: Not enough money
- **WHEN** the player can't afford a vehicle
- **THEN** its picture is dimmed and says how much is missing
