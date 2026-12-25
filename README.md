# The Old City

A 3D map of a worn, crooked medieval fantasy city: sixteen blocks, a lopsided square and two suburbs outside the gates, with 662 places to find. The old city centre is complete.

**[Open the map](https://swilliamson24060.github.io/medieval-city-map/)**

[![The Old City seen from above](preview.jpg)](https://swilliamson24060.github.io/medieval-city-map/)

It is made for players to explore. Drag to turn, scroll to zoom, and click a block to go in. You can also download the project and open `index.html` in a browser.

## Building it

The city is made by Python scripts that run in Blender (built with 5.2). This makes the Blender file, the .glb model and the web map again in about four minutes on an Apple Silicon Mac:

```
blender -b --factory-startup --python build.py -- --save
```

The .blend and .glb files are too big for GitHub, so they are not included.

## Licence

[CC0 1.0](LICENSE): use it for anything, change it, sell it. No credit needed.

The page loads the Grenze and Grenze Gotisch fonts from Google Fonts. They are not part of this project and keep their own licence.
