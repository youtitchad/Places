# Places for Windows

Find a photo by remembering where you took it. Select a folder of original photos, zoom into the map and open a group to browse nearby shots. Photos without coordinates remain accessible in the library.

**[Download the ZIP](https://github.com/youtitchad/Places/archive/refs/heads/main.zip)** · Windows 10/11 x64 · Python 3.10 or newer

## First launch

1. Install [Python 3.12 for Windows](https://www.python.org/downloads/windows/) with the Python launcher, pip and Tcl/Tk. Run `py -3 --version` to check the installation.
2. Extract the entire ZIP. Double-click **Start.bat** next to **app.py**. The first launch installs Pillow and pillow-heif into a dedicated environment.
3. Keep the console open. If your browser does not open automatically, copy the local address from the console into Chrome or Edge.
4. Click **Choose folder**. Subfolders are included by default. Choose **Rescan** after adding photos.

Use the arrow keys to browse a group and **Esc** to close it. Filter the library by year, folder or filename. Close the console to stop Places.

## What appears on the map?

Places reads embedded EXIF GPS data. If a photo appears under **No GPS**, check the original file. Messaging apps and some export options can remove location data. Missing, invalid and zero-pair coordinates are excluded from the map.

Supported formats include JPEG, HEIC/HEIF, PNG, TIFF, BMP, WebP and AVIF where available. Live Photos display the still image. Places does not sync with iCloud or play videos.

## Privacy and storage

The app reads originals without modifying them. Its local server listens on 127.0.0.1. Photos stay on your PC. [OpenStreetMap](https://www.openstreetmap.org/copyright) receives your IP address and the map areas requested for online tiles. After setup, the library and previews also work offline.

Thumbnails and metadata, including GPS coordinates, persist in `%LOCALAPPDATA%\PlacesPhotoCache`. Close Places before removing this folder. To uninstall, also remove `%LOCALAPPDATA%\PlacesPhotoEnv` and the extracted application folder.

## Development

Run these commands from the extracted folder in PowerShell.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v test_places
.\.venv\Scripts\python.exe app.py
```

Tests use temporary synthetic images. Please use synthetic data for bug reports and avoid sharing real coordinates or local session URLs.

Bundled Leaflet files are covered by the [included third-party notices](Leaflet-license.txt).
