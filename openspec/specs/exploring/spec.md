# Exploring

## Purpose
Let anyone walk and drive through Pontevedra from a browser, on a computer or a phone.

## Requirements

### Requirement: Walking
The player SHALL walk, run and jump, be stopped by walls, and be able to cross bridges.

#### Scenario: Walking into a building
- **WHEN** the player walks against a wall
- **THEN** they slide along it without entering

### Requirement: Landmarks
The buildings that people in Pontevedra know by name SHALL be modelled from photos, in the place of the plain building the Cadastre has there.

#### Scenario: Looking for Teucro
- **WHEN** the player stands in Praza de San Xosé
- **THEN** the archer is on the clock tower of Afundación

#### Scenario: The cross in the Alameda
- **WHEN** the player comes along the Gran Vía
- **THEN** the Cruz dos Caídos faces them, and its steps lead up to the lawn

### Requirement: Terraces and stairs
People SHALL be able to walk on the terraces, stairs and courts of the landmarks, and railings SHALL stop them at the edges.

#### Scenario: Climbing the steps of San Francisco
- **WHEN** the player walks up the steps from A Ferrería
- **THEN** they stand on the terrace of the church

### Requirement: Bars and shops with an inside
El Búho Azul, PTV, The Groove House, Ánimas, Discoteca Tropicana, Sala Zennet, La Cueva, Cherry Club, Pool House, Bar Celos and Culebra Studio SHALL have their doors open, with their real rooms, light and people inside. Music SHALL be heard inside, and muffled from the street.

#### Scenario: Going into PTV
- **WHEN** the player walks through its door and up the stairs
- **THEN** they are in the lounge above the bar

#### Scenario: Finding El Búho Azul
- **WHEN** the player walks along Rúa Serra
- **THEN** its front has the night-blue mural with the owls

#### Scenario: Finding The Groove House
- **WHEN** the player walks along Rúa Real
- **THEN** its front has the mural of the DJ with the golden record

#### Scenario: Going down to Tropicana
- **WHEN** the player goes through its door in Rúa Benito Corbal and down the stairs
- **THEN** they are in the club, below the street

#### Scenario: Reaching Ánimas without steps
- **WHEN** the player comes down the pavement of Rúa do Barón
- **THEN** a ramp leads to its terrace

#### Scenario: Walking into El Búho Azul
- **WHEN** the player goes through the door
- **THEN** the table football is in front of them, two slot machines are to the right, and a stone wall with a doorway divides the bar in two

#### Scenario: Coffee at Bar Celos
- **WHEN** the player walks between the terrace tables on the south side of the Praza de Barcelos and through the open glass
- **THEN** they are in the bar, with the counter and its row of lamps on the right, tables on the left, and the flame of the sign on the wall at the end

#### Scenario: Down a car park ramp
- **WHEN** the player walks or drives down either ramp of the car park under the Praza de Barcelos
- **THEN** they go below the square between concrete walls, as far as the closed gate

#### Scenario: Shopping at Culebra Studio
- **WHEN** the player walks past the snake painted on Rúa San Antoniño 4
- **THEN** the shop is open, with its clothes, its printing press and people inside

#### Scenario: Finding Cherry Club
- **WHEN** the player walks along Rúa Don Gonzalo
- **THEN** its tall black front has its name in burning letters

#### Scenario: Going upstairs in La Cueva
- **WHEN** the player walks past the bar to the back and climbs the stairs
- **THEN** they stand on the landing over the sofa

#### Scenario: Looking around inside
- **WHEN** the player turns the camera in a room
- **THEN** it stays between its walls, floor and ceiling

#### Scenario: Night outside PTV
- **WHEN** it is night
- **THEN** there are people talking on the street by its door

### Requirement: Driving
The player SHALL be able to get into any parked or passing vehicle beside them, drive it, and get out.

#### Scenario: Entering a passing car
- **WHEN** the player is beside a car and uses the enter control
- **THEN** they drive that car from where it is

### Requirement: Driving in pedestrian streets
Vehicles SHALL be allowed in pedestrian streets, where the limit is 10 km/h. There are no fines.

#### Scenario: Going over the limit
- **WHEN** the vehicle goes more than 3 km/h over the limit of the street
- **THEN** the speed changes color beside the limit sign

#### Scenario: People in the way
- **WHEN** a vehicle comes close to people walking
- **THEN** they step aside

### Requirement: Knowing where you are
The name of the current street SHALL be on screen, and nearby places SHALL show their names.

#### Scenario: Turning into another street
- **WHEN** the player enters another street
- **THEN** its name replaces the previous one

### Requirement: Controls for every device
The game SHALL be fully playable with keyboard and mouse, with touch, and with a standard game controller.

#### Scenario: Playing on a phone
- **WHEN** the device's main input is touch
- **THEN** a stick and buttons are shown, and dragging elsewhere turns the camera

### Requirement: Saying what can be done
The game SHALL show what the player can do where they are, with its key, as a button that can also be pressed.

#### Scenario: Beside a car
- **WHEN** the player is on foot beside a vehicle
- **THEN** the key to get in is shown

#### Scenario: Playing for the first time
- **WHEN** someone plays for the first time with a keyboard
- **THEN** they are taught to move, to look and to open the map, one at a time, and not again

### Requirement: The menu
The menu SHALL open over the city, and the game SHALL wait while it is open.

#### Scenario: Changing the hour
- **WHEN** the player moves the hour of the day
- **THEN** the light of the city behind the menu changes with it

#### Scenario: Leaving with the keyboard
- **WHEN** the player presses Escape or the key of the map
- **THEN** the menu closes

### Requirement: The cursor belongs to the player
The cursor SHALL always be visible and free, so every button on screen can be pressed at any time. Dragging the city looks around.

#### Scenario: Before starting
- **WHEN** the start screen is up and the player clicks or presses keys
- **THEN** nothing in the city reacts, and the start button still works

### Requirement: Returning to the same place
The game SHALL start where the player left it, or at the place in a shared link.

#### Scenario: Opening a shared place
- **WHEN** the address contains a place
- **THEN** the player starts on the closest street to it

### Requirement: People in the streets
People SHALL walk along pavements without jumping, going through walls or through each other, and some SHALL stand alone or talking in pairs. They get out of the way of vehicles.

#### Scenario: A person reaches the end of a street
- **WHEN** the street has no way on
- **THEN** the person turns around and walks back

### Requirement: Right of way
Drivers SHALL give way at junctions: first go cars on a roundabout, then those on the bigger street, then those from the right. They SHALL also wait for the player's vehicle.

#### Scenario: A side street meets an avenue
- **WHEN** a car on the side street gets to the junction and another one is about to arrive along the avenue
- **THEN** the one on the side street waits

#### Scenario: A car turns left
- **WHEN** another car comes the other way on a street of the same size and doesn't turn left
- **THEN** the one turning left waits

#### Scenario: A road splits in two
- **WHEN** a car reaches the split
- **THEN** it goes on, and only turns back where there is no other way

#### Scenario: A car is about to turn
- **WHEN** it is less than 28 m from the junction
- **THEN** its indicators blink on the side it turns to

#### Scenario: Cars keep coming
- **WHEN** a driver has waited for 7 s
- **THEN** they go as soon as nothing is in front of them

### Requirement: Patrol cars
The cars of the Policía Nacional, the Policía Local and the Garda Civil SHALL be parked by their stations and pass now and then in traffic. Players SHALL be able to drive them, and their horn is a siren. They are not for sale.

#### Scenario: Someone walks to the Garda Civil
- **WHEN** the player gets to the barracks
- **THEN** its cars are parked there

### Requirement: People who are hit
People hit by a vehicle faster than 6 km/h, or run into by the player, SHALL fall with their whole body, land on what is under them, lie there for a while and get up. Slower vehicles SHALL push them aside. Nobody is hurt.

#### Scenario: A car hits someone
- **WHEN** a car hits someone at 30 km/h
- **THEN** they are thrown over or ahead of it, come to rest, get up and walk on

#### Scenario: Someone is under a vehicle
- **WHEN** a vehicle stands over someone who fell
- **THEN** they stay down until it moves away, or get out beside it after 14 s

#### Scenario: Someone falls against a vehicle
- **WHEN** the vehicle beside them has stopped
- **THEN** they get up as usual

#### Scenario: Others see it
- **WHEN** someone falls
- **THEN** the people within 14 m run away for a few seconds

### Requirement: Parked cars
Car parks SHALL have parked cars, and players SHALL be able to drive any of them away.

#### Scenario: Taking a parked car
- **WHEN** a player on foot enters a parked car
- **THEN** the car becomes theirs and its place is left empty
