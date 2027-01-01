> Copy of `<PW>/kb/WHEEL_ENGINE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Wheels: item, model, place, motion

## Item
A CKartCustomizationItem with a package; 124 objects, 111 listed (`wheel.rec.1`). The package holds one wheel data object (`wheel.rec.2`):

| Field | Offset | What |
|---|---|---|
| four entities FL FR BL BR | +0x10..+0x28 | level 0, shown in the lobby |
| four player race models | +0x30..+0x48 | level 1 |
| four AI race models | +0x50..+0x68 | level 2 |
| persistent effects front, back | +0x70, +0x78 | no native item uses them (`drive.fx.items`) |
| drift effect, boost-ready effect | +0x80, +0x88 | `drive.fx.3` |
| colour of the persistent effects | +0x90 | always white (`wheel.rec.3`) |
| by-speed effects | +0xa0 | `drive.fx.4` |

All 111 items use the same file for front and back except two (`wheel.rec.4`): normally six model files.

## Model
Static mesh, no skeleton. Axle = model x, up = z, unit = inch. Left and right are separate files (`wheel.place.4`). A wheel is a rigid picture on a bolt: a skinned wheel gets no bone matrices (`wheel.limit.3`), so moving parts are made with animated materials only.

| Measure | Native | Source |
|---|---|---|
| radius | 19.7 to 26.4 | `wheel.size.1` |
| width, level 1 | 13.3 to 51.3 | `wheel.size.1` |
| draws, vertices, triangles | up to 5, 4779, 5694 | `wheel.limit.2` |
| index size | 16 bit; the engine also has a 32-bit path, untried | `wheel.limit.4` |
| material classes | SurfaceAccumulation, Standard, FlowWater, UnlitRim | `wheel.mat.1` |
| drawing | opaque; transparent in 27 items, alpha test in 8 | `wheel.mat.1` |
| animated materials | 52 items: texture matrix, colour | `wheel.mat.2` |

## Place
Wheel matrix = rest matrix of the kart's wheel bone x bolt x attach; rotation kept, bone scale dropped, entity scale used (`wheel.place.1`). Size = kart entity scale x `_frontWheelScale` or `_backWheelScale` (`wheel.select.4`).
Four wheels at most, one flag bit each; 11 karts have none and two have three (`wheel.limit.1`, `wheel.select.7`). A wheel that flies off uses the same model (`wheel.select.6`).

## Size limits that matter
- **Down:** the engine never reads your wheel's radius; the kart's rig sets the height of the centre (`drive.ground.6`). Bigger = sunk into the ground, smaller = floating. Native karts fit 18.4 to 25.0 (`kart.fit.1`). **A radius of 20.6 is a good middle over all karts**; for others see KART_ENGINE (`KART_ENGINE.md`) and `pwctl kart wheel-fit`.
- **Sideways and up:** the kart body, very different per kart (`wheel.size.5`): `pwctl wheel ranges`, `pwctl wheel fit`.
- **Screen edge:** each draw is culled by its stored box (`wheel.cull.1`); `pwctl wheel build` writes true boxes.
- **Memory:** 5 242 880 bytes per racer, largest native 3 881 840 (`system.mem.3`).

## Motion
- Spin = forward speed / (2 pi x 75), turns per second; 75 is the kart's number, not the wheel's (`drive.spin.1`, `drive.spin.2`).
- Steer: 26.3 degrees each way, front only, smoothed with factor 6 (`drive.steer.1`, `drive.steer.2`).
- Drawn suspension: a 5-step search for the pose whose lowest point touches the ground (`drive.ground.2`), then a follow speed (`drive.ground.3`).
- The kart itself has **no springs**: one ray under the middle of the kart decides "on the ground" (`drive.kart.ground`). What you see moving is the drawn suspension above.
- **Your wheel never changes handling** (`drive.kart.cosmetic`, `drive.wheel.cosmetic.2`).
- Dirt and wetness on the tyre: per turn, only on SurfaceAccumulation materials (`drive.surf.1`, `shader.wheel.2`).

Tools: `pwctl wheel check`, `pwctl wheel build`, `pwctl wheel export`, `pwctl wheel fit`, `pwctl wheel ranges`, `pwctl drive sim`.
