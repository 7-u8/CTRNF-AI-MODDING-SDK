> Copy of `<PW>/kb/SCRIPT_METHODS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Script methods a modder can call (vsc)

1253 method names are registered with a native function (calls of 0x1508b20; `workspaces/c2/vscmap.py` -> `out/vscmap.json`, all but 10 with
an address). Status: executable-verified for name, class and address; what a method does is read only where a finding says so.
"Scripts" = how many of the 344 `vsc/*.igz` files at the top of the game's paks name it, then the smallest one: `pwctl runtime dump <locator> <out.json>`
shows the call and its arguments. "no example" = none of these files names it (archives inside paks were not scanned).
Not the whole list: some names in native scripts (`getKart_VSC`, `getKartByPosition_VSC`) are registered another way.
To put your own script into a package: `pwctl react script` (kb/REACTIVE.md).

## The 43 most useful

| method | class | function | scripts, smallest |
|---|---|---|---|
| **Looks** | | | |
| setModelTint | CModelNodes | 0x114a010 | no example |
| removeModelTint | CModelNodes | 0x114a100 | no example |
| applyMaterialOverrides | CModelNodes | 0x1149d20 | 1, `update.pak:vsc/Octane/T243_Electron_Avenue/T243_Electron_Avenue_FirstTunnelManager.igz` |
| removeSpecificMaterialOverride | CModelNodes | 0x1149f70 | 1, `update.pak:vsc/Octane/T243_Electron_Avenue/T243_Electron_Avenue_FirstTunnelManager.igz` |
| setSpriteMaterial | ? | 0x26f5e0 | 17, `update2.pak:vsc/UI/GPChallengeGroup/GPChallengeGroup_Root.igz` |
| set_Hidden | (table at 0x169f39f) | unresolved | 20, `update.pak:vsc/UI/OctaneCustomizationLockStatus/OctaneCustomizationLockStatus_Root.igz` |
| showPlaceable | ? | 0x26f740 | 31, `update2.pak:vsc/common/UI/Octane_GrandPrix_ChallengeList/Octane_Challenge_Scrollbar.igz` |
| hidePlaceable | ? | 0x26f6b0 | 36, `update.pak:vsc/UI/Octane_Customization_MainOptions/Octane_Customization_MainOptions_Root.igz` |
| set_Color | CPointLightComponent | 0x1165150 | 2, `update2.pak:vsc/common/UI/Meter_Bar/common_Meter_Bar_Root_c.igz` |
| set_Opacity | (table at 0x169f39f) | unresolved | 14, `update2.pak:vsc/common/UI/Octane_Racer_HUD/common_JuicedBehavior.igz` |
| playAnimation | CAnimationNodes | 0x10912a0 | 113, `update2.pak:vsc/UI/Octane_MainMenu/Octane_MainMenu_LocalPlay.igz` |
| boltEntity1 | CBoltNodes | 0x109c280 | 23, `update.pak:vsc/Octane/T141_Blizzard_Bluff/T141_Blizzard_Bluff_LiftChair_Bolted_Penguin.igz` |
| unboltEntityV2 | CBoltNodes | 0x109c890 | 5, `update.pak:vsc/Octane/T222_Barin_Ruins/T222_Barin_Ruins_GPI_Boulder_Crane_Behavior.igz` |
| boltModelV2 | CBoltNodes | 0x109c910 | no example |
| **Effects** | | | |
| spawnEffect1 | CVfxNodes | 0x11f3f20 | 73, `update.pak:vsc/common/Octane/T142_Dragon_Mines/common_T142_Dragon_Mines_Dynamic_Light.igz` |
| spawnEffect2 | CVfxNodes | 0x11f4050 | 14, `update2.pak:vsc/common/common_CtrLetter_T.igz` |
| spawnEffect4 | CVfxNodes | 0x11f4290 | 3, `update.pak:vsc/common/common_driver_victimfx.igz` |
| destroyEffect | CVfxNodes | 0x11f43f0 | 44, `update.pak:vsc/Octane/T111_Crash_Cove/VfX_loop.igz` |
| setSpawnedEffectColor | CVfxNodes | 0x11f46b0 | 1, `update.pak:vsc/common/common_CaptureFlagWhite.igz` |
| setSpawnedEffectFloat | CVfxNodes | 0x11f48a0 | 2, `update2.pak:vsc/UI/GPNitroBar/GPNitroBar_Root.igz` |
| setEffectBoltParameter | ? | 0x270830 | no example |
| addRipple | CWaterNodes | 0x1202920 | 2, `update.pak:vsc/Octane/T111_Crash_Cove/T111_Crash_Cove_CGameEntity_simulated_ripple.igz` |
| **Camera** | | | |
| registerOnCutsceneShotStarted | CCutsceneManager | 0x10b9f50 | 2, `update.pak:vsc/UI/Octane_EndRaceMenu/Octane_EndRaceMenu_Continue.igz` |
| startDesignerCutscene_v2 | CCutsceneNodes | 0x10ba500 | no example |
| set_Camera | CPlayerStartEntity | 0x117c430 | no example |
| **Sound** | | | |
| playSound_v2 | CAudioNodes | 0x1093ca0 | 95, `update2.pak:vsc/common/common_ChallengeRing.igz` |
| playSoundByName_v2 | CAudioNodes | 0x1094080 | 2, `update.pak:vsc/Octane/Octane_OnlineLobby/Octane_Online_Podium_Handler.igz` |
| playSoundAtPosition | CAudioNodes | 0x1093e70 | 4, `update2.pak:vsc/common/PowerUp/common_PowerUpCrate.igz` |
| stopSound | CAudioNodes | 0x1094280 | 23, `update.pak:vsc/Octane/T144_Tiny_Arena/EAP_FireBreath_Ambient.igz` |
| changeMusic_v2 | CAudioNodes | 0x1094830 | 8, `update2.pak:vsc/common/Global/Audio/common_Gated_Music_change.igz` |
| setVehiclePitch | CAudioNodes | 0x1094cc0 | 2, `update.pak:vsc/Octane/T133_Papus_Pyramid/carnivorous_plant_behavior.igz` |
| **Items** | | | |
| setForcedFocusItem | ? | 0x26ed80 | 8, `update.pak:vsc/UI/Octane_Help_Hints_Menu/Octane_Help_Hints_Menu_HintsList.igz` |
| despawnAllPowerUp | CRaceModeNodes | 0x1195dd0 | 1, `update.pak:vsc/UI/Octane_EndRaceMenu/Octane_EndRaceMenu_Continue.igz` |
| spawnProjectileTowardPoint1 | CProjectileNodes | 0x118e540 | no example |
| spawnCollectibles1 | CSpawnCollectiblesNodes | 0x11afbd0 | no example |
| **State** | | | |
| getRacerKart | CRacerNodes | 0x119c500 | no example |
| getRacerDriver | CRacerNodes | 0x119c460 | no example |
| findLocalPlayers | CFindEntityNodes | 0x10d6350 | 10, `update2.pak:vsc/UI/Octane_Adventure_ChooseRaceType/Octane_Adventure_ChooseRaceType_Root.igz` |
| getRacerFaction | CRacerNodes | 0x119c290 | 3, `update2.pak:vsc/common/UI/Octane_RacerHud_WrongWay/Octane_Racer_HUD_WrongWay.igz` |
| setMaxLinearSpeed | CVehicleControllerNodes | 0x11e1ce0 | no example |
| fireBehaviorEvent | CBehaviorComponentNodes | 0x109a2d0 | no example |
| setBehaviorVariable1 | CHavokBehaviorNodes | 0x110e350 | no example |
| addStatusEffect | igStatusEffectNodes | 0x12ace50 | no example |

## All names by group, those native scripts use are listed (sorted by words of the name, so a few sit in the wrong group)

**Camera**: 27 names, 6 in native scripts:
getEntitiesToHideForCutscene getOctaneBossCutsceneEnum getPlayerPositionDuringCutsceneBossOutro registerOnCutsceneShotStarted startFocusPositionEntity unregisterOnCutsceneShotStarted

**Sound**: 42 names, 18 in native scripts:
changeMusic_v2 fadeMusicPitch fadeMusic fadeVolumeGroup getOctaneBossOutroCinematicMusic playGuiSound playSoundAtPosition playSoundByName_v2 playSound_v2 queueVoiceOverSound resumeCurrentMusic setSoundPauseState setSoundPitch setSoundVolume_v2 setVehiclePitch startPriorityDspOverride stopPriorityDspOverride stopSound

**Effects**: 33 names, 7 in native scripts:
addRipple destroyEffect setSpawnedEffectColor setSpawnedEffectFloat spawnEffect1 spawnEffect2 spawnEffect4

**Looks**: 73 names, 37 in native scripts:
applyMaterialOverrides boltEntity1 clearVisibleItemsList enterCustomizationMenu exitCustomizationMenu getAnimationDuration getAnimationLength_v2 getAnimationProgress getAnimationProgress_v2 getBoltWorldPositionV2 getCurrentAnimationTime getPaintjobsFilterStrings get_Color get_RootPlaceable hasUnlockedSkinFromRaceWin hidePlaceable isCustomizationTypeAvailable isKartCustomizable
isLobbyCustomizationEnabled isPlayingAnimation isRestrictedCustomization pauseAnimation_v2 playAnimationByPercent playAnimationSimple playAnimation removeSpecificMaterialOverride resumeAnimation_v2 setAnimationTime setSpriteMaterial set_Color set_Hidden set_Opacity showPlaceable stopAnimation stopAnimation_v2 unboltEntityV2 unloadProjectMaterials

**Items**: 27 names, 7 in native scripts:
despawnAllPowerUp fetchWumpaCoinsBalance getGrabbedGoldenWumpaReward getItemList getWumpaCoinAwardedWithBonuses getWumpaCoinAwarded setForcedFocusItem

**State**: 184 names, 33 in native scripts:
findLocalPlayers findPlayers1 findPlayers2 getDriversFilterStrings getKartPresetCount getNextRaceModeMinPlayerCount getPlayerCount1 getPodiumPlayerName getRacerCurrentLapTime getRacerCurrentLap getRacerFaction getRacerHubFaction getRacerLapCompletionTime getRacerLastLapTime isPlayerReadyLobby pauseSpline2 playSpline2UsingOverrides playSpline2 playSplineBackward2 playSplineForward2 readyPlayerLobby
registerOnPlayerAdded registerOnPlayerRemoved resetKartPreset setSplineRatio setSplineVelocityOverTime stopSplineController teleportEntity1 teleportEntity2 teleportEntity3 unreadyPlayerLobby unregisterOnPlayerAdded unregisterOnPlayerRemoved

**Other (menus, lobby, network, saves, triggers, race flow)**: 867 names, 193 in native scripts:
FormatTrackString HideBossAI IsSkippingFlyBy applyPreviousRaceSettings areCheatsEnabled blockTrigger broadcastSettings canCloseMenu canStartGame cancelShortcuts changeSimulationSettings cheatInputSequenceStopped checkForMessages checkIfMarketplaceIsReady clearNextMap closeMessageUI confirmFinishRacePositions delay disableCheats disableEntityVolumeCull1 disableTriggerVolume disbandLobby
enableTriggerVolume enterPitstop exitPitstopShowcase exitPitstop fadeIn1 fadeIn2 fadeOut1 fadeOut2 flushImages getActiveMessageBody getCCPAApplicable getCupCompleted getCurrentCupData getCurrentGrandPrixIndex getCurrentLanguage getCurrentRaceMode getCurrentZoneIsHub getCurrent getDailyDealsRemainingTime getDailyIncentiveBonusString getDebugAllChallengesEnabled getDefaultFocusLevel
getExtraTabEnabled getFillUpEnabled getFocus getGlobalSaveGenericBit getGlobalString getGrandPrixCompleted getGrandPrixLeaderboardRewardPercent getGrandPrixPreviousMenuName getGrandPrixRewardString getGrandPrixString getGrandPrixTimeRemaining getIsCountUpMode getIsNefariousUnlocked getLapsCount getLobbyMenuToEnter getLobbyTimerState getLowTimeThreshold getNextCupMap getNextMap getNextRaceMode
getNitroEnabled getOctaneBossOutroCinematic getOnlinePlayEnabled getOxideBossFightMovie getPitstopEnabled getPreviousTrack getPrivateMatchMapData getPrivateMatchRaceMode getRaceClockTimeAsString getRaceClockTime getRaceGoalsCompleted getRaceModeDescription getRaceModeName getRemainingRefreshCharges getSelectedChallengeGroupTimeRemaining getSelectedFeaturedIndex getStickersFilterStrings
getWeekendBonusString getWheelsFilterStrings get_AutoScale get_DisplayText get_Left get_Position get_Rotation get_Scale get_Value get_Velocity graphNodeCompletionPercentage graphNodeIsInstallComplete hasWon hideClock isClassic isGrandPrixInProgress isGrandPrixReady isLobbyUIActive isMapVoteFinished isMirrorMode isPrivateGame loadMap1 loadMap2 moveToOffsetOverTime moveToPositionOverTime playEdc1
