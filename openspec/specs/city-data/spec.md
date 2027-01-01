# City Data

## Purpose
Keep the city as close to the real Pontevedra as free, open data allows, and make it easy to refresh when the sources change.

## Requirements

### Requirement: Real streets
The city SHALL contain every street, path and bridge that OpenStreetMap has inside the playable square of 5 km, with its name, direction, width and posted speed limit where known.

#### Scenario: A street has a posted limit
- **WHEN** OpenStreetMap records a speed limit for a street
- **THEN** that limit is the one shown and obeyed by traffic

#### Scenario: A street has no posted limit
- **WHEN** the limit is unknown
- **THEN** the usual limit for that kind of street applies

### Requirement: Real paving
Streets SHALL have the surface and pavements OpenStreetMap records for them. Where it records none, the surface SHALL be the usual one for that kind of street and part of the city, and the pavements SHALL fit between the roadway and the walls.

#### Scenario: A street in the old town
- **WHEN** the player walks along a street of granite slabs
- **THEN** the ground has the joints of the slabs, along the street

#### Scenario: A narrow street
- **WHEN** there is no room for a pavement between the roadway and a wall
- **THEN** there is none on that side

#### Scenario: The ground around homes
- **WHEN** the player looks at the ground between a street and the homes beside it
- **THEN** it is paved near the street and everywhere in the centre, and garden farther back

### Requirement: Clear roadways
Trees, lamps, furniture and parked cars SHALL stand outside the roadway, and leave a lane free in pedestrian streets. An inspection SHALL list whatever is left on one.

#### Scenario: The map has a tree on the edge of a street
- **WHEN** its trunk would stand on the roadway
- **THEN** it is moved to the pavement beside it

#### Scenario: Two sources put things in the same place
- **WHEN** a tree and a bus stop, a bench or a parked car would stand inside each other
- **THEN** only one of them is there

### Requirement: Measured buildings
Every building SHALL stand on its Cadastre outline, with the height IGN measured from the air, the roof color of the latest aerial photo, and the wall color of its Cadastre facade photo.

#### Scenario: A building is newer than the height survey
- **WHEN** the survey finds nothing on a building's outline
- **THEN** its height is estimated from its number of floors

#### Scenario: A bar or shop with an inside is on the ground floor of a building
- **WHEN** a bar or shop with an inside takes part of a building
- **THEN** the building keeps its other floors, and no other shop opens in its front

#### Scenario: A building has no usable photo
- **WHEN** the Cadastre has no facade photo of a building
- **THEN** its walls get a color typical of its age and use

### Requirement: Complete buildings
The city SHALL have the Cadastre's buildings of every municipality in the area, and the ones on OpenStreetMap that the Cadastre lacks.

#### Scenario: A new building is not registered yet
- **WHEN** OpenStreetMap has a finished building on ground where the Cadastre has none
- **THEN** the building is in the city

### Requirement: Real facades
A building described from its facade photo SHALL have the material, colors, floors, balconies and galleries of the real one. Walls that touch another building SHALL have no windows.

#### Scenario: Nobody has described a building
- **WHEN** a building has no description
- **THEN** its facade is typical of its age and use, in its measured color

### Requirement: Real shops
Shops, bars, banks and hotels from OpenStreetMap and Overture Maps SHALL have a shopfront with their name on a wall that faces open ground. A shop whose address the Cadastre knows SHALL be in the building of that address.

#### Scenario: Two sources know the same shop
- **WHEN** both list a shop with the same name nearby
- **THEN** it appears once

#### Scenario: The point of a shop is in the next building
- **WHEN** a list puts Pub Otto in another street than its address, Rúa Licenciado Francisco de Paula Cousiño 12
- **THEN** its shopfront is at that number

#### Scenario: A name with a typing error
- **WHEN** two lists write the long name of one shop with a letter or two of difference
- **THEN** it appears once

#### Scenario: A shop on a corner
- **WHEN** a correction says that a shop turns the corner, as Taberna Zentola does
- **THEN** it has windows in both streets, with the same look

#### Scenario: A shop in a modelled building
- **WHEN** a shop is in a building that is a landmark, as Burger King is
- **THEN** it has only the front of its model

#### Scenario: A club by day
- **WHEN** it is daytime
- **THEN** the shutter of the club is down

#### Scenario: A bar or shop with an inside
- **WHEN** a bar or shop is modelled with its rooms
- **THEN** it has only the front of its model

### Requirement: Ground floors without a known shop
Ground floors in town whose use nobody has recorded SHALL look like what they usually are: shutters, empty shops to look into, and doors to the flats. They SHALL NOT carry invented names.

#### Scenario: Someone walks past a block of flats
- **WHEN** no shop is known there
- **THEN** its ground floor has shutters, windows with a room behind them or a doorway

### Requirement: Walls and railings
Walls, fences and hedges from OpenStreetMap SHALL stand in the city, and railings SHALL follow the river wherever a street runs beside it.

#### Scenario: Someone walks to the river
- **WHEN** the player reaches a railing on foot or by car
- **THEN** it stops them

#### Scenario: A wall that a model already has
- **WHEN** the map draws the wall around the Cruz dos Caídos, which its model has too
- **THEN** only the one of the model stands

### Requirement: Level streets
Streets SHALL be level from side to side and with the streets they touch, and squares SHALL be free of the survey's bumps.

#### Scenario: A street climbs a hill
- **WHEN** a street has a slope
- **THEN** it keeps its slope along its length

#### Scenario: Two streets run side by side
- **WHEN** their edges touch
- **THEN** the player walks from one to the other without a step

### Requirement: Facade photos stay private
Facade photos show people and number plates. The build SHALL keep only colors and written descriptions of buildings and never store or publish the photos.

#### Scenario: Colors are measured
- **WHEN** a facade photo has been measured
- **THEN** only its color or description is written to disk

### Requirement: Real trees
Trees SHALL stand where IGN's vegetation survey or OpenStreetMap has them, at their measured height.

#### Scenario: The survey sees a tree over a building
- **WHEN** a tree top lies on a building or within 2 m of its walls
- **THEN** no trunk is placed there

### Requirement: Repeatable build
Building the city twice from the same downloads SHALL give identical files.

#### Scenario: Data is refreshed
- **WHEN** a maintainer deletes the download cache and builds the city
- **THEN** the current version of every source is downloaded and used

### Requirement: Bridges and viaducts
Bridges SHALL start and end at the height of the streets they join, stand on piers that leave the streets below free, and have railings with gaps where another street joins. Viaducts that the map only marks in part SHALL be completed from the terrain.

#### Scenario: The motorway passes over a street
- **WHEN** a street crosses below the AP-9
- **THEN** there is room for a vehicle to pass

#### Scenario: A street runs above the ground beside it
- **WHEN** a street is more than 0.4 m above the ground
- **THEN** it stands on a retaining wall, with a railing where the drop is dangerous

#### Scenario: One edge of a raised street falls away
- **WHEN** the ground under its edge is more than 0.5 m lower
- **THEN** the retaining wall reaches as far as that edge does

#### Scenario: A hill is higher than the road on a bridge
- **WHEN** the ground would come through the road
- **THEN** it is dug out under it

### Requirement: Walkable streets
Streets SHALL keep clear of walls: they are moved to where there is room, and buildings they go through have a passage. An inspection SHALL walk every street and list what is still wrong, including where nobody fits through.

#### Scenario: A service road goes lengthwise through a building
- **WHEN** it is indoors for more than 25 m
- **THEN** the road ends at the walls

#### Scenario: The map draws an alley against a wall
- **WHEN** the city is built
- **THEN** the alley runs between the walls on both sides

#### Scenario: The map draws a street across the corner of a building
- **WHEN** there is room within 3 m
- **THEN** the street goes around the corner

#### Scenario: A street runs under a building
- **WHEN** it goes along the inside of a wall
- **THEN** the wall is open along the street

### Requirement: Monuments and street furniture
Monuments, benches, bins, bus stops, bicycle racks and stone crosses SHALL stand where the map has them. Bars that open on a square or a wide pedestrian street SHALL have tables outside.

#### Scenario: Someone looks for Ravachol
- **WHEN** a player walks to Praza da Peregrina
- **THEN** the statue of the parrot is there

### Requirement: Corrected shops
Closed, renamed, missing and misplaced shops SHALL be corrected by hand, each with the page that shows it.

#### Scenario: A club changes its name
- **WHEN** a list still has Fifty Club
- **THEN** its sign says Cherry Club

### Requirement: Monuments in view
Nothing SHALL stand inside a monument, and the tables and parasols of terraces SHALL leave clear ground around it.

#### Scenario: A terrace beside Ravachol
- **WHEN** a bar next to a statue puts out tables
- **THEN** none of them, nor their parasols, touch the statue or stand right beside it

### Requirement: Drawn squares
A square traced by hand from the aerial photo SHALL have its own paving, lawns, trees and benches, and the map and the survey SHALL add none of theirs to it.

#### Scenario: The survey measures a car park ramp in a square
- **WHEN** the ramp is marked as a pit in the drawing of the square
- **THEN** the paving around it stays level

#### Scenario: The survey takes a wall beside the square for a tree
- **WHEN** the drawing has no tree there
- **THEN** no tree stands there
