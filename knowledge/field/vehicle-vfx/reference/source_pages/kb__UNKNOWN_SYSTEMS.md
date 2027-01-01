> Copy of `<PW>/kb/UNKNOWN_SYSTEMS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Components and systems no finding names (round 4, C2)

Method: class schema of the executable (449 `C*Component`/`C*System`), every component data class declared in any
non-art igz of all paks (`pwctl react census components`, 144), minus names found in any findings file. "Entry" is the
component's own vtable slot read here (listener registration or start), not a proven per-frame update.
Data files below are `Characters/Karts/<kart>_CharacterData.igz` (all 48): a mod can reach every one of them.

## The ten, by use to a character or vehicle modder

| class | what it does / its numbers | data class | entry |
|---|---|---|---|
| CKartDamageComponent | what a hit does: per type duration, early end, deceleration, added effect (finding kart.damage.timing) | CKartDamageComponentData | e580c0; hit e34850 |
| CKartCollisionResponseComponent | wall and kart contact: _wallHitVelocityThreshold 1000, projection 0.819 (0.966 drifting), contact keep times | CKartCollisionResponseComponentData | e90fc0 |
| CVehicleAudioComponent | engine, surface, horn and drift-fail sounds, driver voice list; _maxHornTime 2.0; listens CEntityUpdateMessage | CVehicleAudioComponentData | d90470 |
| CBuoyancyComponent | floating: _buoyancy, _restingRatio, drag, water speed factors, ripple size | CBuoyancyComponentData | cf3670 |
| CPhysicsBoundingSphereComponent | the kart's physics body: _mass, _collisionLayer, _collisionMaterial | CPhysicsBoundingSphereComponentData | not found |
| CCameraProxyComponent | a CCutsceneCamera object carried by the kart (_camera, _activateOnEnable) | CCameraProxyComponentData | c86450 |
| CKartPowerStartComponent | start boost: listens CRaceStartMessage and the fly-by messages; data has no numbers; its gauge also darkens exhausts | CKartPowerStartComponentData | eb5d00, eb6110 |
| CKartComponent | links kart to driver: _driverComponent, _driverId, _vehicleId | CKartComponentData | e6e700 |
| CRacerHudComponent | boost bar: _defaultBoostBar names a game variable | CRacerHudComponentData | e59210 |
| CCrateCollectorComponent | picks up crates; data has no fields | CCrateCollectorComponentData | 10b38a0 |

Numbers quoted are KartCrash's; their meaning is the field name unless a finding says more.

## Carried by game data, not looked into

BoltEntityComponent (attach), HUBZoneTrophyRaceComponent (adventure), KartAIComponent (ai), KartAIRaceControllerComponent (ai), KartBossAIAutoPowerUpComponent (boss), KartBossAIRubberBandComponent (boss), RaceIntroHudComponent (intro), RaceNetworkedTriggerComponent (online), RaceStartComponent (start), RaceTrackForkCheckerComponent (forks), RaceTrackSplineComponent (spline), RaceTrackSplineTransitionComponent (spline), RelicRaceControllerComponent (relic), RelicRaceTimeCrateComponent (crate), TriggerVolumeBoxComponent (trigger), VehiclePowerUpControllerComponent (weapons), WorldBossRaceComponent (boss), WorldEndRaceLapComponent (laps)

## In the executable only (no data file declares them; "Component" dropped from names)

**world, level, gameplay** (175):
AIAggro, AIAggroTarget, AIAwarenessRadiusOverride, AIJump, AISystem, AITargetingBonus, AITargetingRefresh, AITethering, AITetheringZone, Accolade, AccoladeComplete,
AccoladeSystem, ActorEvents, ActorInputMap, AirArcadeController, AirBorder, AirDeath, Attract, AttributeBoost, AvailableUpgrade, AvoiderAI, BaseAirController, BasePowerUp,
BehaviorSync, CarriedEntities, CharacterAttributes, Checkpoint, ChildManager, CollectibleTrackerSystem, ColorPalette, CombatSystem, CombatTarget, ContactListener,
Conversation, CorkscrewPlatform, DKCartBarrel, DKCartBarrelManager, DamageBlocking, DamageInvulnerability, DamageRedirect, DebugAI, Destructible, DieOnSpecificDamage,
DisableInteractions, DockingTargetHolder, DynamicCheckpoint, DynamicDifficultySystem, EnemyAI, EntityAttachmentSystem, EntityGroup, EntityPool, EntityPoolOwner,
EntitySpawnTracker, ExternalVariables, Fade, FilterBy, FodderAI, ForceForward, ForceForwardWorld, GearbitCollectible, GreebleAI, GrindRailSplineEntity,
GrindRailSplineSequence, GroundDetector, HUBZone, HealthBar, HealthEvents, HubFloatingCollectibleObject, IgnoreEntitySpawnTracker, IgnoredHitReact, InputListenerSystem,
InputTransform, Interaction, InteriorTransition, InterruptManager, IsolatedWave, JumpAssist, KillWhenOffNavmesh, LandArcadeController, Latchable, LatcherAI, Lock,
LockedObject, Magnet, MagnetEffect, ManCannon, ManCannonLaunchedActor, MassAIMover, Messenger, MessengerRandomSelector, MinionPool, Mods, ModulateStickDirection, Motion,
MountController, MovingFloorZone, MultiplayerSpectator, NavLink, NavMesh, NavMover, NavObstacle, NavRepulsor, NpcScheduleManager, NpcScheduler, Objective,
OverrideStickDirection, PerformanceWhiteroom, PersistentPlayerComponents, PhysicalEntityEvents, PhysicalHealth, PlatformingSettings, PlayerAttack, PlayerJump,
PlayerLaunch, PlayerMagnet, PlayerMagnetManager, PlayerRespawn, PlayerRing, PointOfInterestTypeTo, PooledMinion, ProjectileAimer, ProjectileDeathEffect,
ProjectileOverride, ProjectileTargeter, Proxy, QuestBreadcrumbAI, QuestBreadcrumbSpawner, QuestNPCBehavior, QuestSystem, RazerKeyboardTest, RemoveIncomingDamageMods,
ReticleCollectibleAttracter, ReticleTargeter, RotationController, ScheduleRemove, ScreenspaceTarget, ShowroomCharacter, SideScrollerAlignment, SkillsUpgrade, SliderSystem,
SpawnedEffectTracker, SpawnedPowerUp, SpellPunkAttack, SplineAttachmentSpawner, SplineLaneMover, SplineMover, SwarmerAI, SwarmerDamageModification, TargetArrow,
TargetLockReticle, TargetMode, Targetable, Targeting, TargetingIndicator, TeamRing, TeleportEntity, TeleportToPlayerStart, Template, TetherSystem, TimeManipulationManager,
TimeManipulator, TimeOfDay, ToyQuest, TurretAI, TurretPivot, UnitTest, UpdateableManager, ViewFinderTarget, VulnerableRegion, WarningIndicator, WaveOffset, WavePool,
WaypointMover, WorldSports, ZoneInfoSystem

**vehicle (other games of the engine, not in any data file)** (40):
AirLinearVehicleHandling, AirVehicleController, BaseVehicleController, BasicVehicleController, CommonVehicleBehavior, FlightVehicle, LinearVehicle, LinearVehicleLanes,
LinearVehicleSplineMover, ModifyVehicleStats, NetworkVehicleRigidbodyReplica, PersistentVehicleComponents, PlayableVehicleDefinition, ScriptVehicleController, Vehicle,
VehicleAddImpulse, VehicleAttackDisabler, VehicleBoost, VehicleBoostController, VehicleCollisionCriteria, VehicleCollisionCriteriaCollection, VehicleCustomBolts,
VehicleEpicJump, VehicleGroundCorrection, VehicleHalfPipe, VehicleHorn, VehicleLevelBorderHelper, VehicleModVfx, VehicleModVisibility, VehicleRamp, VehicleShield,
VehicleStats, VehicleTether, VehicleTopSpeedModifier, VehicleTutorial, VehicleUpgrade, VehicleWeight, WaterVehicleExpedition, WaterVehicleJump, WaterVehicleStates

**physics and collision** (17):
BasePhysics, BehaviorPhysicsCapsule, BehaviorPhysicsPencil, DisableVolumeCull, Physics, PhysicsBoudingSphere, PhysicsMotionPropertiesSystem, PhysicsShape, PhysicsSystem,
PhysicsSystemFile, PlayerTriggerRadius, QuestBreadcrumbKillTrigger, TeamFactionCollisionFiltering, TriggerQuery, TriggerVolume, TriggerVolumeGenericShape,
VolumeGroupOverride

**network** (12):
NetworkAnimationReplica, NetworkBallot, NetworkDisableFieldReplication, NetworkDisablePreTeleportActorReplication, NetworkEvents, NetworkParentRelativeMovement,
NetworkPhysicsSystemReplica, NetworkPlayerMovingPlatform, NetworkRelativePositionReplication, NetworkRigidbodyReplicaTest, NetworkSkinnedPhysicsSystemReplica,
NetworkVisualization

**effects, light, render** (9):
CollisionMaterialSystem, LoopingMultiIntensityVfx, MultiIntensityVfxManager, RenderOverrideSystem, StaticMaterialOverrideCombiner, VfxEntityTintStorage, VfxEvents,
WaterDetector, WaterForce

**animation and model** (8):
ActorBoltOn, AnimatedFloorTile, CEBoltOnOverride, ChangeSkin2Shard, LatcherAnimation, PersistentModel, PreserveAnimation, SkinnedAnimationController

**kart AI and race** (8):
BossHealthBar, KartAIBattleTactical, KartAIController, KartAIPowerUpUse, KartAIRaceTactical, KartAITactical, KartIsDead, WorldRaceNetSynchronizer

**camera** (8):
CameraNudgeSystem, CameraSystem, CameraTargetingSystem, CameraTriggerVolume, CameraZoomSystem, OverrideCameraSystem, PlayerCamera, SplineCameraTrigger

**sound** (6):
DialogBox, GatedMusic, SimpleMusicAI, SoundEntityCollector, SoundSystem, SwarmerAIMusic

**hud and menu** (4):
GuiIntroFlow, GuiTimer, MultiplayerHud, PlayerHud

Classes of the second list can be made at run time or by scripts; that they never run is not claimed.
