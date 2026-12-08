; BP_TowerElevator (/Game/Tower) graph source, written with the editor's Blueprint graph tool (write_graph_dsl).
; Member variables: DoorsA, DoorsB (Actor arrays, instance editable: the left and right landing door leaves of floors
; 10, 9 and 1), LandingZ (float array, instance editable: the car floor height at each), ClosedA, ClosedB (Vector
; arrays), Cur and Target (int: landing index), CarZ, Door and DoorGoal (float), Riding (bool).
; Function graphs: Request (Index int), Rider, Calls, Doors (Dt float), Ride (Dt float). tower_elevator.py fills the
; instance variables. The car box is x -1046..-739, y -1325..-1156 around the origin; the root sits at the origin.

; ---- EventGraph
(event EventBeginPlay
  (for i (range 3)
    (Utilities|Array|Add (Variables|Default|GetClosedA) (Transformation|GetActorLocation :self (Utilities|Array|Get(acopy) (Variables|Default|GetDoorsA) i)))
    (Utilities|Array|Add (Variables|Default|GetClosedB) (Transformation|GetActorLocation :self (Utilities|Array|Get(acopy) (Variables|Default|GetDoorsB) i)))))

(event EventTick (DeltaSeconds)
  (CallFunction|Rider)
  (CallFunction|Calls)
  (CallFunction|Doors :Dt DeltaSeconds)
  (CallFunction|Ride :Dt DeltaSeconds))

; ---- Request: go to a landing (or open the doors if the car is already there); ignored while the car is moving
(fn Request (Index)
  (bind cur (Variables|Default|GetCur))
  (if (!= (Variables|Default|GetTarget) cur)
    (return)
    (elif (== Index cur)
      (Variables|Default|SetDoorGoal 1.0)
      (else
        (Variables|Default|SetTarget Index)
        (Variables|Default|SetDoorGoal 0.0)))))

; ---- Rider: carry the player while they stand in the car; 1, 9 and 0 pick the floor
(fn Rider ()
  (bind pawn (Game|GetPlayerPawn 0))
  (Utilities|IsValid pawn
    (:"Is Valid"
      (bind p (Transformation|GetActorLocation :self pawn))
      (bind z (Variables|Default|GetCarZ))
      (bind inNow (and (and (and (> (.x p) -1046.0) (< (.x p) -739.0)) (and (> (.y p) -1325.0) (< (.y p) -1156.0))) (and (> (.z p) z) (< (.z p) (+ z 252.0)))))
      (bind was (Variables|Default|GetRiding))
      (if (and inNow (not was))
        (Transformation|AttachActorToComponent :self pawn :Parent (Variables|Default|GetCar) :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
        (Variables|Default|SetRiding true)
        (Development|PrintString "Elevator: press 1 for the lobby, 9 for floor 9, 0 for floor 10" :Duration 8.0)
        (elif (and (not inNow) was)
          (Transformation|DetachFromActor :self pawn :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
          (Variables|Default|SetRiding false)
          (elif inNow
            (bind pc (Game|GetPlayerController 0))
            (if (Game|Player|WasInputKeyJustPressed :self pc :Key "One")
              (CallFunction|Request :Index 2)
              (elif (Game|Player|WasInputKeyJustPressed :self pc :Key "Nine")
                (CallFunction|Request :Index 1)
                (elif (Game|Player|WasInputKeyJustPressed :self pc :Key "Zero")
                  (CallFunction|Request :Index 0))))))))
    (:"Is Not Valid")))

; ---- Calls: standing at a landing's doors (outside the car) calls the car there
(fn Calls ()
  (if (Variables|Default|GetRiding)
    (return)
    (else
      (bind pawn (Game|GetPlayerPawn 0))
      (Utilities|IsValid pawn
        (:"Is Valid"
          (bind p (Transformation|GetActorLocation :self pawn))
          (if (and (and (> (.x p) -967.0) (< (.x p) -818.0)) (and (> (.y p) -1112.0) (< (.y p) -990.0)))
            (for i (range 3)
              (bind lz (Utilities|Array|Get(acopy) (Variables|Default|GetLandingZ) i))
              (if (and (> (.z p) lz) (< (.z p) (+ lz 220.0)))
                (CallFunction|Request :Index i)))))
        (:"Is Not Valid")))))

; ---- Doors: slide the current landing's leaves apart (70 cm each) or together, about a second either way
(fn Doors (Dt)
  (Variables|Default|SetDoor (Math|Interpolation|FInterptoConstant :Current (Variables|Default|GetDoor) :Target (Variables|Default|GetDoorGoal) :DeltaTime Dt :InterpSpeed 0.9))
  (bind d (Variables|Default|GetDoor))     ; read back: a pure node feeding several calls would step again for each
  (bind i (Variables|Default|GetCur))
  (bind off (Math|Vector|MakeVector :X (* d 70.0) :Y 0.0 :Z 0.0))
  (Transformation|SetActorLocation :self (Utilities|Array|Get(acopy) (Variables|Default|GetDoorsA) i) :NewLocation (- (Utilities|Array|Get(acopy) (Variables|Default|GetClosedA) i) off))
  (Transformation|SetActorLocation :self (Utilities|Array|Get(acopy) (Variables|Default|GetDoorsB) i) :NewLocation (+ (Utilities|Array|Get(acopy) (Variables|Default|GetClosedB) i) off)))

; ---- Ride: once the doors are shut, run the car to the target at 3 m/s (snapping the last half centimetre), then open
; the doors there
(fn Ride (Dt)
  (bind t (Variables|Default|GetTarget))
  (if (and (!= t (Variables|Default|GetCur)) (<= (Variables|Default|GetDoor) 0.0))
    (bind goal (Utilities|Array|Get(acopy) (Variables|Default|GetLandingZ) t))
    (bind step (Math|Interpolation|FInterptoConstant :Current (Variables|Default|GetCarZ) :Target goal :DeltaTime Dt :InterpSpeed 300.0))
    (Variables|Default|SetCarZ (select (< (Math|Float|Absolute(Float) (- step goal)) 0.5) goal step))
    (bind z (Variables|Default|GetCarZ))
    (Transformation|SetRelativeLocation :self (Variables|Default|GetCar) :NewLocation (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z z))
    (if (== z goal)
      (Variables|Default|SetCur t)
      (Variables|Default|SetDoorGoal 1.0))))
