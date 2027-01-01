PLACES  |  Windows 10/11 x64

1. Extract the whole ZIP into a normal folder.
2. Install Python 3.12 (64-bit) from https://www.python.org/downloads/windows/
   if needed. Keep pip, Python launcher and Tcl/Tk selected. Only py is needed on PATH.
3. Double-click Start.bat. First launch installs Pillow and pillow-heif from PyPI
   into a dedicated environment. Leave the console open. If your browser does
   not start, copy the address printed there into Chrome or Edge.
4. Click Choose folder. Select the folder containing the actual pictures.
   Extract any photo ZIPs first. Include subfolders is enabled by default.
   Choose a specific subfolder directly to scan only that branch.
5. Zoom to separate markers. Click a count to open its pictures. Use arrow keys
   to browse and Escape to close. Library includes pictures without coordinates.
   Filter by exact folder, year or filename. Click Rescan after copying new files.
   Close the console to stop the app.

Photos only. HEIC/HEIF, JPEG, WebP, PNG, TIFF, BMP and supported AVIF.
Live Photos show the still image. No video playback, iCloud sync or geocoding.
Dates use embedded photo timestamps. Missing dates appear under Undated.
Photos with absent, invalid or 0,0 EXIF GPS appear under No GPS.
The first scan and uncached HEIC previews can take time. Previews are resized.
Original files are read only. Only this PC can access the local server.
The map uses online OpenStreetMap tiles. The provider receives the requested
map areas and your IP address. Photo files are never sent to the map provider.
The library and previews work without internet after setup.
Local thumbnails and metadata (including locations) persist after closing.
Remove %LOCALAPPDATA%\PlacesPhotoCache while Places is closed to clear them.
To uninstall, also remove %LOCALAPPDATA%\PlacesPhotoEnv and the app folder.
Leaflet is distributed under the terms in Leaflet-license.txt.
