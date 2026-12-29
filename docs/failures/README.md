# v2_clean failures (test split)

620 of 1535 test images have at least one error (conf 0.25, IoU 0.5). 20 are shown.
Green = missed label, red = wrong detection. Faces pixelated (checked and patched by hand).
Images: worker-safety (computer-vision, CC BY 4.0) and hard-hat-workers (Public Domain).

These are the images with the most errors, not a random sample. Reasons come from visual review and are not verified against the raw labels.

| Image | Reason |
|---|---|
| [fail_01.jpg](fail_01.jpg) | Sideways, noisy image: bare heads, vests and a person missed; one oversized false person box. |
| [fail_02.jpg](fail_02.jpg) | Heads far in the background are tiny, so helmet and no_helmet get mixed up. |
| [fail_03.jpg](fail_03.jpg) | Tilted close-up: a helmet next to a hi-vis sleeve is called a vest. |
| [fail_04.jpg](fail_04.jpg) | Upside-down group in hi-vis: overlapping people, vest and helmet boxes missed or misplaced. |
| [fail_05.jpg](fail_05.jpg) | Sideways and noisy: vest boxes cover only the bright part, labels cover more, so they don't match. |
| [fail_06.jpg](fail_06.jpg) | Bare heads are detected but look unlabelled, so they count as false (likely label gap). |
| [fail_07.jpg](fail_07.jpg) | Dim, noisy, cluttered scene: small workers at the bottom are missed. |
| [fail_08.jpg](fail_08.jpg) | Distant helmets are only a few pixels wide and are missed. |
| [fail_09.jpg](fail_09.jpg) | Sideways clutter: extra person and helmet boxes, some labelled people missed. |
| [fail_10.jpg](fail_10.jpg) | Dense crowd with heavy overlap: many labelled people and bare heads are missed. |
| [fail_11.jpg](fail_11.jpg) | Huge foreground head seen from behind is missed; background people look unlabelled. |
| [fail_12.jpg](fail_12.jpg) | Sideways group: predicted person boxes are much shorter than the full-body labels. |
| [fail_13.jpg](fail_13.jpg) | Red and white helmets and people are detected but look unlabelled (likely label gap). |
| [fail_14.jpg](fail_14.jpg) | Rain and umbrellas: small shaded heads confuse helmet and no_helmet. |
| [fail_15.jpg](fail_15.jpg) | Extreme close-up: an orange helmet and head are called a vest. |
| [fail_16.jpg](fail_16.jpg) | Upside-down workers: reflective leg bands are called vests. |
| [fail_17.jpg](fail_17.jpg) | Dense rows of red helmets: overlaps cause misses, and extra hits look unlabelled. |
| [fail_18.jpg](fail_18.jpg) | Bare heads are correctly detected but look unlabelled (likely label gap). |
| [fail_19.jpg](fail_19.jpg) | Upside-down line-up: helmets detected with no label, and one vest box is too small. |
| [fail_20.jpg](fail_20.jpg) | Overhead view: real people are detected but not labelled (likely label gap). |
