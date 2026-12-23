# Light outdoors

`light.sky(kind, azimuth)` builds sun and sky together: noon, afternoon, golden, low, overcast, dusk. Azimuth is where
the sun stands: 0 = camera's right, 90 = straight behind the product, 180 = left. Then meter.

| Look | Call | Notes from tests |
| --- | --- | --- |
| Warm, desirable | `sky("golden", 55..70)` | the best default: side-back sun, long shadows, texture everywhere |
| Silhouette over water | `sky("golden", 66)` + a bounce card in front | without the card the label is unreadable |
| Honest daylight | `sky("afternoon", 30)` | |
| Soft, moody, Nordic | `sky("overcast")` | needs a wet or dark surface or it goes flat |
| Blue hour | `sky("dusk")` + practicals | see night |

- **A real place beats a built sky** for metal, glass and anything glossy: `light.place_photo("quadrangle_sunny", turn)`
  gives the light, the reflections and the blurred background of one photograph. Render `turn` at 0, 90, 180, 270 at
  30 percent, pick the side sun, then f/3.5 at 75 mm. Under the product put your own table with a scanned top.
- Sun from the side or behind, never from the camera's side: the product's own shadow must be visible.
- The physical sky opposite a low sun turns grey-green. The tool warms the horizon; if you build your own, do that.
- `sky` is thousands of times brighter than studio cards. A card that must count outdoors is 30-60, not 5. Always
  meter; never carry an exposure from an indoor scene.
- Sun over shade: noon 3-4 stops, golden 1.5-2.5, overcast under 1. `light.ratio(cam, objs, lamps)` measures it.
- Haze is depth: a far edge that fades is worth more than a detailed one.
